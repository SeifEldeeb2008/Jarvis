"""
Jarvis AI Assistant — Voice Recognition Module
Handles wake word detection and voice command capture.
"""
import threading
import speech_recognition as sr
from config import WAKE_WORD


class VoiceListener:
    """Continuous voice listener with wake word detection."""

    def __init__(self, on_command_callback, on_status_callback=None):
        """
        Args:
            on_command_callback: Called with the transcribed command text
            on_status_callback: Called with status updates (listening, processing, etc.)
        """
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.0

        self.on_command = on_command_callback
        self.on_status = on_status_callback or (lambda s: None)

        self._running = False
        self._thread = None
        self._mic_available = False

        # Check for microphone
        try:
            with sr.Microphone() as _:
                self._mic_available = True
        except (OSError, AttributeError):
            self._mic_available = False
            self.on_status("⚠️ No microphone detected — voice mode disabled")

    @property
    def mic_available(self) -> bool:
        return self._mic_available

    def start(self):
        """Start listening in background thread."""
        if not self._mic_available:
            return
        if self._running:
            return

        self._running = True
        self._thread = threading.Thread(target=self._listen_loop, daemon=True)
        self._thread.start()
        self.on_status("🎤 Voice listener started — say 'Jarvis' to activate")

    def stop(self):
        """Stop listening."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        self.on_status("🔇 Voice listener stopped")

    def _listen_loop(self):
        """Main listening loop — runs in background thread."""
        while self._running:
            try:
                with sr.Microphone() as source:
                    self.on_status("🎤 Listening for wake word...")
                    # Listen for ambient audio
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)

                try:
                    text = self.recognizer.recognize_google(audio).lower()

                    if WAKE_WORD in text:
                        # Extract command after wake word
                        parts = text.split(WAKE_WORD, 1)
                        command = parts[1].strip() if len(parts) > 1 and parts[1].strip() else None

                        if command:
                            # Wake word + command in one phrase
                            self.on_status(f"🗣️ Heard: {command}")
                            self.on_command(command)
                        else:
                            # Just the wake word — listen for follow-up command
                            self.on_status("👂 Jarvis activated — listening for command...")
                            command = self._listen_for_command()
                            if command:
                                self.on_status(f"🗣️ Heard: {command}")
                                self.on_command(command)
                            else:
                                self.on_status("🎤 No command detected, going back to listening...")

                except sr.UnknownValueError:
                    pass  # Couldn't understand — keep listening
                except sr.RequestError as e:
                    self.on_status(f"⚠️ Speech recognition error: {e}")

            except sr.WaitTimeoutError:
                pass  # Timeout — keep listening
            except Exception as e:
                if self._running:
                    self.on_status(f"⚠️ Listener error: {e}")
                    import time
                    time.sleep(1)

    def _listen_for_command(self) -> str | None:
        """Listen for a follow-up command after wake word detection."""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=15)

            text = self.recognizer.recognize_google(audio)
            return text.strip()
        except (sr.UnknownValueError, sr.WaitTimeoutError, sr.RequestError):
            return None
        except Exception:
            return None

    def listen_once(self) -> str | None:
        """Listen for a single phrase and return it (blocking)."""
        if not self._mic_available:
            return None
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=8, phrase_time_limit=20)
            text = self.recognizer.recognize_google(audio)
            return text.strip()
        except Exception:
            return None
