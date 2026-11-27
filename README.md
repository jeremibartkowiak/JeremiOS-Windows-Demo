<div align="center">

# JeremiOS

**A lightweight Python/Tkinter desktop environment & launcher demo for Windows.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?logo=windows&logoColor=white)](#)
[![Status](https://img.shields.io/badge/Edition-Windows%20Demo%20(v1.x)-orange)](#roadmap)

</div>

---

## Overview

**JeremiOS** is a simulated desktop environment built in Python with Tkinter. It provides a customizable desktop shell with app/file shortcuts, a taskbar, a PIN lock screen, and built-in utilities — packaged with a Windows GUI installer.

> **Roadmap:** This repository currently hosts the **Windows Demo (`v1.x`)**. The upcoming **JeremiOS 2.0** will transition into a real Linux-based desktop environment and custom OS launcher.

## Features

- **Customizable Desktop** — change wallpaper images, solid background colors, screen resolution, fullscreen mode (`F11`), and system fonts.
- **Desktop Shortcuts** — right-click anywhere to add or remove shortcuts for `.exe` apps, `.py` scripts, documents, or URLs.
- **Taskbar & System Tray** — live clock, battery status indicator, and power menu.
- **PIN Lock Screen** — lock screen with an on-screen PIN keypad and an optional bouncing screensaver image.
- **Built-in Utilities** — File Explorer, Terminal launcher, Text Editor, and Settings panel.
- **Windows Installer** — GUI installer (`JeremiOS-installer/installer.py`) with Desktop and Start Menu shortcut creation via `launcher.vbs`.

## Project Structure

```text
JeremiOS/
├── JeremiOS/
│   ├── JeremiOS.py             # Main desktop application
│   ├── launcher.vbs            # Console-free Windows launcher
│   ├── icon.ico                # Application icon
│   └── MyPythonOS/
│       ├── Home/               # Default user workspace
│       └── System/             # Settings, desktop icons, and wallpapers
├── JeremiOS-installer/
│   └── installer.py            # Windows GUI installer
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- **Python 3.10+** (with Tkinter included)
- Windows 10 / 11 (for `launcher.vbs` and the Windows installer)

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

- [x] **v1.x (Windows Demo)** — Clean Python/Tkinter desktop shell and Windows installer.
- [ ] **v2.0 (Linux Edition)** — Real Linux desktop environment / session launcher replacing the simulated Windows shell.
