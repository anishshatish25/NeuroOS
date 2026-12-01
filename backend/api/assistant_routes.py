from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, Dict, Any
from backend.core.agent_orchestrator import AgentOrchestrator
from backend.database import SessionLocal, ConversationHistory

router = APIRouter(prefix="/api/assistant", tags=["AI Assistant"])

class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"
    confirmed: bool = False
    pending_tool: Optional[str] = None
    pending_args: Optional[Dict[str, Any]] = None

@router.post("/chat")
def chat(req: ChatRequest):
    res = AgentOrchestrator.process_message(
        user_text=req.message,
        session_id=req.session_id,
        confirmed=req.confirmed,
        pending_tool=req.pending_tool,
        pending_args=req.pending_args
    )
    return {"success": True, **res}

@router.get("/history")
def get_history(session_id: str = "default", limit: int = 30):
    db = SessionLocal()
    try:
        records = db.query(ConversationHistory).filter(
            ConversationHistory.session_id == session_id
        ).order_by(ConversationHistory.created_at.asc()).limit(limit).all()

        return {
            "success": True,
            "session_id": session_id,
            "total_messages": len(records),
            "messages": [
                {
                    "id": r.id,
                    "role": r.role,
                    "content": r.content,
                    "tool_calls": r.tool_calls,
                    "created_at": r.created_at.isoformat()
                }
                for r in records
            ]
        }
    finally:
        db.close()

