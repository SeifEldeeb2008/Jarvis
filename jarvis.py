"""
Jarvis AI Assistant — Main Application Entry Point
PyQt6 overlay GUI, hotkey listener, and system tray integration.
"""
import sys
import threading
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QWidget, QTextEdit, QLineEdit, QPushButton, QLabel,
    QSystemTrayIcon, QMenu, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QPoint, QRect, QEvent
from PyQt6.QtGui import QIcon, QFont, QColor, QCursor, QPainter
import keyboard
import ctypes

# Import internal modules
from config import TOGGLE_HOTKEY
from ai_engine import JarvisAI
from voice import VoiceListener
from speaker import Speaker


class JarvisUI(QMainWindow):
    # Signals for thread-safe UI updates
    update_chat_signal = pyqtSignal(str, str)  # (role, text)
    update_status_signal = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        
        # Initialize modules
        self.ai = JarvisAI()
        self.speaker = Speaker()
        self.voice = VoiceListener(
            on_command_callback=self.on_voice_command,
            on_status_callback=lambda s: self.update_status_signal.emit(s)
        )
        
        self.init_ui()
        self.init_tray()
        
        # Connect signals
        self.update_chat_signal.connect(self.append_chat)
        self.update_status_signal.connect(self.set_status)
        
        # Register global hotkeys
        keyboard.add_hotkey(TOGGLE_HOTKEY, self.toggle_visibility)
        keyboard.add_hotkey("shift+esc", self.quit_app)
        
        # Hide the console window that launched the script
        try:
            hwnd_console = ctypes.windll.kernel32.GetConsoleWindow()
            if hwnd_console:
                ctypes.windll.user32.ShowWindow(hwnd_console, 0)  # 0 = SW_HIDE
        except Exception as e:
            print(f"Could not hide console window: {e}")
        
        # Start voice listener
        self.voice.start()
        
        # Welcome message
        self.append_chat("system", "Jarvis initialized. Press Alt+J or say 'Jarvis' to activate.")
        if self.voice.mic_available:
            self.speaker.speak("Jarvis is online and ready.")

    def init_ui(self):
        """Setup the PyQt6 frameless transparent overlay interface."""
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool  # Hides from taskbar
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Hide from screen capture software (Snipping Tool, Discord, OBS, etc.)
        try:
            hwnd = int(self.winId())
            WDA_EXCLUDEFROMCAPTURE = 0x00000011
            ctypes.windll.user32.SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)
        except Exception as e:
            print(f"Could not set window display affinity: {e}")
        
        # Main widget and layout
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.central_widget.setObjectName("centralWidget")
        
        # Styling
        self.setStyleSheet("""
            #centralWidget {
                background-color: rgba(20, 20, 25, 230);
                border-radius: 15px;
                border: 1px solid rgba(100, 100, 255, 100);
            }
            QTextEdit {
                background-color: transparent;
                color: #E0E0E0;
                border: none;
                font-family: 'Segoe UI', Arial;
                font-size: 14px;
            }
            QLineEdit {
                background-color: rgba(40, 40, 50, 200);
                color: white;
                border: 1px solid rgba(100, 100, 255, 100);
                border-radius: 8px;
                padding: 8px;
                font-family: 'Segoe UI', Arial;
                font-size: 14px;
            }
            QLabel {
                color: #8888AA;
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
            }
            QPushButton {
                background-color: rgba(60, 60, 200, 200);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 8px 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(80, 80, 255, 230);
            }
        """)

        layout = QVBoxLayout(self.central_widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Header
        header = QLabel("JARVIS")
        header.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header.setStyleSheet("color: #4A90E2; letter-spacing: 2px;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)

        # Chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        # Add drop shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 150))
        shadow.setOffset(0, 0)
        self.central_widget.setGraphicsEffect(shadow)
        layout.addWidget(self.chat_display)

        # Status indicator
        self.status_label = QLabel("Ready")
        layout.addWidget(self.status_label)

        # Input area
        input_layout = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask Jarvis...")
        self.input_field.returnPressed.connect(self.on_text_submit)
        
        self.submit_btn = QPushButton("Send")
        self.submit_btn.clicked.connect(self.on_text_submit)
        
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.submit_btn)
        layout.addLayout(input_layout)

        # Size and position
        self.resize(450, 600)
        self.position_bottom_right()
        
        # Make draggable
        self.oldPos = self.pos()

    def position_bottom_right(self):
        """Position window at bottom right of screen, above taskbar."""
        screen = QApplication.primaryScreen().availableGeometry()
        x = screen.width() - self.width() - 20
        y = screen.height() - self.height() - 20
        self.move(x, y)

    def init_tray(self):
        """Setup system tray icon to keep app alive in background."""
        self.tray_icon = QSystemTrayIcon(self)
        
        # Create a simple icon programmatically if none exists
        pixmap = QIcon.fromTheme("computer").pixmap(64, 64)
        if pixmap.isNull():
            # Create a fallback colored square 
            from PyQt6.QtGui import QPixmap
            pixmap = QPixmap(64, 64)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            painter.setBrush(QColor(74, 144, 226))
            painter.drawEllipse(4, 4, 56, 56)
            painter.end()
            
        self.tray_icon.setIcon(QIcon(pixmap))
        
        # Tray menu
        tray_menu = QMenu()
        show_action = tray_menu.addAction("Show Jarvis (Alt+J)")
        show_action.triggered.connect(self.show_jarvis)
        
        quit_action = tray_menu.addAction("Quit")
        quit_action.triggered.connect(self.quit_app)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def show_jarvis(self):
        self.show()
        self.activateWindow()
        self.input_field.setFocus()

    def toggle_visibility(self):
        """Toggle GUI visibility when Alt+J is pressed."""
        if self.isVisible():
            # Use QTimer to safely hide from non-GUI thread
            QTimer.singleShot(0, self.hide)
        else:
            QTimer.singleShot(0, self.show_jarvis)

    def append_chat(self, role: str, text: str):
        """Add a message to the chat display."""
        color = "#FFFFFF"
        prefix = ""
        
        if role == "user":
            color = "#A0C0FF"
            prefix = "<b>You:</b> "
        elif role == "jarvis":
            color = "#4A90E2"
            prefix = "<b>Jarvis:</b> "
        elif role == "system":
            color = "#AAAAAA"
            prefix = "<i>"
            text = text + "</i>"
        elif role == "tool":
            color = "#88EE88"
            prefix = "<i>[System]</i> "
            
        html = f"<div style='color: {color}; margin-bottom: 5px;'>{prefix}{text}</div>"
        self.chat_display.append(html)
        
        # Scroll to bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def set_status(self, text: str):
        """Update the status label."""
        self.status_label.setText(text)

    def on_text_submit(self):
        """Handle text input from the user."""
        text = self.input_field.text().strip()
        if not text:
            return
            
        self.input_field.clear()
        self.append_chat("user", text)
        self.process_command(text)

    def on_voice_command(self, text: str):
        """Handle voice commands from the listener thread."""
        self.update_chat_signal.emit("user", f"🎤 {text}")
        
        # Auto-show GUI if voice is detected
        if not self.isVisible():
            QTimer.singleShot(0, self.show_jarvis)
            
        self.process_command(text)

    def process_command(self, text: str):
        """Send command to AI in a background thread to keep UI responsive."""
        if self.speaker.is_speaking:
            self.speaker.stop()
            
        self.set_status("🧠 Thinking...")
        
        def run_ai():
            try:
                # Custom callback for tool execution updates
                def on_tool(name, msg):
                    self.update_chat_signal.emit("tool", f"🔧 {msg}")
                    
                response = self.ai.process(text, on_tool_call=on_tool)
                
                self.update_chat_signal.emit("jarvis", response)
                self.update_status_signal.emit("Ready")
                
                # Speak the response
                self.speaker.speak(response)
                
            except Exception as e:
                self.update_chat_signal.emit("system", f"Error: {e}")
                self.update_status_signal.emit("Error")

        threading.Thread(target=run_ai, daemon=True).start()

    def mousePressEvent(self, event):
        """Enable dragging the frameless window."""
        if event.button() == Qt.MouseButton.LeftButton:
            self.oldPos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        """Enable dragging the frameless window."""
        if not self.oldPos:
            return
        delta = QPoint(event.globalPosition().toPoint() - self.oldPos)
        self.move(self.x() + delta.x(), self.y() + delta.y())
        self.oldPos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.oldPos = None

    def quit_app(self):
        """Cleanly shutdown."""
        self.speaker.stop()
        self.voice.stop()
        QApplication.quit()

    def closeEvent(self, event):
        """Override close button to just hide to tray."""
        event.ignore()
        self.hide()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Don't quit when the window is closed (hidden)
    app.setQuitOnLastWindowClosed(False)
    
    window = JarvisUI()
    window.show()
    
    sys.exit(app.exec())
