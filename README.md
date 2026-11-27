# JeremiOS (Windows Demo)

A Python/Tkinter simulated desktop environment for Windows, featuring a customizable desktop, taskbar, lock screen, built-in utilities, and mini-apps.

> **Note:** This repository currently serves as the **Windows Demo** (`v1.x`). A full **JeremiOS 2.0** edition built as a real Linux desktop environment / launcher is planned next.

## Features

- **Desktop Environment** (`JeremiOS/W10JeremiOS.py`)
  - Customizable wallpaper, background color, and system font
  - Desktop icons for launching apps, files, and Python scripts
  - Taskbar with live clock, battery indicator, and power menu
  - PIN lock screen with optional bouncing screensaver image
  - Built-in File Explorer, Terminal, Text Editor, and Settings
- **Included Demo Apps** (`JeremiOS/MyPythonOS/Home/apps/`)
  - `2048.py` — 2048 puzzle game
  - `Calculator.py` — GUI calculator
  - `Clock.py` — desktop clock
  - `Browser.py` — PyQt6 WebEngine browser
  - `AIassistant.py` — OpenAI chat assistant (uses your own `OPENAI_API_KEY` via `.env`)
  - `bluezip.py` — `.bluezip` / `.redzip` archive utility
  - `Killexplorer.py` — Windows `explorer.exe` control utility
- **Windows Installer** (`JeremiOS-installer/installer.py`)
  - Installs JeremiOS to a chosen folder and creates Desktop / Start Menu shortcuts using `launcher.vbs`

## Project Structure

```text
JeremiOS/
├── JeremiOS/
│   ├── W10JeremiOS.py          # Main desktop application
│   ├── launcher.vbs            # Console-free Windows launcher
│   ├── icon.ico
│   └── MyPythonOS/
│       ├── Home/apps/          # Demo apps
│       └── System/             # Default settings, icons, and wallpapers
├── JeremiOS-installer/
│   └── installer.py            # Windows GUI installer
├── requirements.txt
└── README.md
```

## Quick Start

1. **Install Python 3.10+** and clone this repository:
   ```bash
   git clone https://github.com/jeremibartkowiak/JeremiOS.git
   cd JeremiOS
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run directly:**
   ```bash
   cd JeremiOS
   python W10JeremiOS.py
   ```
   Or double-click `JeremiOS/launcher.vbs` on Windows.

4. **Optional — Run the Windows Installer:**
   ```bash
   python JeremiOS-installer/installer.py
   ```
