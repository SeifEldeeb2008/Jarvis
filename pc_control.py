"""
Jarvis AI Assistant — PC Control Module
Handles launching apps, window management, keyboard/mouse, file ops, and shell commands.
"""
import os
import subprocess
import time
import pyautogui
import pygetwindow as gw
from config import APP_MAP, PYAUTOGUI_PAUSE, PYAUTOGUI_FAILSAFE

# Safety settings
pyautogui.PAUSE = PYAUTOGUI_PAUSE
pyautogui.FAILSAFE = PYAUTOGUI_FAILSAFE


def open_application(name: str) -> str:
    """Open an application by friendly name or direct path."""
    name_lower = name.lower().strip()

    # Check our known app map
    exe = APP_MAP.get(name_lower)
    if exe:
        try:
            subprocess.Popen(exe, shell=True)
            return f"Opened {name}"
        except Exception as e:
            return f"Failed to open {name}: {e}"

    # Try to open directly (in case it's a valid command/path)
    try:
        subprocess.Popen(name_lower, shell=True)
        return f"Opened {name}"
    except Exception:
        pass

    # Try Windows 'start' command
    try:
        os.system(f'start "" "{name}"')
        return f"Opened {name}"
    except Exception as e:
        return f"Could not open '{name}'. Error: {e}"


def close_application(name: str) -> str:
    """Close an application by name."""
    name_lower = name.lower().strip()

    # Try to find and close windows with matching titles
    windows = gw.getWindowsWithTitle(name)
    if windows:
        for w in windows:
            try:
                w.close()
            except Exception:
                pass
        return f"Closed {name}"

    # Try taskkill as fallback
    exe_name = APP_MAP.get(name_lower, name_lower)
    if not exe_name.endswith(".exe"):
        exe_name += ".exe"
    base_exe = os.path.basename(exe_name)

    try:
        result = subprocess.run(
            ["taskkill", "/IM", base_exe, "/F"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return f"Closed {name}"
        return f"Could not close {name}: {result.stderr.strip()}"
    except Exception as e:
        return f"Failed to close {name}: {e}"


def type_text(text: str) -> str:
    """Type text using the keyboard."""
    try:
        pyautogui.typewrite(text, interval=0.02) if text.isascii() else pyautogui.write(text)
        return f"Typed: {text[:50]}{'...' if len(text) > 50 else ''}"
    except Exception as e:
        # Fallback: use pyperclip + paste for non-ASCII
        try:
            import pyperclip
            pyperclip.copy(text)
            pyautogui.hotkey("ctrl", "v")
            return f"Pasted: {text[:50]}{'...' if len(text) > 50 else ''}"
        except Exception as e2:
            return f"Failed to type text: {e2}"


def press_key(key: str) -> str:
    """Press a key or keyboard shortcut (e.g., 'ctrl+c', 'enter', 'alt+tab')."""
    try:
        keys = [k.strip() for k in key.split("+")]
        if len(keys) > 1:
            pyautogui.hotkey(*keys)
        else:
            pyautogui.press(keys[0])
        return f"Pressed: {key}"
    except Exception as e:
        return f"Failed to press {key}: {e}"


def click_at(x: int, y: int, button: str = "left") -> str:
    """Click at screen coordinates."""
    try:
        pyautogui.click(x, y, button=button)
        return f"Clicked at ({x}, {y}) with {button} button"
    except Exception as e:
        return f"Failed to click: {e}"


def move_mouse(x: int, y: int) -> str:
    """Move mouse to coordinates."""
    try:
        pyautogui.moveTo(x, y, duration=0.3)
        return f"Moved mouse to ({x}, {y})"
    except Exception as e:
        return f"Failed to move mouse: {e}"


def scroll(amount: int) -> str:
    """Scroll up (positive) or down (negative)."""
    try:
        pyautogui.scroll(amount)
        direction = "up" if amount > 0 else "down"
        return f"Scrolled {direction} by {abs(amount)}"
    except Exception as e:
        return f"Failed to scroll: {e}"


def get_screen_size() -> str:
    """Get screen resolution."""
    w, h = pyautogui.size()
    return f"Screen size: {w} x {h}"


def list_windows() -> str:
    """List all open windows."""
    windows = gw.getAllWindows()
    visible = [w for w in windows if w.title.strip() and w.visible]
    if not visible:
        return "No visible windows found."
    lines = ["🪟 **Open Windows:**\n"]
    for w in visible:
        lines.append(f"  • {w.title}")
    return "\n".join(lines)


def focus_window(title: str) -> str:
    """Bring a window to the foreground."""
    windows = gw.getWindowsWithTitle(title)
    if not windows:
        # Partial match
        all_win = gw.getAllWindows()
        windows = [w for w in all_win if title.lower() in w.title.lower() and w.visible]
    if windows:
        try:
            win = windows[0]
            if win.isMinimized:
                win.restore()
            win.activate()
            return f"Focused window: {win.title}"
        except Exception as e:
            return f"Failed to focus window: {e}"
    return f"Window '{title}' not found."


def minimize_window(title: str) -> str:
    """Minimize a window by title."""
    windows = gw.getWindowsWithTitle(title)
    if not windows:
        all_win = gw.getAllWindows()
        windows = [w for w in all_win if title.lower() in w.title.lower()]
    if windows:
        try:
            windows[0].minimize()
            return f"Minimized: {windows[0].title}"
        except Exception as e:
            return f"Failed: {e}"
    return f"Window '{title}' not found."


def maximize_window(title: str) -> str:
    """Maximize a window by title."""
    windows = gw.getWindowsWithTitle(title)
    if not windows:
        all_win = gw.getAllWindows()
        windows = [w for w in all_win if title.lower() in w.title.lower()]
    if windows:
        try:
            windows[0].maximize()
            return f"Maximized: {windows[0].title}"
        except Exception as e:
            return f"Failed: {e}"
    return f"Window '{title}' not found."


def open_file(filepath: str) -> str:
    """Open a file with its default application."""
    try:
        os.startfile(filepath)
        return f"Opened file: {filepath}"
    except Exception as e:
        return f"Failed to open file: {e}"


def open_url(url: str) -> str:
    """Open a URL in the default browser."""
    import webbrowser
    try:
        webbrowser.open(url)
        return f"Opened URL: {url}"
    except Exception as e:
        return f"Failed to open URL: {e}"


def search_web(query: str) -> str:
    """Search the web using default browser."""
    import webbrowser
    url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
    webbrowser.open(url)
    return f"Searching Google for: {query}"


def run_shell_command(command: str) -> str:
    """Run a shell command and return its output."""
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=os.path.expanduser("~")
        )
        output = result.stdout.strip()
        error = result.stderr.strip()
        if result.returncode == 0:
            return f"Command succeeded:\n{output}" if output else "Command executed successfully (no output)."
        else:
            return f"Command failed (code {result.returncode}):\n{error}\n{output}"
    except subprocess.TimeoutExpired:
        return "Command timed out after 30 seconds."
    except Exception as e:
        return f"Failed to run command: {e}"


def get_clipboard() -> str:
    """Get current clipboard content."""
    try:
        import pyperclip
        content = pyperclip.paste()
        return f"Clipboard content:\n{content}" if content else "Clipboard is empty."
    except Exception as e:
        return f"Failed to read clipboard: {e}"


def set_clipboard(text: str) -> str:
    """Set clipboard content."""
    try:
        import pyperclip
        pyperclip.copy(text)
        return "Text copied to clipboard."
    except Exception as e:
        return f"Failed to set clipboard: {e}"
