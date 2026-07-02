#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU - database.py
Persistent storage layer: paths, JSON database load/save, the default
database schema (patients / doctors / religious / chats / etc), and
lightweight "presence" (online/offline) tracking for the chat system.
"""

import json
import os
import sys
import time

# --------------------------------------------------------------------------
# Paths & persistent storage
# --------------------------------------------------------------------------


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller .exe"""
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


DATA_DIR = os.path.join(os.path.abspath(os.path.dirname(sys.argv[0])), "sisu_data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "database.json")

# File used to store an OpenAI-compatible API key locally so the AI chatbot
# can work without requiring an environment variable. This file lives next
# to the database (never bundled into the exe) and is optional - the app
# runs fine without it, just with the offline rule-based chatbot instead.
API_KEY_PATH = os.path.join(DATA_DIR, "api_key.txt")

HOTLINE_NUMBER = "16328"

# How long (seconds) since a user's last heartbeat before we consider them
# "offline" again.
ONLINE_THRESHOLD_SECONDS = 60

DEFAULT_DB = {
    "patients": {},      # username -> {...}
    "doctors": {},       # username -> {...}
    "religious": {},     # username -> {...}
    "custom_questions": [],   # list of {id, text_en, text_ar, added_by}
    "chat_requests": [],      # {id, patient, helper, status}
    "chat_logs": {}           # chat_id -> list of {sender, text, time}
}


def load_db():
    if not os.path.exists(DB_PATH):
        save_db(DEFAULT_DB)
        return json.loads(json.dumps(DEFAULT_DB))
    with open(DB_PATH, "r", encoding="utf-8") as f:
        try:
            db = json.load(f)
        except Exception:
            db = json.loads(json.dumps(DEFAULT_DB))
    # Make sure older database files gain any new top-level keys.
    for key, default_value in DEFAULT_DB.items():
        db.setdefault(key, json.loads(json.dumps(default_value)))
    return db


def save_db(db):
    with open(DB_PATH, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------
# Presence ("online" / "offline") tracking
# --------------------------------------------------------------------------
#
# Every logged-in user's app instance calls touch_presence() every so often
# (see SISUApp.heartbeat in main.py). We just stamp the record with the
# current unix time; anyone whose stamp is "fresh enough" is shown as
# online everywhere in the UI (browse list, chat requests, direct chat
# header, patient list).

ROLE_KEYS = {"patient": "patients", "doctor": "doctors", "religious": "religious"}


def touch_presence(db, role_key, username):
    """Mark a user as active right now."""
    record = db.get(role_key, {}).get(username)
    if record is not None:
        record["last_active"] = time.time()


def is_online(record):
    if not record:
        return False
    ts = record.get("last_active")
    if not ts:
        return False
    try:
        return (time.time() - float(ts)) < ONLINE_THRESHOLD_SECONDS
    except (TypeError, ValueError):
        return False


# --------------------------------------------------------------------------
# AI chatbot API key (optional, for the internet-connected chatbot)
# --------------------------------------------------------------------------

def get_saved_api_key():
    if os.path.exists(API_KEY_PATH):
        try:
            with open(API_KEY_PATH, "r", encoding="utf-8") as f:
                key = f.read().strip()
                return key or None
        except Exception:
            return None
    return None


def save_api_key(key):
    key = (key or "").strip()
    with open(API_KEY_PATH, "w", encoding="utf-8") as f:
        f.write(key)
