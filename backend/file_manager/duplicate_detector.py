import hashlib
from pathlib import Path
from typing import Dict, Any, List
from collections import defaultdict
from backend.file_manager.file_service import FileService

class DuplicateDetector:
    @staticmethod
    def calculate_hash(file_path: Path, block_size: int = 65536) -> str:
        """Computes SHA256 cryptographic digest of a file."""
        hasher = hashlib.sha256()
        with open(file_path, 'rb') as f:
            buf = f.read(block_size)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(block_size)
        return hasher.hexdigest()

    @classmethod
    def find_duplicates(cls, directory: str, max_files: int = 200) -> Dict[str, Any]:
        """
        Scans directory and groups identical files by SHA-256 hash.
        """
        root = Path(directory).resolve()
        if not FileService.is_path_safe(str(root)):
            return {"success": False, "message": "Access restricted for this directory."}

        size_groups = defaultdict(list)
        scanned_count = 0

        # Step 1: Quick grouping by byte size
        for p in root.rglob("*"):
            if scanned_count >= max_files:
                break
            try:
                if p.is_file():
                    scanned_count += 1
                    sz = p.stat().st_size
                    if sz > 0: # ignore 0-byte files
                        size_groups[sz].append(p)
            except (PermissionError, FileNotFoundError):
                continue

        # Step 2: Hash files with identical sizes
        hash_groups = defaultdict(list)
        for sz, files in size_groups.items():
            if len(files) > 1:
                for f in files:
                    try:
                        file_hash = cls.calculate_hash(f)
                        hash_groups[file_hash].append({
                            "name": f.name,
                            "path": str(f),
                            "size_bytes": sz,
                            "size_formatted": FileService.format_bytes(sz)
                        })
                    except Exception:
                        continue

        # Filter to actual duplicate sets (length > 1)
        duplicate_sets = [group for group in hash_groups.values() if len(group) > 1]
        duplicate_count = sum(len(group) - 1 for group in duplicate_sets)

        return {
            "success": True,
            "directory": str(root),
            "scanned_files": scanned_count,
            "duplicate_clusters": len(duplicate_sets),
            "redundant_files_count": duplicate_count,
            "duplicates": duplicate_sets
        }

