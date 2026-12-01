from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend.file_manager.file_service import FileService
from backend.file_manager.file_search import FileSearchService
from backend.file_manager.duplicate_detector import DuplicateDetector

router = APIRouter(prefix="/api/files", tags=["File Management"])

class SearchRequest(BaseModel):
    base_dir: str = "./data"
    query: str = ""
    extension: Optional[str] = None
    recent_days: Optional[int] = None

class CreateFolderRequest(BaseModel):
    target_dir: str
    folder_name: str

class ReadFileRequest(BaseModel):
    file_path: str
    max_chars: int = 50000

class MoveFileRequest(BaseModel):
    source_path: str
    destination_dir: str

class DeleteFileRequest(BaseModel):
    target_path: str
    confirmed: bool = False

class DuplicateRequest(BaseModel):
    directory: str = "./data"

@router.get("/list")
def list_files(dir_path: Optional[str] = None):
    return FileService.list_directory(dir_path)

@router.post("/search")
def search_files(req: SearchRequest):
    return FileSearchService.search(
        base_dir=req.base_dir,
        query=req.query,
        extension=req.extension,
        recent_days=req.recent_days
    )

@router.post("/create-folder")
def create_folder(req: CreateFolderRequest):
    return FileService.create_folder(req.target_dir, req.folder_name)

@router.post("/read")
def read_file(req: ReadFileRequest):
    return FileService.read_text_file(req.file_path, max_chars=req.max_chars)

@router.post("/move")
def move_file(req: MoveFileRequest):
    return FileService.move_file(req.source_path, req.destination_dir)

@router.post("/copy")
def copy_file(req: MoveFileRequest):
    return FileService.copy_file(req.source_path, req.destination_dir)

@router.post("/delete")
def delete_item(req: DeleteFileRequest):
    return FileService.delete_item(req.target_path, confirmed=req.confirmed)

@router.post("/duplicates")
def find_duplicates(req: DuplicateRequest):
    return DuplicateDetector.find_duplicates(req.directory)

