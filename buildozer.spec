[app]
title = SISU
package.name = sisu
package.domain = org.sisu.app

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt

version = 1.0

# database.py, lang.py, ai_chat.py, mobile_theme.py, screens.py, main.py
requirements = python3,kivy

# App icon / presplash - reuse the existing logo. Comment out if you'd
# rather let Buildozer use its defaults.
icon.filename = %(source.dir)s/sisu_logo.png
presplash.filename = %(source.dir)s/sisu_logo.png

orientation = portrait
fullscreen = 0

# Needed for the internet-connected AI chatbot (ai_chat.py uses HTTPS).
android.permissions = INTERNET

# Reasonable modern defaults; raise minapi if you hit compatibility
# issues with very old devices, but 21 covers the vast majority.
android.minapi = 21
android.api = 33
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a

[buildozer]
log_level = 2
warn_on_root = 1
