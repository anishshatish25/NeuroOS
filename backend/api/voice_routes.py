from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
import os
import shutil
from backend.voice.text_to_speech import tts_service
from backend.voice.speech_to_text import stt_service
from backend.voice.wake_word import WakeWordDetector
from backend.config import settings

router = APIRouter(prefix="/api/voice", tags=["Voice Engine"])

class SpeakRequest(BaseModel):
    text: str

class WakeCheckRequest(BaseModel):
    text: str

@router.post("/speak")
def speak(req: SpeakRequest):
    return tts_service.speak(req.text)

@router.post("/wake-check")
def check_wake_word(req: WakeCheckRequest):
    return WakeWordDetector.check_for_wake_word(req.text)

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    temp_dir = os.path.join(settings.DATA_DIR, "temp_audio")
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)
    
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    res = stt_service.transcribe_audio_file(temp_path)
    try:
        os.remove(temp_path)
    except Exception:
        pass

    return res

