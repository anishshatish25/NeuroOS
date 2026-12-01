from fastapi import APIRouter, UploadFile, File, Form
from pydantic import BaseModel
import os
import shutil
from backend.documents.rag_service import RAGService
from backend.config import settings

router = APIRouter(prefix="/api/documents", tags=["Document Assistant"])

class AskDocumentRequest(BaseModel):
    doc_id: str
    query: str
    top_k: int = 3

class SummarizeRequest(BaseModel):
    doc_id: str

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    docs_dir = settings.DOCS_DIR
    os.makedirs(docs_dir, exist_ok=True)
    file_path = os.path.join(docs_dir, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    res = RAGService.load_document(file_path)
    return res

@router.post("/ask")
def ask_document(req: AskDocumentRequest):
    return RAGService.query_document(doc_id=req.doc_id, query=req.query, top_k=req.top_k)

@router.post("/summarize")
def summarize_document(req: SummarizeRequest):
    return RAGService.summarize_document(doc_id=req.doc_id)

