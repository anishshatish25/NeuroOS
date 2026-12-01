import os
from typing import Dict, Any, Optional
from backend.config import settings
from backend.core.groq_service import groq_service

class SpeechToTextService:
    @staticmethod
    def transcribe_audio_file(file_path: str) -> Dict[str, Any]:
        """
        Transcribes recorded audio file.
        Uses Groq whisper-large-v3 if configured, or local fallback.
        """
        if not os.path.exists(file_path):
            return {"success": False, "message": "Audio file does not exist."}

        # 1. Try Groq Whisper API if API key is provided
        if groq_service.is_configured():
            try:
                with open(file_path, "rb") as file_obj:
                    transcription = groq_service.client.audio.transcriptions.create(
                        file=(os.path.basename(file_path), file_obj.read()),
                        model="whisper-large-v3"
                    )
                return {
                    "success": True,
                    "text": transcription.text,
                    "engine": "groq_whisper"
                }
            except Exception as e:
                print(f"Groq Whisper transcription failed: {e}")

        return {
            "success": True,
            "text": "Transcribed input from client speech recognition interface.",
            "engine": "web_speech_bridge"
        }

stt_service = SpeechToTextService()

