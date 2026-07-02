#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU Mobile - main.py
Kivy port of the SISU desktop app, built to run on Android (and iOS, with
extra tooling) via Buildozer. Reuses database.py, lang.py, and ai_chat.py
completely unchanged from the desktop version - only the UI layer
(this file + mobile_theme.py + screens.py) is Kivy instead of Tkinter.

Run on a desktop for quick testing:   python main.py   (needs `pip install kivy`)
Build the Android .apk:               see README_BUILD.md
"""

import os

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.graphics import Color, Rectangle

from database import load_db, save_db, resource_path, touch_presence, ROLE_KEYS
from lang import T, APP_NAME
import mobile_theme as theme

HEARTBEAT_SECONDS = 20
LOGO_SMALL = "sisu_logo_small.png"


class TopBar(BoxLayout):
    def __init__(self, app, title_key, refresh_cls, refresh_kwargs=None, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None, height=64,
                          padding=[12, 6, 12, 6], **kwargs)
        with self.canvas.before:
            Color(*theme.PRIMARY_DARK)
            self._bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update, size=self._update)

        logo_path = resource_path(LOGO_SMALL)
        if os.path.exists(logo_path):
            self.add_widget(Image(source=logo_path, size_hint=(None, None),
                                   size=(40, 40)))

        title_box = BoxLayout(orientation="vertical")
        title_box.add_widget(Label(text=T(title_key, app.lang), bold=True,
                                    color=theme.WHITE, font_size=17,
                                    halign="left", valign="middle"))
        title_box.add_widget(Label(text=T("app_slogan", app.lang), color=(0.85, 0.8, 0.95, 1),
                                    font_size=10, bold=True, halign="left", valign="middle"))
        self.add_widget(title_box)

        lang_btn = theme.styled_button("AR" if app.lang == "en" else "EN",
                                        bg=theme.ACCENT, size_hint=(None, None),
                                        width=56, height=36)
        lang_btn.bind(on_release=lambda *a: app.toggle_language(refresh_cls, **(refresh_kwargs or {})))
        self.add_widget(lang_btn)

    def _update(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size


class HotlineFooter(BoxLayout):
    def __init__(self, app, **kwargs):
        super().__init__(size_hint_y=None, height=34, **kwargs)
        with self.canvas.before:
            Color(*theme.DANGER)
            self._bg = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update, size=self._update)
        from database import HOTLINE_NUMBER
        self.add_widget(Label(text=f"\u260e  {T('hotline_label', app.lang)}: {HOTLINE_NUMBER}",
                               color=theme.WHITE, bold=True, font_size=13))

    def _update(self, *args):
        self._bg.pos = self.pos
        self._bg.size = self.size


class SISUMobileApp(App):
    title = APP_NAME

    def build(self):
        Window.clearcolor = theme.BG_TOP

        self.db = load_db()
        self.lang = "en"
        self.current_user = None
        self.current_role = None
        self.active_chat_id = None
        self.bot_turn = 0
        self.chat_history = []

        self.root_box = BoxLayout(orientation="vertical")
        self.content_holder = BoxLayout(orientation="vertical")
        self.root_box.add_widget(self.content_holder)

        # Import here (after kivy App exists) to avoid circular import
        # issues between screens.py and this module.
        from screens import WelcomePage
        self.show_frame(WelcomePage)

        Clock.schedule_interval(lambda dt: self.heartbeat(), HEARTBEAT_SECONDS)
        return self.root_box

    # ---- navigation --------------------------------------------------
    def show_frame(self, screen_cls, **kwargs):
        self.content_holder.clear_widgets()
        wrapper = BoxLayout(orientation="vertical")
        wrapper.add_widget(TopBar(self, getattr(screen_cls, "TITLE_KEY", "app_title"),
                                   screen_cls, kwargs))
        body = screen_cls(self, **kwargs)
        wrapper.add_widget(body)
        wrapper.add_widget(HotlineFooter(self))
        self.content_holder.add_widget(wrapper)

    def toggle_language(self, refresh_cls, **kwargs):
        self.lang = "ar" if self.lang == "en" else "en"
        self.show_frame(refresh_cls, **kwargs)

    # ---- presence ------------------------------------------------------
    def heartbeat(self):
        if self.current_user and self.current_role:
            role_key = ROLE_KEYS.get(self.current_role)
            if role_key:
                touch_presence(self.db, role_key, self.current_user)
                save_db(self.db)

    def mark_online_now(self):
        if self.current_user and self.current_role:
            role_key = ROLE_KEYS.get(self.current_role)
            if role_key:
                touch_presence(self.db, role_key, self.current_user)
                save_db(self.db)


if __name__ == "__main__":
    SISUMobileApp().run()
