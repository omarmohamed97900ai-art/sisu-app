# SISU Mobile — build instructions

This folder is a Kivy port of the SISU desktop app, structured to be
compiled into an Android `.apk` with **Buildozer**. I couldn't compile the
`.apk` for you directly — that step needs the Android SDK/NDK and Java
toolchain (several GB of downloads), which requires an internet-connected
build machine. Everything below runs on your own computer.

## What's in this folder

| File | Purpose |
|---|---|
| `main.py` | Kivy app entry point (equivalent of the desktop `main.py`) |
| `mobile_theme.py` | Kivy widget styling matching the desktop brand colors |
| `screens.py` | All 17 screens, Kivy version of the desktop `screens.py` |
| `database.py` | **Unchanged** from desktop — JSON storage, presence tracking |
| `lang.py` | **Unchanged** from desktop — EN/AR strings, assessment questions |
| `ai_chat.py` | **Unchanged** from desktop — OpenAI-compatible chat + Test Connection |
| `buildozer.spec` | Android build configuration |
| `sisu_logo.png`, `sisu_logo_small.png` | App icon / branding |

## 1. Quick desktop test first (recommended)

Before building for Android, run it on your computer to catch any issues
fast — Kivy runs fine on Windows/Mac/Linux, not just mobile:

```bash
pip install kivy
python main.py
```

This uses a Kivy window instead of a phone screen, but exercises all the
same screens and logic.

## 2. Building the actual .apk

Buildozer only runs on **Linux** (native or WSL2 on Windows). On macOS
you'll want a Linux VM or Docker for this step.

```bash
# On Ubuntu/Debian (or WSL2 Ubuntu):
sudo apt update
sudo apt install -y python3-pip build-essential git python3-dev \
    ffmpeg libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev libsdl2-ttf-dev \
    libportmidi-dev libswscale-dev libavformat-dev libavcodec-dev zlib1g-dev \
    openjdk-17-jdk unzip

pip install --upgrade buildozer cython

cd SISU_mobile
buildozer android debug
```

The first run downloads the Android SDK/NDK automatically (this is the
part that needs internet access and can take 20–60 minutes depending on
your connection). Subsequent builds are much faster.

When it finishes, the `.apk` will be at:

```
bin/sisu-1.0-arm64-v8a_armeabi-v7a-debug.apk
```

## 3. Installing it on your phone

- Copy the `.apk` to your Android device (USB, email, cloud drive, etc.)
- On the phone, enable "Install unknown apps" for whichever app you used
  to open the file (Settings → Apps → Special access), then tap the file.
- Or, with your phone plugged in and USB debugging enabled:
  ```bash
  buildozer android deploy run
  ```

## 4. Setting up the AI chatbot on the phone

Same as the desktop app — nothing is hardcoded. On first opening "Chat
with SISU AI" with no key configured, the app will prompt you to go to
**AI Settings**. Paste your OpenAI API key there and tap **Test
Connection** to confirm it works before relying on it.

## Notes / limitations of this port

- **Multi-user chat** (`chat_logs`, "online/offline" presence) works by
  reading/writing a shared `sisu_data/database.json` file, same as
  desktop. On a single phone this file is private to the app, so doctor
  ↔ patient chat across *different phones* won't sync automatically the
  way it does when multiple desktop instances share one folder — that
  would need a small backend/API (e.g. a lightweight Flask server) if
  you want true cross-device sync. Happy to help build that if needed.
- Only Android is covered here. Building for iOS needs a Mac with Xcode
  and a different toolchain (`kivy-ios`), which I can walk through
  separately if you need it.
- Styling is a lighter, mobile-adapted version of the desktop's
  gradient/watermark look (Kivy's layout model works differently from
  Tkinter's canvas-based one) — same colors and screens, simpler visuals.
