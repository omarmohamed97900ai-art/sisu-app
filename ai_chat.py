#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU - ai_chat.py
Internet-connected AI chatbot support for the patient-facing "Chat with
SISU AI" screen.

Design:
- Uses an OpenAI-compatible Chat Completions endpoint over HTTPS
  (stdlib urllib, no extra dependency required).
- The API key can come from the SISU_OPENAI_API_KEY / OPENAI_API_KEY
  environment variables, or from a key saved locally via the in-app
  "AI Settings" screen (database.get_saved_api_key()).
- Every call runs on a background thread so the Tkinter UI never
  freezes; results are delivered through a callback that the caller
  must marshal back onto the Tk main thread (e.g. with `after(0, ...)`).
- Safety net: messages that match a crisis-language keyword list are
  NEVER sent to the AI. They immediately get a caring, direct reply
  pointing to the crisis hotline instead.
- If there's no API key, no internet connection, or the request fails
  for any reason, we silently fall back to the local rule-based
  chatbot (lang.bot_reply) so the feature never just breaks.
"""

import json
import os
import threading
import urllib.request
import urllib.error

from database import HOTLINE_NUMBER, get_saved_api_key
from lang import bot_reply, CRISIS_KEYWORDS_EN, CRISIS_KEYWORDS_AR, T

API_URL = "https://api.openai.com/v1/chat/completions"
MODEL = "gpt-4o-mini"
REQUEST_TIMEOUT = 20
MAX_HISTORY_MESSAGES = 12  # keep the request small / conversation focused

SYSTEM_PROMPT_EN = (
    "You are the SISU AI companion, inside a mental-health support app whose "
    "slogan is 'Understand. Heal. Grow.'. You are warm, empathetic, and a good "
    "listener, but you are NOT a therapist and must never diagnose. Ask gentle "
    "follow-up questions, validate feelings, suggest healthy coping ideas, and "
    "encourage the person to talk to a doctor or religious counselor on SISU "
    "for anything serious. Keep replies short and conversational (2-4 "
    f"sentences). If the person expresses thoughts of self-harm or suicide, "
    f"gently but clearly urge them to contact the hotline ({HOTLINE_NUMBER}) "
    "or a trusted person right now."
)
SYSTEM_PROMPT_AR = (
    "أنت مساعد سيسو الذكي، داخل تطبيق دعم للصحة النفسية شعاره 'افهم. اشفِ. انمُ.'. "
    "أنت متعاطف ومستمع جيد، لكنك لست معالجًا نفسيًا ولا يجب أن تشخّص أي حالة. "
    "اطرح أسئلة متابعة لطيفة، تعاطف مع مشاعر المستخدم، اقترح طرقًا صحية للتأقلم، "
    "وشجّعه على التحدث مع طبيب أو مستشار ديني على سيسو لأي أمر جاد. اجعل ردودك "
    f"قصيرة (2-4 جمل). إذا عبّر الشخص عن أفكار إيذاء النفس أو الانتحار، احثّه "
    f"بلطف ووضوح على الاتصال بالخط الساخن ({HOTLINE_NUMBER}) أو التحدث مع شخص "
    "يثق به فورًا."
)


def get_api_key():
    return get_saved_api_key() or os.environ.get("SISU_OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY")


def has_api_key():
    return bool(get_api_key())


def contains_crisis_language(text, lang):
    t = (text or "").lower()
    keywords = CRISIS_KEYWORDS_AR if lang == "ar" else CRISIS_KEYWORDS_EN
    # Arabic keywords aren't lowercased (no case in Arabic) - check against
    # the original text too, in case lang detection differs from input.
    all_keywords = CRISIS_KEYWORDS_EN + CRISIS_KEYWORDS_AR
    return any(k in t for k in keywords) or any(k in (text or "") for k in all_keywords)


def _call_api(history, lang):
    key = get_api_key()
    if not key:
        raise RuntimeError("no_api_key")

    system_prompt = SYSTEM_PROMPT_AR if lang == "ar" else SYSTEM_PROMPT_EN
    messages = [{"role": "system", "content": system_prompt}] + history[-MAX_HISTORY_MESSAGES:]

    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "max_tokens": 220,
        "temperature": 0.7,
    }).encode("utf-8")

    req = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        # The server responded, but with an error status (bad key, no
        # quota, wrong model, rate limit, etc). Surface the real reason.
        try:
            body = json.loads(e.read().decode("utf-8"))
            detail = body.get("error", {}).get("message", str(e))
        except Exception:
            detail = str(e)
        raise RuntimeError(f"http_{e.code}: {detail}") from e
    except urllib.error.URLError as e:
        # DNS failure, no internet, connection refused, timeout, etc.
        raise RuntimeError(f"network: {e.reason}") from e
    return data["choices"][0]["message"]["content"].strip()


def test_connection():
    """Makes one minimal, cheap API call to verify the saved key actually
    works end-to-end. Returns (ok: bool, message: str) - message is a
    short human-readable success or error description, safe to show in
    the UI (never includes the key itself)."""
    key = get_api_key()
    if not key:
        return False, "no_key"
    try:
        payload = json.dumps({
            "model": MODEL,
            "messages": [{"role": "user", "content": "Say OK."}],
            "max_tokens": 5,
        }).encode("utf-8")
        req = urllib.request.Request(
            API_URL,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            json.loads(resp.read().decode("utf-8"))
        return True, "ok"
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8"))
            detail = body.get("error", {}).get("message", str(e))
        except Exception:
            detail = str(e)
        return False, f"HTTP {e.code}: {detail}"
    except urllib.error.URLError as e:
        return False, f"Network error: {e.reason}"
    except Exception as e:
        return False, f"Unexpected error: {e}"


def get_reply_async(history, lang, turn_index, on_done):
    """
    history: list of {"role": "user"|"assistant", "content": str}, most
             recent message last.
    on_done: callback(reply_text, source) where source is one of
             "crisis" | "ai" | "local". Called from a BACKGROUND thread -
             callers must marshal it back to the Tk main thread themselves.
    """
    def worker():
        last_user_msg = history[-1]["content"] if history else ""
        if contains_crisis_language(last_user_msg, lang):
            reply = T("crisis_chat_reply", lang) + f"\n\u260e {HOTLINE_NUMBER}"
            on_done(reply, "crisis")
            return
        try:
            reply = _call_api(history, lang)
            on_done(reply, "ai")
        except Exception as e:
            # Don't hide the failure - print it so it shows up in the
            # terminal/console (or Python logs) for debugging, then fall
            # back to the offline bot so the chat still works.
            print(f"[SISU AI] falling back to offline reply - reason: {e}")
            reply = bot_reply(lang, turn_index)
            on_done(reply, "local")

    threading.Thread(target=worker, daemon=True).start()
