from fastapi import APIRouter
from pydantic import BaseModel
from backend.core.task_executor import TaskExecutor

router = APIRouter(prefix="/api/automation", tags=["Agentic Automation"])

class PlanRequest(BaseModel):
    goal: str

class ExecuteRequest(BaseModel):
    task_id: str
    confirmed: bool = False

class CancelRequest(BaseModel):
    task_id: str

@router.post("/plan")
def create_plan(req: PlanRequest):
    return {"success": True, **TaskExecutor.create_task_plan(req.goal)}

@router.post("/execute")
def execute_plan(req: ExecuteRequest):
    return TaskExecutor.execute_task(req.task_id, confirmed=req.confirmed)

@router.post("/cancel")
def cancel_task(req: CancelRequest):
    cancelled = TaskExecutor.cancel_task(req.task_id)
    return {"success": cancelled, "message": "Task cancellation signal sent."}

@router.get("/history")
def get_task_history(limit: int = 20):
    return {
        "success": True,
        "tasks": TaskExecutor.get_task_history(limit=limit)
    }

