#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISU Mobile - mobile_theme.py
Kivy color palette (matching the desktop app's brand colors) and small
reusable widget builders so screens.py doesn't repeat styling code.
"""

from kivy.graphics import Color, RoundedRectangle
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout
from kivy.utils import get_color_from_hex as hx

# --------------------------------------------------------------------------
# Brand palette (same hex values as the desktop theme.py)
# --------------------------------------------------------------------------
PRIMARY_DARK = hx("#2A1B4D")
PRIMARY = hx("#3B2170")
PRIMARY_LIGHT = hx("#6C3FA8")
ACCENT = hx("#E0578A")
ACCENT_LIGHT = hx("#F0A6C4")
TERTIARY = hx("#7B4FCC")
DANGER = hx("#D64550")
DANGER_DARK = hx("#B23440")
GOLD = hx("#F0A93B")
SUCCESS = hx("#33C481")
OFFLINE = hx("#9A93A8")

BG_TOP = hx("#F8F3FC")
CARD_BG = hx("#FFFFFF")
CARD_BORDER = hx("#E9DFF5")
TEXT_DARK = hx("#241934")
TEXT_MUTED = hx("#7A7089")
WHITE = hx("#FFFFFF")


class Card(BoxLayout):
    """A rounded white card with a soft border, matching the desktop
    'card' look. Height must be set by the caller (size_hint_y=None)."""

    def __init__(self, **kwargs):
        kwargs.setdefault("orientation", "vertical")
        kwargs.setdefault("padding", 16)
        kwargs.setdefault("spacing", 10)
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*CARD_BORDER)
            self._border = RoundedRectangle(pos=self.pos, size=self.size, radius=[14])
            Color(*CARD_BG)
            self._bg = RoundedRectangle(
                pos=(self.pos[0] + 2, self.pos[1] + 2),
                size=(self.size[0] - 4, self.size[1] - 4),
                radius=[12],
            )
        self.bind(pos=self._update, size=self._update)

    def _update(self, *args):
        self._border.pos = self.pos
        self._border.size = self.size
        self._bg.pos = (self.pos[0] + 2, self.pos[1] + 2)
        self._bg.size = (self.size[0] - 4, self.size[1] - 4)


def styled_button(text, bg=PRIMARY, fg=WHITE, height=48, font_size=16, **kwargs):
    btn = Button(
        text=text,
        size_hint_y=None,
        height=height,
        background_normal="",
        background_down="",
        background_color=bg,
        color=fg,
        font_size=font_size,
        bold=True,
        **kwargs,
    )
    return btn


def styled_label(text, color=TEXT_DARK, size=15, bold=False, halign="left", **kwargs):
    lbl = Label(
        text=text,
        color=color,
        font_size=size,
        bold=bold,
        halign=halign,
        valign="middle",
        size_hint_y=None,
        **kwargs,
    )
    lbl.bind(size=lambda *a: setattr(lbl, "text_size", lbl.size))
    lbl.bind(texture_size=lambda *a: setattr(lbl, "height", max(30, lbl.texture_size[1] + 6)))
    return lbl


def styled_input(hint_text="", password=False, multiline=False, height=44, **kwargs):
    ti = TextInput(
        hint_text=hint_text,
        password=password,
        multiline=multiline,
        size_hint_y=None,
        height=height if not multiline else 100,
        font_size=15,
        padding=[10, 10, 10, 10],
        background_color=(1, 1, 1, 1),
        foreground_color=TEXT_DARK,
        **kwargs,
    )
    return ti


def status_badge_text(online):
    return ("\u25CF Online" if online else "\u25CB Offline")
