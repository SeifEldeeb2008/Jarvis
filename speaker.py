"""
Jarvis AI Assistant — Text-to-Speech Engine
Uses pyttsx3 for offline speech synthesis.
"""
import threading
import pyttsx3
from config import VOICE_RATE, VOICE_VOLUME, VOICE_ID


class Speaker:
    """Threaded text-to-speech engine."""

    def __init__(self):
        self._engine = pyttsx3.init()
        self._engine.setProperty("rate", VOICE_RATE)
        self._engine.setProperty("volume", VOICE_VOLUME)

        # Set voice if specified
        if VOICE_ID is not None:
            voices = self._engine.getProperty("voices")
            if 0 <= VOICE_ID < len(voices):
                self._engine.setProperty("voice", voices[VOICE_ID].id)
        else:
            # Try to pick a male English voice for the Jarvis feel
            voices = self._engine.getProperty("voices")
            for v in voices:
                if "male" in v.name.lower() or "david" in v.name.lower() or "mark" in v.name.lower():
                    self._engine.setProperty("voice", v.id)
                    break

        self._lock = threading.Lock()
        self._speaking = False

    @property
    def is_speaking(self) -> bool:
        return self._speaking

    def speak(self, text: str):
        """Speak text in a separate thread so it doesn't block."""
        thread = threading.Thread(target=self._speak_sync, args=(text,), daemon=True)
        thread.start()

    def _speak_sync(self, text: str):
        """Internal synchronous speak."""
        with self._lock:
            self._speaking = True
            try:
                # Create a fresh engine each time to avoid COM threading issues on Windows
                engine = pyttsx3.init()
                engine.setProperty("rate", VOICE_RATE)
                engine.setProperty("volume", VOICE_VOLUME)
                if VOICE_ID is not None:
                    voices = engine.getProperty("voices")
                    if 0 <= VOICE_ID < len(voices):
                        engine.setProperty("voice", voices[VOICE_ID].id)
                else:
                    voices = engine.getProperty("voices")
                    for v in voices:
                        if "male" in v.name.lower() or "david" in v.name.lower():
                            engine.setProperty("voice", v.id)
                            break
                engine.say(text)
                engine.runAndWait()
                engine.stop()
            except Exception as e:
                print(f"[Speaker] Error: {e}")
            finally:
                self._speaking = False

    def speak_sync(self, text: str):
        """Speak text synchronously (blocks until done)."""
        self._speak_sync(text)

    def stop(self):
        """Stop speaking."""
        try:
            self._engine.stop()
        except Exception:
            pass
        self._speaking = False
