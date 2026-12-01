import ctypes
import platform
from typing import List, Dict, Any, Optional

class WindowManager:
    @staticmethod
    def get_open_windows() -> List[Dict[str, Any]]:
        """Enumerates visible active top-level GUI windows on the desktop."""
        windows = []
        if platform.system().lower() != "windows":
            return windows

        user32 = ctypes.windll.user32

        def enum_windows_callback(hwnd, extra):
            if user32.IsWindowVisible(hwnd):
                length = user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    user32.GetWindowTextW(hwnd, buffer, length + 1)
                    title = buffer.value
                    if title and title != "Program Manager":
                        windows.append({
                            "hwnd": hwnd,
                            "title": title
                        })
            return True

        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
        user32.EnumWindows(WNDENUMPROC(enum_windows_callback), 0)
        return windows

    @staticmethod
    def activate_window(title_keyword: str) -> Dict[str, Any]:
        """Brings a window matching title_keyword to the foreground."""
        if platform.system().lower() != "windows":
            return {"success": False, "message": "Window activation only supported on Windows"}

        user32 = ctypes.windll.user32
        windows = WindowManager.get_open_windows()
        q = title_keyword.lower()

        for win in windows:
            if q in win["title"].lower():
                hwnd = win["hwnd"]
                user32.ShowWindow(hwnd, 9) # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
                return {
                    "success": True,
                    "message": f"Activated window: {win['title']}",
                    "title": win["title"]
                }

        return {"success": False, "message": f"No open window matching '{title_keyword}' found."}

    @staticmethod
    def minimize_window(title_keyword: str) -> Dict[str, Any]:
        """Minimizes a window matching title_keyword."""
        if platform.system().lower() != "windows":
            return {"success": False, "message": "Window minimization only supported on Windows"}

        user32 = ctypes.windll.user32
        windows = WindowManager.get_open_windows()
        q = title_keyword.lower()

        for win in windows:
            if q in win["title"].lower():
                user32.ShowWindow(win["hwnd"], 6) # SW_MINIMIZE
                return {"success": True, "message": f"Minimized window: {win['title']}"}

        return {"success": False, "message": f"No open window matching '{title_keyword}' found."}

