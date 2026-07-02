#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU Mobile - screens.py
Kivy port of every screen in the desktop app (screens.py). Reuses the
same database.py / lang.py / ai_chat.py business logic unchanged - only
the widgets are different (Kivy instead of Tkinter).

Navigation mirrors the desktop pattern: app.show_frame(SomeScreen, **kwargs)
tears down and rebuilds the content area, same as the Tkinter version's
app.show_frame(). Each screen class is a BoxLayout built in __init__.
"""

import uuid
import datetime
import threading

from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.uix.togglebutton import ToggleButton

from database import (
    save_db, HOTLINE_NUMBER, touch_presence, is_online,
    get_saved_api_key, save_api_key, resource_path,
)
from lang import (
    TEXT, T, STAGES, LIKERT_OPTIONS, SAFETY_QUESTION_IDS,
    HIGH_SEVERITY_LABELS, bot_reply, APP_NAME,
)
import ai_chat
import mobile_theme as theme


# --------------------------------------------------------------------------
# Small shared helpers
# --------------------------------------------------------------------------

def show_popup(title, message):
    box = BoxLayout(orientation="vertical", padding=16, spacing=12)
    box.add_widget(Label(text=message, color=theme.TEXT_DARK))
    popup = Popup(title=title, content=box, size_hint=(0.85, 0.4))
    close_btn = theme.styled_button("OK", bg=theme.PRIMARY)
    close_btn.bind(on_release=popup.dismiss)
    box.add_widget(close_btn)
    popup.open()


def show_confirm(title, message, on_yes):
    box = BoxLayout(orientation="vertical", padding=16, spacing=12)
    box.add_widget(Label(text=message, color=theme.TEXT_DARK))
    row = BoxLayout(size_hint_y=None, height=48, spacing=10)
    popup = Popup(title=title, content=box, size_hint=(0.85, 0.4))

    def _yes(*a):
        popup.dismiss()
        on_yes()

    yes_btn = theme.styled_button("Yes", bg=theme.PRIMARY)
    yes_btn.bind(on_release=_yes)
    no_btn = theme.styled_button("No", bg=theme.OFFLINE)
    no_btn.bind(on_release=popup.dismiss)
    row.add_widget(yes_btn)
    row.add_widget(no_btn)
    box.add_widget(row)
    popup.open()


def scrollable_column(spacing=10, padding=16):
    scroll = ScrollView(do_scroll_x=False)
    col = BoxLayout(orientation="vertical", size_hint_y=None, spacing=spacing, padding=padding)
    col.bind(minimum_height=col.setter("height"))
    scroll.add_widget(col)
    return scroll, col


def status_label(record, lang):
    online = is_online(record)
    color = theme.SUCCESS if online else theme.OFFLINE
    text = T("online", lang) if online else T("offline", lang)
    lbl = theme.styled_label(f"\u25CF {text}", color=color, size=12, bold=True)
    lbl.size_hint = (None, None)
    lbl.height = 22
    lbl.width = 90
    return lbl


# --------------------------------------------------------------------------
# Welcome
# --------------------------------------------------------------------------

class WelcomePage(BoxLayout):
    TITLE_KEY = "app_title"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=20)
        self.app = app
        lang = app.lang

        logo_path = resource_path("sisu_logo.png")
        try:
            import os
            if os.path.exists(logo_path):
                self.add_widget(Image(source=logo_path, size_hint_y=None, height=160))
        except Exception:
            pass

        self.add_widget(theme.styled_label(T("welcome", lang), color=theme.PRIMARY,
                                            size=24, bold=True, halign="center", height=44))
        self.add_widget(theme.styled_label(T("app_slogan", lang), color=theme.ACCENT,
                                            size=14, bold=True, halign="center", height=28))

        row = BoxLayout(size_hint_y=None, height=56, spacing=12, padding=(0, 20, 0, 0))
        login_btn = theme.styled_button(T("login", lang), bg=theme.PRIMARY)
        login_btn.bind(on_release=lambda *a: app.show_frame(LoginPage))
        signup_btn = theme.styled_button(T("signup", lang), bg=theme.ACCENT)
        signup_btn.bind(on_release=lambda *a: app.show_frame(SignupRolePage))
        row.add_widget(login_btn)
        row.add_widget(signup_btn)
        self.add_widget(row)
        self.add_widget(BoxLayout())  # spacer


# --------------------------------------------------------------------------
# Login
# --------------------------------------------------------------------------

class LoginPage(BoxLayout):
    TITLE_KEY = "login"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=14)
        self.app = app
        lang = app.lang

        self.add_widget(theme.styled_label(T("username", lang), height=24))
        self.user_input = theme.styled_input()
        self.add_widget(self.user_input)

        self.add_widget(theme.styled_label(T("password", lang), height=24))
        self.pass_input = theme.styled_input(password=True)
        self.add_widget(self.pass_input)

        login_btn = theme.styled_button(T("login", lang), bg=theme.PRIMARY)
        login_btn.bind(on_release=lambda *a: self.do_login())
        self.add_widget(login_btn)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(WelcomePage))
        self.add_widget(back_btn)
        self.add_widget(BoxLayout())

    def do_login(self):
        app = self.app
        username = self.user_input.text.strip()
        password = self.pass_input.text.strip()
        db = app.db
        for role_key, role_name in (("patients", "patient"), ("doctors", "doctor"), ("religious", "religious")):
            users = db[role_key]
            if username in users and users[username]["password"] == password:
                app.current_user = username
                app.current_role = role_name
                app.mark_online_now()
                if role_name == "patient":
                    if users[username].get("assessment"):
                        app.show_frame(PatientDashboard)
                    else:
                        app.show_frame(MCQPage, stage_index=0, answers={})
                elif role_name == "doctor":
                    app.show_frame(DoctorDashboard)
                else:
                    app.show_frame(ReligiousDashboard)
                return
        show_popup(T("app_title", app.lang), T("invalid_login", app.lang))


# --------------------------------------------------------------------------
# Signup - choose role
# --------------------------------------------------------------------------

class SignupRolePage(BoxLayout):
    TITLE_KEY = "signup"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=14)
        self.app = app
        lang = app.lang

        self.add_widget(theme.styled_label(T("choose_role", lang), size=16, bold=True,
                                            halign="center", height=32))

        p_btn = theme.styled_button(T("patient", lang), bg=theme.PRIMARY)
        p_btn.bind(on_release=lambda *a: app.show_frame(SignupPatientPage))
        self.add_widget(p_btn)

        d_btn = theme.styled_button(T("doctor", lang), bg=theme.ACCENT)
        d_btn.bind(on_release=lambda *a: app.show_frame(SignupHelperPage, role="doctor"))
        self.add_widget(d_btn)

        r_btn = theme.styled_button(T("religious", lang), bg=theme.TERTIARY)
        r_btn.bind(on_release=lambda *a: app.show_frame(SignupHelperPage, role="religious"))
        self.add_widget(r_btn)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(WelcomePage))
        self.add_widget(back_btn)
        self.add_widget(BoxLayout())


# --------------------------------------------------------------------------
# Signup - doctor / religious counselor
# --------------------------------------------------------------------------

class SignupHelperPage(BoxLayout):
    TITLE_KEY = "doctor"

    def __init__(self, app, role="doctor", **kwargs):
        super().__init__(orientation="vertical")
        self.app = app
        self.role = role
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        col.add_widget(theme.styled_label(T("full_name", lang), height=22))
        self.name_input = theme.styled_input()
        col.add_widget(self.name_input)

        col.add_widget(theme.styled_label(T("username", lang), height=22))
        self.user_input = theme.styled_input()
        col.add_widget(self.user_input)

        col.add_widget(theme.styled_label(T("password", lang), height=22))
        self.pass_input = theme.styled_input(password=True)
        col.add_widget(self.pass_input)

        if role == "doctor":
            col.add_widget(theme.styled_label(T("clinic_address", lang), height=22))
            self.clinic_input = theme.styled_input()
            col.add_widget(self.clinic_input)
            self.religion_spinner = None
        else:
            col.add_widget(theme.styled_label(T("religion_of_practice", lang), height=22))
            options = [T("muslim", lang), T("christian", lang), T("other_religion", lang)]
            self.religion_spinner = Spinner(text=options[0], values=options,
                                             size_hint_y=None, height=44)
            col.add_widget(self.religion_spinner)
            self.clinic_input = None

        col.add_widget(theme.styled_label(T("cv", lang), height=22))
        self.cv_input = theme.styled_input(multiline=True, height=100)
        col.add_widget(self.cv_input)

        submit_btn = theme.styled_button(T("create_account", lang), bg=theme.PRIMARY)
        submit_btn.bind(on_release=lambda *a: self.do_signup())
        col.add_widget(submit_btn)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(SignupRolePage))
        col.add_widget(back_btn)

    def do_signup(self):
        app = self.app
        lang = app.lang
        name = self.name_input.text.strip()
        username = self.user_input.text.strip()
        password = self.pass_input.text.strip()
        cv = self.cv_input.text.strip()

        if not name or not username or not password:
            show_popup(T("app_title", lang), T("fill_all_fields", lang))
            return

        db_key = "doctors" if self.role == "doctor" else "religious"
        if username in app.db[db_key]:
            show_popup(T("app_title", lang), T("user_exists", lang))
            return

        record = {
            "name": name, "password": password, "cv": cv,
            "rating": 5.0, "rating_count": 0, "patients": [],
        }
        if self.role == "doctor":
            record["clinic_address"] = self.clinic_input.text.strip()
        else:
            record["religion"] = self.religion_spinner.text

        app.db[db_key][username] = record
        save_db(app.db)
        show_popup(T("app_title", lang), T("account_created", lang))
        app.show_frame(LoginPage)


# --------------------------------------------------------------------------
# Signup - patient
# --------------------------------------------------------------------------

class SignupPatientPage(BoxLayout):
    TITLE_KEY = "patient"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical")
        self.app = app
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        col.add_widget(theme.styled_label(T("full_name", lang), height=22))
        self.name_input = theme.styled_input()
        col.add_widget(self.name_input)

        col.add_widget(theme.styled_label(T("username", lang), height=22))
        self.user_input = theme.styled_input()
        col.add_widget(self.user_input)

        col.add_widget(theme.styled_label(T("password", lang), height=22))
        self.pass_input = theme.styled_input(password=True)
        col.add_widget(self.pass_input)

        col.add_widget(theme.styled_label(T("patient_religion", lang), height=22))
        options = [T("muslim", lang), T("christian", lang), T("other_religion", lang)]
        self.religion_spinner = Spinner(text=options[0], values=options,
                                         size_hint_y=None, height=44)
        col.add_widget(self.religion_spinner)

        col.add_widget(theme.styled_label(T("emergency_contact_name", lang), height=22))
        self.contact_name_input = theme.styled_input()
        col.add_widget(self.contact_name_input)

        col.add_widget(theme.styled_label(T("emergency_contact_phone", lang), height=22))
        self.contact_phone_input = theme.styled_input()
        col.add_widget(self.contact_phone_input)

        submit_btn = theme.styled_button(T("create_account", lang), bg=theme.PRIMARY)
        submit_btn.bind(on_release=lambda *a: self.do_signup())
        col.add_widget(submit_btn)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(SignupRolePage))
        col.add_widget(back_btn)

    def do_signup(self):
        app = self.app
        lang = app.lang
        name = self.name_input.text.strip()
        username = self.user_input.text.strip()
        password = self.pass_input.text.strip()

        if not name or not username or not password:
            show_popup(T("app_title", lang), T("fill_all_fields", lang))
            return
        if username in app.db["patients"]:
            show_popup(T("app_title", lang), T("user_exists", lang))
            return

        app.db["patients"][username] = {
            "name": name, "password": password,
            "religion": self.religion_spinner.text,
            "emergency_contact_name": self.contact_name_input.text.strip(),
            "emergency_contact_phone": self.contact_phone_input.text.strip(),
            "assessment": None, "doctor": None, "religious_helper": None,
        }
        save_db(app.db)
        app.current_user = username
        app.current_role = "patient"
        app.mark_online_now()
        show_popup(T("app_title", lang), T("account_created", lang))
        app.show_frame(MCQPage, stage_index=0, answers={})


# --------------------------------------------------------------------------
# MCQ Assessment (multi-stage)
# --------------------------------------------------------------------------

class MCQPage(BoxLayout):
    TITLE_KEY = "start_assessment"

    def __init__(self, app, stage_index=0, answers=None, **kwargs):
        super().__init__(orientation="vertical")
        self.app = app
        self.stage_index = stage_index
        self.answers = answers or {}
        self.groups = {}
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        is_custom_stage = stage_index >= len(STAGES)

        if not is_custom_stage:
            stage = STAGES[stage_index]
            col.add_widget(theme.styled_label(
                f"{T('stage', lang)} {stage_index + 1}/{len(STAGES)}: {stage['title'][lang]}",
                color=theme.PRIMARY, size=17, bold=True, height=36))
            for q in stage["questions"]:
                self._render_question(col, q["id"], q["text"][lang], [o[lang] for o in q["options"]])
        else:
            custom_qs = app.db.get("custom_questions", [])
            col.add_widget(theme.styled_label(T("custom_questions_title", lang),
                                               color=theme.PRIMARY, size=17, bold=True, height=36))
            for q in custom_qs:
                qtext = q.get(f"text_{lang}") or q.get("text_en") or ""
                self._render_question(col, q["id"], qtext, [o[lang] for o in LIKERT_OPTIONS])

        is_last = is_custom_stage or (stage_index == len(STAGES) - 1 and not app.db.get("custom_questions"))
        next_btn = theme.styled_button(T("next", lang) if not is_last else T("submit", lang),
                                        bg=theme.PRIMARY)
        next_btn.bind(on_release=lambda *a: self.go_next())
        col.add_widget(next_btn)

    def _render_question(self, col, qid, text, options):
        card = theme.Card(size_hint_y=None)
        card.add_widget(theme.styled_label(text, bold=True, height=40))
        group_name = f"q_{qid}_{id(self)}"
        self.groups[qid] = (group_name, options)
        opt_box = BoxLayout(orientation="vertical", size_hint_y=None,
                             height=44 * len(options), spacing=4)
        for opt in options:
            tb = ToggleButton(text=opt, group=group_name, size_hint_y=None, height=40,
                               state="down" if self.answers.get(qid) == opt else "normal")
            opt_box.add_widget(tb)
        card.add_widget(opt_box)
        card.height = 40 + 44 * len(options) + 40
        col.add_widget(card)

    def go_next(self):
        app = self.app
        # Read back the selected ToggleButton per question group.
        for qid, (group_name, options) in self.groups.items():
            for widget in self._walk_toggle_buttons():
                if widget.group == group_name and widget.state == "down":
                    self.answers[qid] = widget.text

        next_index = self.stage_index + 1
        total_steps = len(STAGES) + (1 if app.db.get("custom_questions") else 0)

        if next_index < total_steps:
            app.show_frame(MCQPage, stage_index=next_index, answers=self.answers)
        else:
            self.finish_assessment()

    def _walk_toggle_buttons(self):
        stack = [self]
        while stack:
            w = stack.pop()
            if isinstance(w, ToggleButton):
                yield w
            stack.extend(w.children)

    def finish_assessment(self):
        app = self.app
        lang = app.lang
        username = app.current_user
        record = app.db["patients"][username]
        record["assessment"] = {
            "answers": self.answers,
            "submitted_at": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        save_db(app.db)

        risky = any(self.answers.get(qid) in HIGH_SEVERITY_LABELS for qid in SAFETY_QUESTION_IDS)
        risky = risky or any(self.answers.get(qid) in ("غالبًا", "دائمًا") for qid in SAFETY_QUESTION_IDS)

        if risky:
            show_popup(T("app_title", lang), T("high_risk_warning", lang) + f"\n\u260e {HOTLINE_NUMBER}")
        else:
            show_popup(T("app_title", lang), T("assessment_saved", lang))

        app.show_frame(PatientDashboard)


# --------------------------------------------------------------------------
# Patient dashboard
# --------------------------------------------------------------------------

class PatientDashboard(BoxLayout):
    TITLE_KEY = "dashboard"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=12)
        self.app = app
        lang = app.lang
        record = app.db["patients"][app.current_user]

        self.add_widget(theme.styled_label(f"{T('welcome', lang)}, {record['name']}",
                                            color=theme.PRIMARY, size=18, bold=True, height=32))

        btns = [
            (T("my_answers", lang), theme.PRIMARY, lambda: app.show_frame(MyAnswersPage)),
            (T("browse_helpers", lang), theme.ACCENT, lambda: app.show_frame(BrowseHelpersPage)),
            (T("chat_with_bot", lang), theme.TERTIARY, lambda: app.show_frame(ChatBotPage)),
            (T("start_assessment", lang), theme.GOLD,
             lambda: app.show_frame(MCQPage, stage_index=0, answers={})),
        ]
        for label, color, cb in btns:
            b = theme.styled_button(label, bg=color)
            b.bind(on_release=lambda *a, cb=cb: cb())
            self.add_widget(b)

        logout_btn = theme.styled_button(T("logout", lang), bg=theme.OFFLINE)
        logout_btn.bind(on_release=lambda *a: self.logout())
        self.add_widget(logout_btn)
        self.add_widget(BoxLayout())

    def logout(self):
        self.app.current_user = None
        self.app.current_role = None
        self.app.show_frame(WelcomePage)


class MyAnswersPage(BoxLayout):
    TITLE_KEY = "my_answers"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10)
        self.app = app
        lang = app.lang
        record = app.db["patients"][app.current_user]
        assessment = record.get("assessment")

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        if not assessment:
            col.add_widget(theme.styled_label("-", height=30))
        else:
            answers = assessment["answers"]
            for stage in STAGES:
                col.add_widget(theme.styled_label(stage["title"][lang], color=theme.PRIMARY,
                                                    bold=True, size=15, height=30))
                for q in stage["questions"]:
                    ans = answers.get(q["id"], "-")
                    col.add_widget(theme.styled_label(f"{q['text'][lang]}\n   -> {ans}", height=44))

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(PatientDashboard))
        self.add_widget(back_btn)


# --------------------------------------------------------------------------
# Browse helpers
# --------------------------------------------------------------------------

class BrowseHelpersPage(BoxLayout):
    TITLE_KEY = "browse_helpers"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10)
        self.app = app
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        any_helpers = False
        for role_key, role_label in (("doctors", T("doctor", lang)), ("religious", T("religious", lang))):
            helpers = app.db[role_key]
            if not helpers:
                continue
            any_helpers = True
            col.add_widget(theme.styled_label(role_label, color=theme.PRIMARY, bold=True,
                                                size=15, height=30))
            for username, info in helpers.items():
                col.add_widget(self._helper_card(role_key, username, info))

        if not any_helpers:
            col.add_widget(theme.styled_label(T("no_helpers", lang), height=40))

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(PatientDashboard))
        self.add_widget(back_btn)

    def _helper_card(self, role_key, username, info):
        lang = self.app.lang
        card = theme.Card(size_hint_y=None, height=150)
        top = BoxLayout(size_hint_y=None, height=28)
        top.add_widget(theme.styled_label(info["name"], bold=True, size=15))
        top.add_widget(status_label(info, lang))
        card.add_widget(top)

        extra = info.get("clinic_address") if role_key == "doctors" else info.get("religion")
        if extra:
            card.add_widget(theme.styled_label(extra, color=theme.TEXT_MUTED, size=13, height=22))

        rating = info.get("rating", 5.0)
        card.add_widget(theme.styled_label(f"{T('rating', lang)}: {'*' * int(round(rating))} ({rating:.1f})",
                                            color=theme.GOLD, height=22))

        req_btn = theme.styled_button(T("request_chat", lang), bg=theme.PRIMARY, height=40)
        req_btn.bind(on_release=lambda *a: self.request_chat(role_key, username))
        card.add_widget(req_btn)
        return card

    def request_chat(self, role_key, helper_username):
        app = self.app
        req = {
            "id": str(uuid.uuid4()),
            "patient": app.current_user,
            "helper": helper_username,
            "helper_role": role_key,
            "status": "pending",
        }
        app.db.setdefault("chat_requests", []).append(req)
        save_db(app.db)
        show_popup(T("app_title", app.lang), T("pending", app.lang))


# --------------------------------------------------------------------------
# Chat with AI bot
# --------------------------------------------------------------------------

class ChatBotPage(BoxLayout):
    TITLE_KEY = "chat_with_bot"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=8)
        self.app = app
        self._alive = True
        lang = app.lang

        status_row = BoxLayout(size_hint_y=None, height=32)
        connected = ai_chat.has_api_key()
        status_text = T("ai_connected", lang) if connected else T("ai_offline_mode", lang)
        status_color = theme.PRIMARY if connected else theme.TEXT_MUTED
        status_row.add_widget(theme.styled_label(status_text, color=status_color, size=12, bold=True))
        settings_btn = theme.styled_button(T("ai_settings", lang), bg=theme.CARD_BG, fg=theme.ACCENT,
                                            size_hint=(None, None), width=110, height=32)
        settings_btn.bind(on_release=lambda *a: app.show_frame(AISettingsPage))
        status_row.add_widget(settings_btn)
        self.add_widget(status_row)

        self.scroll, self.chat_col = scrollable_column(spacing=6, padding=6)
        self.add_widget(self.scroll)

        self.typing_label = theme.styled_label("", color=theme.TEXT_MUTED, size=12, height=20)
        self.add_widget(self.typing_label)

        entry_row = BoxLayout(size_hint_y=None, height=48, spacing=8)
        self.msg_input = theme.styled_input(hint_text=T("send", lang))
        entry_row.add_widget(self.msg_input)
        self.send_btn = theme.styled_button(T("send", lang), bg=theme.PRIMARY, size_hint=(None, None),
                                             width=90, height=44)
        self.send_btn.bind(on_release=lambda *a: self.send())
        entry_row.add_widget(self.send_btn)
        self.add_widget(entry_row)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(PatientDashboard))
        self.add_widget(back_btn)

        if app.chat_history:
            for turn in app.chat_history:
                who = "You" if turn["role"] == "user" else "SISU"
                self._append(f"{who}: {turn['content']}")
        else:
            self._append(f"SISU: {T('chat_intro_bot', lang)}")

        if not connected and not getattr(app, "_ai_setup_prompted", False):
            app._ai_setup_prompted = True
            Clock.schedule_once(lambda dt: self._prompt_first_run_setup(), 0.4)

    def _prompt_first_run_setup(self):
        lang = self.app.lang
        show_confirm(T("app_title", lang), T("ai_first_run_prompt", lang),
                     lambda: self.app.show_frame(AISettingsPage))

    def send(self):
        text = self.msg_input.text.strip()
        if not text:
            return
        self.msg_input.text = ""
        self._append(f"You: {text}")
        self.app.chat_history.append({"role": "user", "content": text})

        self.send_btn.disabled = True
        self.typing_label.text = T("ai_typing", self.app.lang)

        history_snapshot = list(self.app.chat_history)
        lang = self.app.lang
        turn = self.app.bot_turn
        self.app.bot_turn += 1

        def on_done(reply, source):
            Clock.schedule_once(lambda dt: self._handle_reply(reply, source))

        ai_chat.get_reply_async(history_snapshot, lang, turn, on_done)

    def _handle_reply(self, reply, source):
        if not self._alive:
            return
        self.typing_label.text = ""
        self.send_btn.disabled = False
        self._append(f"SISU: {reply}")
        self.app.chat_history.append({"role": "assistant", "content": reply})

    def _append(self, text):
        self.chat_col.add_widget(theme.styled_label(text, height=max(30, 20 * (len(text) // 40 + 1))))


class AISettingsPage(BoxLayout):
    TITLE_KEY = "ai_settings"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=12)
        self.app = app
        lang = app.lang

        self.add_widget(theme.styled_label(T("ai_api_key_label", lang), height=44))
        self.key_input = theme.styled_input(password=True)
        existing = get_saved_api_key()
        if existing:
            self.key_input.text = existing
        self.add_widget(self.key_input)

        row = BoxLayout(size_hint_y=None, height=48, spacing=8)
        save_btn = theme.styled_button(T("save_key", lang), bg=theme.PRIMARY)
        save_btn.bind(on_release=lambda *a: self.save())
        self.test_btn = theme.styled_button(T("test_connection", lang), bg=theme.ACCENT)
        self.test_btn.bind(on_release=lambda *a: self.test())
        row.add_widget(save_btn)
        row.add_widget(self.test_btn)
        self.add_widget(row)

        self.status_label = theme.styled_label("", color=theme.TEXT_MUTED, size=13, height=60)
        self.add_widget(self.status_label)

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(ChatBotPage))
        self.add_widget(back_btn)
        self.add_widget(BoxLayout())

    def save(self):
        save_api_key(self.key_input.text.strip())
        show_popup(T("app_title", self.app.lang), T("key_saved", self.app.lang))
        self.app.show_frame(ChatBotPage)

    def test(self):
        save_api_key(self.key_input.text.strip())
        self.test_btn.disabled = True
        self.status_label.text = T("testing_connection", self.app.lang)

        def worker():
            ok, message = ai_chat.test_connection()
            Clock.schedule_once(lambda dt: self._show_result(ok, message))

        threading.Thread(target=worker, daemon=True).start()

    def _show_result(self, ok, message):
        self.test_btn.disabled = False
        if ok:
            self.status_label.text = T("connection_ok", self.app.lang)
            self.status_label.color = theme.SUCCESS
        elif message == "no_key":
            self.status_label.text = T("no_key_entered", self.app.lang)
            self.status_label.color = theme.DANGER
        else:
            self.status_label.text = f"{T('connection_failed', self.app.lang)} {message}"
            self.status_label.color = theme.DANGER


# --------------------------------------------------------------------------
# Doctor / religious dashboards
# --------------------------------------------------------------------------

class DoctorDashboard(BoxLayout):
    TITLE_KEY = "dashboard"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=12)
        self.app = app
        lang = app.lang
        info = app.db["doctors"][app.current_user]

        self.add_widget(theme.styled_label(f"{T('welcome', lang)}, Dr. {info['name']}",
                                            color=theme.PRIMARY, size=18, bold=True, height=32))

        btns = [
            (T("view_patients", lang), theme.PRIMARY, lambda: app.show_frame(ViewPatientsPage)),
            (T("chat_requests", lang), theme.ACCENT, lambda: app.show_frame(HelperChatRequestsPage)),
            (T("add_question", lang), theme.TERTIARY, lambda: app.show_frame(AddQuestionPage)),
        ]
        for label, color, cb in btns:
            b = theme.styled_button(label, bg=color)
            b.bind(on_release=lambda *a, cb=cb: cb())
            self.add_widget(b)

        logout_btn = theme.styled_button(T("logout", lang), bg=theme.OFFLINE)
        logout_btn.bind(on_release=lambda *a: self.logout())
        self.add_widget(logout_btn)
        self.add_widget(BoxLayout())

    def logout(self):
        self.app.current_user = None
        self.app.current_role = None
        self.app.show_frame(WelcomePage)


class ReligiousDashboard(BoxLayout):
    TITLE_KEY = "dashboard"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=20, spacing=12)
        self.app = app
        lang = app.lang
        info = app.db["religious"][app.current_user]

        self.add_widget(theme.styled_label(f"{T('welcome', lang)}, {info['name']}",
                                            color=theme.PRIMARY, size=18, bold=True, height=32))

        req_btn = theme.styled_button(T("chat_requests", lang), bg=theme.ACCENT)
        req_btn.bind(on_release=lambda *a: app.show_frame(HelperChatRequestsPage))
        self.add_widget(req_btn)

        logout_btn = theme.styled_button(T("logout", lang), bg=theme.OFFLINE)
        logout_btn.bind(on_release=lambda *a: self.logout())
        self.add_widget(logout_btn)
        self.add_widget(BoxLayout())

    def logout(self):
        self.app.current_user = None
        self.app.current_role = None
        self.app.show_frame(WelcomePage)


class ViewPatientsPage(BoxLayout):
    TITLE_KEY = "view_patients"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10)
        self.app = app
        lang = app.lang
        patients = app.db["patients"]

        if not patients:
            self.add_widget(theme.styled_label(T("no_patients_yet", lang), height=40))
        else:
            self.add_widget(theme.styled_label(T("select_patient", lang), bold=True, size=14, height=28))
            scroll, col = scrollable_column()
            self.add_widget(scroll)
            for uname, record in patients.items():
                col.add_widget(self._patient_card(uname, record))

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(DoctorDashboard))
        self.add_widget(back_btn)

    def _patient_card(self, uname, record):
        lang = self.app.lang
        card = theme.Card(size_hint_y=None)
        top = BoxLayout(size_hint_y=None, height=28)
        top.add_widget(theme.styled_label(f"{record['name']} ({uname})", bold=True, size=14))
        top.add_widget(status_label(record, lang))
        card.add_widget(top)

        lines = [f"{T('patient_religion', lang)}: {record.get('religion', '-')}",
                 f"{T('emergency_contact_name', lang)}: {record.get('emergency_contact_name', '-')}",
                 f"{T('emergency_contact_phone', lang)}: {record.get('emergency_contact_phone', '-')}"]
        assessment = record.get("assessment")
        if assessment:
            answers = assessment["answers"]
            for stage in STAGES:
                lines.append(stage["title"][lang])
                for q in stage["questions"]:
                    ans = answers.get(q["id"], "-")
                    lines.append(f"  {q['text'][lang]} -> {ans}")
        else:
            lines.append("-")

        body_text = "\n".join(lines)
        lbl = theme.styled_label(body_text, size=12)
        lbl.height = max(60, 18 * (body_text.count("\n") + 2))
        card.add_widget(lbl)
        card.height = 28 + lbl.height + 24
        return card


# --------------------------------------------------------------------------
# Chat requests (doctor / religious side)
# --------------------------------------------------------------------------

class HelperChatRequestsPage(BoxLayout):
    TITLE_KEY = "chat_requests"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10)
        self.app = app
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        my_requests = [r for r in app.db.get("chat_requests", []) if r["helper"] == app.current_user]
        if not my_requests:
            col.add_widget(theme.styled_label("-", height=40))
        for req in my_requests:
            col.add_widget(self._request_row(req))

        back_target = DoctorDashboard if app.current_role == "doctor" else ReligiousDashboard
        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(back_target))
        self.add_widget(back_btn)

    def _request_row(self, req):
        app = self.app
        lang = app.lang
        patient_record = app.db["patients"].get(req["patient"], {})
        patient_name = patient_record.get("name", req["patient"])
        status_text = T(req["status"], lang) if req["status"] in ("pending", "accepted") else req["status"]

        card = theme.Card(size_hint_y=None, height=100)
        top = BoxLayout(size_hint_y=None, height=28)
        top.add_widget(theme.styled_label(f"{patient_name} - {status_text}", size=13))
        top.add_widget(status_label(patient_record, lang))
        card.add_widget(top)

        row = BoxLayout(size_hint_y=None, height=44, spacing=8)
        if req["status"] == "pending":
            accept_btn = theme.styled_button(T("accept", lang), bg=theme.ACCENT, height=40)
            accept_btn.bind(on_release=lambda *a, r=req: self.accept(r))
            decline_btn = theme.styled_button(T("decline", lang), bg=theme.DANGER, height=40)
            decline_btn.bind(on_release=lambda *a, r=req: self.decline(r))
            row.add_widget(accept_btn)
            row.add_widget(decline_btn)
        else:
            open_btn = theme.styled_button(T("chat_with", lang), bg=theme.PRIMARY, height=40)
            open_btn.bind(on_release=lambda *a, r=req: self.open_chat(r))
            row.add_widget(open_btn)
        card.add_widget(row)
        return card

    def accept(self, req):
        req["status"] = "accepted"
        save_db(self.app.db)
        self.app.show_frame(HelperChatRequestsPage)

    def decline(self, req):
        self.app.db["chat_requests"].remove(req)
        save_db(self.app.db)
        self.app.show_frame(HelperChatRequestsPage)

    def open_chat(self, req):
        self.app.show_frame(DirectChatPage, chat_id=req["id"], other_user=req["patient"])


class DirectChatPage(BoxLayout):
    """Poll-based live chat with the other party, matching the desktop's
    3-second refresh via a shared database file/service."""
    TITLE_KEY = "chat_requests"
    POLL_SECONDS = 3

    def __init__(self, app, chat_id, other_user, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=8)
        self.app = app
        self.chat_id = chat_id
        self.other_user = other_user
        self._alive = True
        lang = app.lang

        header = BoxLayout(size_hint_y=None, height=32)
        header.add_widget(theme.styled_label(f"{T('chat_with', lang)} {other_user}", bold=True, size=15))
        self.status_holder = BoxLayout(size_hint=(None, None), size=(100, 28))
        header.add_widget(self.status_holder)
        self.add_widget(header)
        self._render_status()

        self.scroll, self.chat_col = scrollable_column(spacing=4, padding=6)
        self.add_widget(self.scroll)
        self._rendered_count = 0
        self._render_new_messages()

        entry_row = BoxLayout(size_hint_y=None, height=48, spacing=8)
        self.msg_input = theme.styled_input()
        entry_row.add_widget(self.msg_input)
        send_btn = theme.styled_button(T("send", lang), bg=theme.PRIMARY, size_hint=(None, None),
                                        width=90, height=44)
        send_btn.bind(on_release=lambda *a: self.send())
        entry_row.add_widget(send_btn)
        self.add_widget(entry_row)

        back_target = (DoctorDashboard if app.current_role == "doctor" else
                       ReligiousDashboard if app.current_role == "religious" else PatientDashboard)
        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(back_target))
        self.add_widget(back_btn)

        self._poll_event = Clock.schedule_interval(lambda dt: self._poll(), self.POLL_SECONDS)
        self.bind(parent=self._on_parent_change)

    def _on_parent_change(self, instance, value):
        if value is None:
            self._alive = False
            if self._poll_event:
                self._poll_event.cancel()

    def _other_record(self):
        app = self.app
        for role_key in ("patients", "doctors", "religious"):
            if self.other_user in app.db.get(role_key, {}):
                return app.db[role_key][self.other_user]
        return {}

    def _render_status(self):
        self.status_holder.clear_widgets()
        self.status_holder.add_widget(status_label(self._other_record(), self.app.lang))

    def _render_new_messages(self):
        msgs = self.app.db.get("chat_logs", {}).get(self.chat_id, [])
        for msg in msgs[self._rendered_count:]:
            self.chat_col.add_widget(theme.styled_label(f"{msg['sender']}: {msg['text']}", height=30))
        self._rendered_count = len(msgs)

    def send(self):
        text = self.msg_input.text.strip()
        if not text:
            return
        self.msg_input.text = ""
        entry = {"sender": self.app.current_user, "text": text,
                  "time": datetime.datetime.now().isoformat(timespec="seconds")}
        self.app.db.setdefault("chat_logs", {}).setdefault(self.chat_id, []).append(entry)
        self.app.mark_online_now()
        save_db(self.app.db)
        self._render_new_messages()

    def _poll(self):
        if not self._alive:
            return
        self._render_status()
        self._render_new_messages()


# --------------------------------------------------------------------------
# Doctor adds a custom question
# --------------------------------------------------------------------------

class AddQuestionPage(BoxLayout):
    TITLE_KEY = "add_question"

    def __init__(self, app, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10)
        self.app = app
        lang = app.lang

        scroll, col = scrollable_column()
        self.add_widget(scroll)

        col.add_widget(theme.styled_label(T("question_text_en", lang), height=24))
        self.en_input = theme.styled_input(multiline=True, height=80)
        col.add_widget(self.en_input)

        col.add_widget(theme.styled_label(T("question_text_ar", lang), height=24))
        self.ar_input = theme.styled_input(multiline=True, height=80)
        col.add_widget(self.ar_input)

        submit_btn = theme.styled_button(T("submit", lang), bg=theme.PRIMARY)
        submit_btn.bind(on_release=lambda *a: self.save_question())
        col.add_widget(submit_btn)

        col.add_widget(theme.styled_label("\u2014", height=20))
        for q in app.db.get("custom_questions", []):
            col.add_widget(theme.styled_label(f"- {q.get('text_en', '')} / {q.get('text_ar', '')}", height=30))

        back_btn = theme.styled_button(T("back", lang), bg=theme.OFFLINE)
        back_btn.bind(on_release=lambda *a: app.show_frame(DoctorDashboard))
        self.add_widget(back_btn)

    def save_question(self):
        app = self.app
        lang = app.lang
        en = self.en_input.text.strip()
        ar = self.ar_input.text.strip()
        if not en and not ar:
            show_popup(T("app_title", lang), T("fill_all_fields", lang))
            return
        q = {
            "id": f"custom_{uuid.uuid4().hex[:8]}",
            "text_en": en, "text_ar": ar, "added_by": app.current_user,
        }
        app.db.setdefault("custom_questions", []).append(q)
        save_db(app.db)
        show_popup(T("app_title", lang), T("saved", lang))
        app.show_frame(AddQuestionPage)
