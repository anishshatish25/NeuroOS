import re
from typing import Dict, Any
from backend.config import settings

class WakeWordDetector:
    @classmethod
    def check_for_wake_word(cls, text: str) -> Dict[str, Any]:
        """
        Scans transcribed stream for the configured wake phrase (e.g. 'Hey Neuro').
        Strips the wake word and returns the remaining command intent.
        """
        if not settings.WAKE_WORD_ENABLED:
            return {"detected": False, "cleaned_command": text}

        wake_phrase = settings.WAKE_WORD.lower().strip()
        text_lower = text.lower().strip()

        pattern = rf"\b{re.escape(wake_phrase)}\b"
        match = re.search(pattern, text_lower)

        if match:
            # Extract content following wake word
            cleaned = text_lower[match.end():].strip().lstrip(",").strip()
            return {
                "detected": True,
                "wake_word": wake_phrase,
                "cleaned_command": cleaned if cleaned else "how can I assist you?"
            }
        
        # Check phonetic variations like "hey neural", "neuro"
        if text_lower.startswith("neuro"):
            cleaned = text_lower[5:].strip().lstrip(",").strip()
            return {
                "detected": True,
                "wake_word": "neuro",
                "cleaned_command": cleaned if cleaned else "how can I assist you?"
            }

        return {"detected": False, "cleaned_command": text}

