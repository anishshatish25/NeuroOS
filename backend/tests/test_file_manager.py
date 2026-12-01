import os
import shutil
from pathlib import Path
from backend.file_manager.file_service import FileService
from backend.file_manager.file_search import FileSearchService
from backend.file_manager.duplicate_detector import DuplicateDetector

TEST_DIR = Path("./data/test_sandbox")

def setup_module():
    TEST_DIR.mkdir(parents=True, exist_ok=True)

def teardown_module():
    if TEST_DIR.exists():
        shutil.rmtree(TEST_DIR, ignore_errors=True)

def test_create_and_read_file():
    folder_res = FileService.create_folder(str(TEST_DIR), "subfolder")
    assert folder_res["success"] is True

    test_file = TEST_DIR / "sample.txt"
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("Hello NeuroOS Test")

    read_res = FileService.read_text_file(str(test_file))
    assert read_res["success"] is True
    assert "Hello NeuroOS Test" in read_res["content"]

def test_file_search():
    res = FileSearchService.search(str(TEST_DIR), query="sample")
    assert res["success"] is True
    assert res["count"] >= 1
    assert any("sample.txt" in item["name"] for item in res["results"])

def test_duplicate_detector():
    # Create two identical files
    f1 = TEST_DIR / "file1.bin"
    f2 = TEST_DIR / "file2.bin"
    payload = b"NEURO_DUPLICATE_DATA_BLOCK_12345"
    with open(f1, "wb") as f:
        f.write(payload)
    with open(f2, "wb") as f:
        f.write(payload)

    dup_res = DuplicateDetector.find_duplicates(str(TEST_DIR))
    assert dup_res["success"] is True
    assert dup_res["duplicate_clusters"] >= 1

def test_path_safety_check():
    assert FileService.is_path_safe("C:\\Windows\\System32") is False
    assert FileService.is_path_safe("./data/projects") is True

