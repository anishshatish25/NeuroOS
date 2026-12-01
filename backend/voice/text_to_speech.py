import threading
from typing import Optional, Dict, Any
from backend.config import settings

class TextToSpeechService:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self.engine = None
        self._init_engine()

    def _init_engine(self):
        try:
            import pyttsx3
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', settings.TTS_VOICE_RATE)
            self.engine.setProperty('volume', settings.TTS_VOLUME)
        except Exception as e:
            print(f"Warning: pyttsx3 initialization failed: {e}")
            self.engine = None

    def speak(self, text: str, block: bool = False) -> Dict[str, Any]:
        """Synthesizes speech using local TTS engine."""
        if not settings.VOICE_ENABLED:
            return {"success": False, "message": "Voice output is currently disabled in settings."}

        clean_text = text.replace("*", "").replace("#", "").replace("`", "")

        def _run_tts():
            with self._lock:
                try:
                    import pyttsx3
                    local_engine = pyttsx3.init()
                    local_engine.setProperty('rate', settings.TTS_VOICE_RATE)
                    local_engine.setProperty('volume', settings.TTS_VOLUME)
                    local_engine.say(clean_text)
                    local_engine.runAndWait()
                    local_engine.stop()
                except Exception as e:
                    print(f"TTS runtime error: {e}")

        if block:
            _run_tts()
        else:
            t = threading.Thread(target=_run_tts, daemon=True)
            t.start()

        return {
            "success": True,
            "message": "Speech synthesis dispatched.",
            "text": clean_text
        }

tts_service = TextToSpeechService()

