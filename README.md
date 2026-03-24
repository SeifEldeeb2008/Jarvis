# Jarvis AI Assistant

A Python-based, fully functional AI assistant controlled by voice or text. Jarvis lives on your PC, can analyze your screen, manage applications, take notes, run commands, and type text.

## Features
- **Voice Activation**: Say "Jarvis" followed by your command
- **Text Control**: Press `Alt+J` to instantly toggle the chat interface
- **Computer Vision**: Ask "what's on my screen?" and Jarvis will take a screenshot, read text, and analyze it using GPT-4o
- **PC Control**: Open/close apps, type text, use hotkeys, and click coordinates
- **Smart Notes**: Tell Jarvis to "make a note about..." and it will manage markdown notes
- **Always Available**: Runs quietly in the system tray

## Setup Instructions

1. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your API Key:**
   You must set your OpenAI API key as an environment variable:
   - On Windows (Command Prompt): `set_x OPENAI_API_KEY "your-api-key"`
   - On Windows (PowerShell): `[Environment]::SetEnvironmentVariable("OPENAI_API_KEY", "your-api-key", "User")`
   - Restart your terminal/computer after setting this.

3. **Run Jarvis:**
   ```bash
   python jarvis.py
   ```

## Usage

When Jarvis runs, a small icon appears in your system tray.

1. **Voice Mode**: Just say "Jarvis, open Chrome and search for news." (Requires microphone).
2. **Text Mode**: Press `Alt+J` to open the overlay pane, type your command, and hit Enter. Press `Alt+J` again to hide it.

*Note: Some features like mouse movement have a fail-safe. Move your mouse rapidly to any corner of the screen to abort an automated action.*
