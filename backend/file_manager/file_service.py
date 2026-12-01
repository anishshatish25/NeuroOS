import os
import shutil
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from backend.config import settings
from backend.security.audit_logger import AuditLogger

CRITICAL_PATHS = ["C:\\Windows", "C:\\Program Files", "C:\\Program Files (x86)", "/etc", "/bin", "/usr"]

class FileService:
    @staticmethod
    def is_path_safe(target_path: str) -> bool:
        """
        Validates that path does not attempt path traversal into restricted system directories.
        """
        try:
            resolved = Path(target_path).resolve()
            resolved_str = str(resolved).lower()
            
            for crit in CRITICAL_PATHS:
                if resolved_str.startswith(crit.lower()):
                    return False
            return True
        except Exception:
            return False

    @classmethod
    def list_directory(cls, dir_path: Optional[str] = None) -> Dict[str, Any]:
        """Lists directory entries with detailed file metadata."""
        if not dir_path:
            dir_path = settings.DATA_DIR

        path = Path(dir_path).resolve()
        if not cls.is_path_safe(str(path)):
            return {"success": False, "message": "Access denied: Path violates security boundary."}

        if not path.exists() or not path.is_dir():
            return {"success": False, "message": f"Directory '{dir_path}' does not exist."}

        entries = []
        try:
            for item in path.iterdir():
                try:
                    stat = item.stat()
                    entries.append({
                        "name": item.name,
                        "path": str(item),
                        "is_dir": item.is_dir(),
                        "size_bytes": stat.st_size if not item.is_dir() else 0,
                        "size_formatted": cls.format_bytes(stat.st_size) if not item.is_dir() else "--",
                        "modified_time": datetime.datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        "extension": item.suffix.lower() if not item.is_dir() else ""
                    })
                except (PermissionError, FileNotFoundError):
                    continue
                    
            entries.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))
            return {
                "success": True,
                "current_path": str(path),
                "parent_path": str(path.parent) if path != path.parent else None,
                "total_items": len(entries),
                "items": entries
            }
        except Exception as e:
            return {"success": False, "message": f"Error reading directory: {str(e)}"}

    @classmethod
    def create_folder(cls, target_dir: str, folder_name: str) -> Dict[str, Any]:
        """Creates a new folder safely within approved boundaries."""
        new_path = Path(target_dir) / folder_name
        if not cls.is_path_safe(str(new_path)):
            AuditLogger.log_file_action("create_folder", str(new_path), status="denied", details="Security boundary violation")
            return {"success": False, "message": "Security policy prohibits folder creation in this location."}

        try:
            new_path.mkdir(parents=True, exist_ok=True)
            AuditLogger.log_file_action("create_folder", str(new_path), status="success")
            return {
                "success": True,
                "message": f"Folder '{folder_name}' created successfully.",
                "path": str(new_path)
            }
        except Exception as e:
            AuditLogger.log_file_action("create_folder", str(new_path), status="failed", details=str(e))
            return {"success": False, "message": f"Failed to create folder: {str(e)}"}

    @classmethod
    def read_text_file(cls, file_path: str, max_chars: int = 50000) -> Dict[str, Any]:
        """Reads textual content from a file up to max_chars."""
        path = Path(file_path).resolve()
        if not cls.is_path_safe(str(path)):
            return {"success": False, "message": "Access to this path is restricted."}

        if not path.exists() or path.is_dir():
            return {"success": False, "message": f"File '{file_path}' does not exist or is a directory."}

        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read(max_chars)
            return {
                "success": True,
                "path": str(path),
                "content": content,
                "length": len(content)
            }
        except Exception as e:
            return {"success": False, "message": f"Could not read file: {str(e)}"}

    @classmethod
    def move_file(cls, source_path: str, destination_dir: str) -> Dict[str, Any]:
        """Moves a file safely to another directory."""
        src = Path(source_path).resolve()
        dest = Path(destination_dir).resolve() / src.name

        if not cls.is_path_safe(str(src)) or not cls.is_path_safe(str(dest)):
            AuditLogger.log_file_action("move", str(src), str(dest), status="denied")
            return {"success": False, "message": "Security policy denies moving to/from this path."}

        try:
            shutil.move(str(src), str(dest))
            AuditLogger.log_file_action("move", str(src), str(dest), status="success")
            return {
                "success": True,
                "message": f"Moved '{src.name}' to '{dest.parent}'.",
                "new_path": str(dest)
            }
        except Exception as e:
            AuditLogger.log_file_action("move", str(src), str(dest), status="failed", details=str(e))
            return {"success": False, "message": f"Move failed: {str(e)}"}

    @classmethod
    def copy_file(cls, source_path: str, destination_dir: str) -> Dict[str, Any]:
        """Copies a file safely."""
        src = Path(source_path).resolve()
        dest = Path(destination_dir).resolve() / src.name

        if not cls.is_path_safe(str(src)) or not cls.is_path_safe(str(dest)):
            AuditLogger.log_file_action("copy", str(src), str(dest), status="denied")
            return {"success": False, "message": "Security policy denies copy to/from this path."}

        try:
            if src.is_dir():
                shutil.copytree(str(src), str(dest), dirs_exist_ok=True)
            else:
                shutil.copy2(str(src), str(dest))
            AuditLogger.log_file_action("copy", str(src), str(dest), status="success")
            return {
                "success": True,
                "message": f"Copied '{src.name}' to '{dest.parent}'.",
                "target_path": str(dest)
            }
        except Exception as e:
            AuditLogger.log_file_action("copy", str(src), str(dest), status="failed", details=str(e))
            return {"success": False, "message": f"Copy failed: {str(e)}"}

    @classmethod
    def delete_item(cls, target_path: str, confirmed: bool = False) -> Dict[str, Any]:
        """Deletes a file or directory with mandatory confirmation requirement."""
        target = Path(target_path).resolve()
        if not cls.is_path_safe(str(target)):
            AuditLogger.log_file_action("delete", str(target), status="denied")
            return {"success": False, "message": "Security policy denies deletion of system paths."}

        if not confirmed:
            return {
                "success": False,
                "requires_confirmation": True,
                "message": f"Destructive operation: Are you sure you want to permanently delete '{target.name}'?",
                "target": str(target)
            }

        try:
            if target.is_dir():
                shutil.rmtree(str(target))
            else:
                target.unlink()
            AuditLogger.log_file_action("delete", str(target), status="success")
            return {
                "success": True,
                "message": f"Successfully deleted '{target.name}'."
            }
        except Exception as e:
            AuditLogger.log_file_action("delete", str(target), status="failed", details=str(e))
            return {"success": False, "message": f"Deletion failed: {str(e)}"}

    @staticmethod
    def format_bytes(size: int) -> str:
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:3.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

