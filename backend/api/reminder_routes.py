from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend.reminders.reminder_service import ReminderService

router = APIRouter(prefix="/api/reminders", tags=["Personal Reminders"])

class CreateReminderRequest(BaseModel):
    title: str
    due_time: str # ISO formatted string
    description: Optional[str] = None

class CompleteReminderRequest(BaseModel):
    reminder_id: int

class DeleteReminderRequest(BaseModel):
    reminder_id: int

@router.get("")
def list_reminders(include_completed: bool = False):
    return {
        "success": True,
        "reminders": ReminderService.list_reminders(include_completed=include_completed)
    }

@router.post("/create")
def create_reminder(req: CreateReminderRequest):
    return ReminderService.create_reminder(
        title=req.title,
        due_time_iso=req.due_time,
        description=req.description
    )

@router.post("/complete")
def complete_reminder(req: CompleteReminderRequest):
    ok = ReminderService.complete_reminder(req.reminder_id)
    return {"success": ok, "reminder_id": req.reminder_id}

@router.post("/delete")
def delete_reminder(req: DeleteReminderRequest):
    ok = ReminderService.delete_reminder(req.reminder_id)
    return {"success": ok, "reminder_id": req.reminder_id}

