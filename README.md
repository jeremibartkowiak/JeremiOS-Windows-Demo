<div align="center">

# JeremiOS Windows Demo

**A lightweight Python/Tkinter desktop environment & launcher demo for Windows.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)](#)
[![Version](https://img.shields.io/badge/Version-v1.2%20(Windows%20Demo)-orange)](#roadmap)

</div>

---

## Overview

**JeremiOS v1.2** is a simulated desktop environment built in Python with Tkinter. It provides a customizable desktop shell with app/file shortcuts, a taskbar, a PIN lock screen, and built-in utilities — packaged with a Windows GUI installer.

> **Roadmap:** This repository currently hosts **JeremiOS v1.2 (Windows Demo)**. The upcoming **JeremiOS 2.0** will transition into a real Linux-based desktop environment and custom OS launcher.

## Features

- **Customizable Desktop** — change wallpaper images, solid background colors, screen resolution, fullscreen mode (`F11`), and system fonts.
- **Desktop Shortcuts** — right-click anywhere to add or remove shortcuts for `.exe` apps, `.py` scripts, documents, or URLs.
- **Taskbar & System Tray** — live clock, battery status indicator, and power menu.
- **PIN Lock Screen** — lock screen with an on-screen PIN keypad and an optional bouncing screensaver image.
- **Built-in Utilities** — File Explorer, Terminal launcher, Text Editor, and Settings panel.
- **Windows Installer** — GUI installer (`JeremiOS-installer/installer.py`) with Desktop and Start Menu shortcut creation via `launcher.vbs`.

## Getting Started

### Prebuilt Release (No Python Required)

Download `JeremiOS-Installer-v1.2.exe` or the portable `JeremiOS-v1.2-win64.zip` from the [GitHub Releases](https://github.com/jeremibartkowiak/JeremiOS/releases) page.

### Run from Source

**Prerequisites:** Python 3.10+ (with Tkinter included) on Windows 10 / 11.

### Installation & Running

1. **Clone the repository:**
   ```bash
   git clone https://github.com/jeremibartkowiak/JeremiOS.git
   cd JeremiOS
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch JeremiOS:**
   ```bash
   cd JeremiOS
   python JeremiOS.py
   ```
   Or double-click `JeremiOS/launcher.vbs` to start without a console window.

4. **Optional — Install via GUI Installer:**
   ```bash
   python JeremiOS-installer/installer.py
   ```

## Roadmap

- [x] **v1.2 (Windows Demo)** — Clean Python/Tkinter desktop shell, AppData JSON config, and standalone Windows `.exe` / `.zip` release.
- [ ] **v2.0 (Linux Edition)** — Real Linux desktop environment / session launcher replacing the simulated Windows shell.
