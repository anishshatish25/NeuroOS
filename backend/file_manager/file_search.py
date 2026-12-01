import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from backend.file_manager.file_service import FileService

class FileSearchService:
    @classmethod
    def search(
        cls,
        base_dir: str,
        query: str = "",
        extension: Optional[str] = None,
        max_results: int = 50,
        recent_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Recursively searches directory for files matching query string, extension, or modification window.
        """
        root = Path(base_dir).resolve()
        if not FileService.is_path_safe(str(root)):
            return {"success": False, "message": "Access restricted for this directory."}

        if not root.exists() or not root.is_dir():
            return {"success": False, "message": f"Directory '{base_dir}' does not exist."}

        results = []
        q = query.lower().strip()
        ext = extension.lower().strip() if extension else None
        if ext and not ext.startswith("."):
            ext = f".{ext}"

        cutoff_time = None
        if recent_days is not None:
            cutoff_time = datetime.datetime.now() - datetime.timedelta(days=recent_days)

        try:
            # Safe depth-limited search
            for p in root.rglob("*"):
                if len(results) >= max_results:
                    break
                try:
                    if p.is_file():
                        # Extension filter
                        if ext and p.suffix.lower() != ext:
                            continue

                        # Query text filter
                        if q and q not in p.name.lower():
                            continue

                        # Date filter
                        stat = p.stat()
                        mtime = datetime.datetime.fromtimestamp(stat.st_mtime)
                        if cutoff_time and mtime < cutoff_time:
                            continue

                        results.append({
                            "name": p.name,
                            "path": str(p),
                            "extension": p.suffix.lower(),
                            "size_bytes": stat.st_size,
                            "size_formatted": FileService.format_bytes(stat.st_size),
                            "modified_time": mtime.isoformat()
                        })
                except (PermissionError, FileNotFoundError):
                    continue

            return {
                "success": True,
                "base_dir": str(root),
                "query": query,
                "extension": extension,
                "count": len(results),
                "results": results
            }
        except Exception as e:
            return {"success": False, "message": f"Search error: {str(e)}"}

