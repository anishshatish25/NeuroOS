import os
import time
from typing import Dict, Any, Optional, Tuple
from pathlib import Path
from backend.config import settings
from backend.security.audit_logger import AuditLogger

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5
    PYAUTOGUI_AVAILABLE = True
except Exception:
    PYAUTOGUI_AVAILABLE = False

class AutomationService:
    @staticmethod
    def is_available() -> bool:
        return PYAUTOGUI_AVAILABLE

    @staticmethod
    def take_screenshot(filename: Optional[str] = None) -> Dict[str, Any]:
        """Captures a desktop screenshot and stores in data directory."""
        if not PYAUTOGUI_AVAILABLE:
            return {"success": False, "message": "PyAutoGUI not available on this platform."}

        try:
            screenshots_dir = Path(settings.DATA_DIR) / "screenshots"
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            
            if not filename:
                filename = f"screenshot_{int(time.time())}.png"
            file_path = screenshots_dir / filename

            screenshot = pyautogui.screenshot()
            screenshot.save(str(file_path))

            AuditLogger.log_action("automation", "take_screenshot", str(file_path))
            return {
                "success": True,
                "message": "Screenshot captured successfully.",
                "path": str(file_path),
                "filename": filename
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to capture screenshot: {str(e)}"}

    @staticmethod
    def type_text(text: str) -> Dict[str, Any]:
        """Controlled text typing into active window."""
        if not PYAUTOGUI_AVAILABLE:
            return {"success": False, "message": "PyAutoGUI not available."}
        try:
            pyautogui.write(text, interval=0.03)
            return {"success": True, "message": f"Typed {len(text)} characters."}
        except Exception as e:
            return {"success": False, "message": f"Failed to type text: {str(e)}"}

    @staticmethod
    def press_hotkey(*keys) -> Dict[str, Any]:
        """Triggers hotkey combination (e.g. ['ctrl', 's'])."""
        if not PYAUTOGUI_AVAILABLE:
            return {"success": False, "message": "PyAutoGUI not available."}
        try:
            pyautogui.hotkey(*keys)
            return {"success": True, "message": f"Pressed hotkey: {'+'.join(keys)}"}
        except Exception as e:
            return {"success": False, "message": f"Failed to press hotkey: {str(e)}"}

