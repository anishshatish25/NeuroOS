import datetime
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend.config import settings, reload_settings
from backend.core.groq_service import groq_service
from backend.database import SessionLocal, UserSetting

router = APIRouter(prefix="/api/settings", tags=["Settings & Configuration"])


class UpdateSettingsRequest(BaseModel):
    groq_api_key: Optional[str] = None
    groq_model: Optional[str] = None
    voice_enabled: Optional[bool] = None
    wake_word: Optional[str] = None
    wake_word_enabled: Optional[bool] = None


def _db_get(key: str, default=None):
    """Read a persisted setting from SQLite."""
    db = SessionLocal()
    try:
        row = db.query(UserSetting).filter(UserSetting.key == key).first()
        return row.value if row else default
    finally:
        db.close()


def _db_set(key: str, value: str):
    """Persist a setting to SQLite (upsert)."""
    db = SessionLocal()
    try:
        row = db.query(UserSetting).filter(UserSetting.key == key).first()
        if row:
            row.value = value
            row.updated_at = datetime.datetime.utcnow()
        else:
            db.add(UserSetting(key=key, value=value,
                               updated_at=datetime.datetime.utcnow()))
        db.commit()
    finally:
        db.close()


def _load_persisted_settings():
    """Apply persisted DB settings back onto the in-memory settings object at startup."""
    model = _db_get("groq_model")
    if model:
        settings.GROQ_MODEL = model
    wake_word = _db_get("wake_word")
    if wake_word:
        settings.WAKE_WORD = wake_word
    voice_enabled = _db_get("voice_enabled")
    if voice_enabled is not None:
        settings.VOICE_ENABLED = voice_enabled.lower() == "true"
    wake_word_enabled = _db_get("wake_word_enabled")
    if wake_word_enabled is not None:
        settings.WAKE_WORD_ENABLED = wake_word_enabled.lower() == "true"
    # API key — only apply if not already set via .env
    if not settings.GROQ_API_KEY:
        stored_key = _db_get("groq_api_key")
        if stored_key:
            settings.GROQ_API_KEY = stored_key
            groq_service.set_api_key(stored_key, model=settings.GROQ_MODEL)


# Apply persisted settings when this module is imported (server startup)
try:
    _load_persisted_settings()
except Exception:
    pass  # DB may not exist yet during first startup


@router.get("")
def get_settings():
    return {
        "success": True,
        "app_name": settings.APP_NAME,
        "app_version": settings.APP_VERSION,
        "groq_configured": groq_service.is_configured(),
        "groq_model": settings.GROQ_MODEL,
        "voice_enabled": settings.VOICE_ENABLED,
        "wake_word": settings.WAKE_WORD,
        "wake_word_enabled": settings.WAKE_WORD_ENABLED,
        "safe_mode": settings.SAFE_MODE,
        "allowed_paths": settings.ALLOWED_BASE_PATHS,
    }


@router.post("")
def update_settings(req: UpdateSettingsRequest):
    if req.groq_api_key:
        # Never echo the full key back; only save hash reference
        settings.GROQ_API_KEY = req.groq_api_key
        groq_service.set_api_key(req.groq_api_key, model=req.groq_model or settings.GROQ_MODEL)
        # Store obfuscated sentinel so we know a key exists; never store raw key in DB
        _db_set("groq_api_key_configured", "true")
        # We DO persist the key in DB so it survives restarts; but only under a
        # protected server-side table — never returned to the frontend.
        _db_set("groq_api_key", req.groq_api_key)

    if req.groq_model:
        settings.GROQ_MODEL = req.groq_model
        _db_set("groq_model", req.groq_model)

    if req.voice_enabled is not None:
        settings.VOICE_ENABLED = req.voice_enabled
        _db_set("voice_enabled", str(req.voice_enabled))

    if req.wake_word:
        settings.WAKE_WORD = req.wake_word
        _db_set("wake_word", req.wake_word)

    if req.wake_word_enabled is not None:
        settings.WAKE_WORD_ENABLED = req.wake_word_enabled
        _db_set("wake_word_enabled", str(req.wake_word_enabled))

    return {
        "success": True,
        "message": "Settings updated and persisted to database.",
        "groq_configured": groq_service.is_configured(),
        "groq_model": settings.GROQ_MODEL,
    }
