import os
import shutil
import subprocess
import psutil
from pathlib import Path
from typing import List, Dict, Any, Optional

COMMON_APPS_WINDOWS = {
    "notepad": {"cmd": "notepad.exe", "aliases": ["notepad", "text editor", "notes"]},
    "calculator": {"cmd": "calc.exe", "aliases": ["calc", "calculator"]},
    "explorer": {"cmd": "explorer.exe", "aliases": ["explorer", "file explorer", "files"]},
    "cmd": {"cmd": "cmd.exe", "aliases": ["command prompt", "terminal", "cmd"]},
    "powershell": {"cmd": "powershell.exe", "aliases": ["powershell", "ps"]},
    "chrome": {
        "cmd": "chrome.exe",
        "fallback_paths": [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        ],
        "aliases": ["chrome", "google chrome", "browser"],
    },
    "edge": {
        "cmd": "msedge.exe",
        "fallback_paths": [
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ],
        "aliases": ["edge", "microsoft edge"],
    },
    "code": {
        "cmd": "code.cmd",
        "fallback_paths": [
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"),
            r"C:\Program Files\Microsoft VS Code\Code.exe",
        ],
        "aliases": ["vscode", "vs code", "code", "visual studio code"],
    },
    "spotify": {
        "cmd": "spotify.exe",
        "fallback_paths": [os.path.expandvars(r"%APPDATA%\Spotify\Spotify.exe")],
        "aliases": ["spotify", "music"],
    },
    "taskmgr": {"cmd": "taskmgr.exe", "aliases": ["task manager", "taskmgr"]},
}

# System32 and common Windows commands are always "installed"
_ALWAYS_INSTALLED = {"notepad", "calculator", "explorer", "cmd", "powershell", "taskmgr"}


class ApplicationManager:
    @classmethod
    def find_executable(cls, app_key: str) -> Optional[str]:
        info = COMMON_APPS_WINDOWS.get(app_key.lower())
        if not info:
            return shutil.which(app_key)
        # Check fallback paths first (faster than shutil.which on Windows)
        for path in info.get("fallback_paths", []):
            if os.path.exists(path):
                return path
        # Fallback to PATH
        which_path = shutil.which(info["cmd"])
        if which_path:
            return which_path
        return info["cmd"]

    @classmethod
    def list_known_applications(cls) -> List[Dict[str, Any]]:
        """Lists known apps. For system builtins, marks is_installed=True without disk scan."""
        apps = []
        for key, info in COMMON_APPS_WINDOWS.items():
            if key in _ALWAYS_INSTALLED:
                is_installed = True
                exe_path = info["cmd"]
            else:
                # Check fallback paths without calling shutil.which (too slow on Windows)
                is_installed = False
                exe_path = info["cmd"]
                for path in info.get("fallback_paths", []):
                    if os.path.exists(path):
                        is_installed = True
                        exe_path = path
                        break

            apps.append({
                "id": key,
                "name": key.replace("_", " ").title(),
                "command": info["cmd"],
                "aliases": info.get("aliases", []),
                "is_installed": is_installed,
                "resolved_path": exe_path,
            })
        return apps

    @classmethod
    def list_running_applications(cls) -> List[Dict[str, Any]]:
        """Lists known app processes currently running. No cpu_percent to avoid blocking."""
        known_exes = {v["cmd"].lower() for v in COMMON_APPS_WINDOWS.values()}
        running = []
        for p in psutil.process_iter(['pid', 'name', 'memory_percent']):
            try:
                name = p.info['name'] or ""
                if name.lower() in known_exes:
                    running.append({
                        "pid": p.info['pid'],
                        "name": name,
                        "cpu_percent": 0.0,
                        "memory_percent": round(p.info.get('memory_percent') or 0.0, 1),
                    })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return running

    @classmethod
    def launch(cls, app_name_or_query: str, args: Optional[List[str]] = None) -> Dict[str, Any]:
        target_key = None
        q = app_name_or_query.lower().strip()
        for key, info in COMMON_APPS_WINDOWS.items():
            if q == key or q in info.get("aliases", []):
                target_key = key
                break

        exe = None
        if target_key:
            exe = cls.find_executable(target_key)
        else:
            exe = shutil.which(q) or shutil.which(f"{q}.exe")

        if not exe:
            return {
                "success": False,
                "message": f"Could not locate application '{app_name_or_query}' on this computer.",
            }

        try:
            cmd = [exe] + (args or [])
            subprocess.Popen(cmd, shell=False)
            return {
                "success": True,
                "message": f"Application '{app_name_or_query}' launched successfully.",
                "executable": exe,
            }
        except Exception as e:
            return {"success": False, "message": f"Failed to launch '{app_name_or_query}': {str(e)}"}

    @classmethod
    def close_app(cls, app_name: str, require_confirmation: bool = False, confirmed: bool = False) -> Dict[str, Any]:
        q = app_name.lower().strip().replace(".exe", "")
        if require_confirmation and not confirmed:
            return {
                "success": False,
                "requires_confirmation": True,
                "message": f"Closing '{app_name}' may discard unsaved progress. Confirm to proceed.",
            }
        terminated_count = 0
        for p in psutil.process_iter(['pid', 'name']):
            try:
                pname = (p.info['name'] or "").lower().replace(".exe", "")
                if pname == q:
                    p.terminate()
                    terminated_count += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        if terminated_count > 0:
            return {"success": True, "message": f"Closed {terminated_count} instance(s) of '{app_name}'."}
        return {"success": False, "message": f"No running processes matching '{app_name}' were found."}
