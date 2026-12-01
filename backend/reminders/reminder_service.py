import datetime
from typing import List, Dict, Any, Optional
from backend.database import SessionLocal, Reminder

class ReminderService:
    @staticmethod
    def create_reminder(title: str, due_time_iso: str, description: Optional[str] = None) -> Dict[str, Any]:
        """Creates a scheduled reminder in database."""
        db = SessionLocal()
        try:
            try:
                due_dt = datetime.datetime.fromisoformat(due_time_iso)
            except Exception:
                due_dt = datetime.datetime.utcnow() + datetime.timedelta(hours=1)

            reminder = Reminder(
                title=title,
                description=description,
                due_time=due_dt,
                is_completed=False,
                created_at=datetime.datetime.utcnow()
            )
            db.add(reminder)
            db.commit()
            db.refresh(reminder)

            return {
                "success": True,
                "reminder": {
                    "id": reminder.id,
                    "title": reminder.title,
                    "due_time": reminder.due_time.isoformat(),
                    "description": reminder.description,
                    "is_completed": reminder.is_completed
                }
            }
        finally:
            db.close()

    @staticmethod
    def list_reminders(include_completed: bool = False) -> List[Dict[str, Any]]:
        """Lists active or all reminders."""
        db = SessionLocal()
        try:
            q = db.query(Reminder)
            if not include_completed:
                q = q.filter(Reminder.is_completed == False)
            reminders = q.order_by(Reminder.due_time.asc()).all()

            return [
                {
                    "id": r.id,
                    "title": r.title,
                    "description": r.description,
                    "due_time": r.due_time.isoformat(),
                    "is_completed": r.is_completed,
                    "created_at": r.created_at.isoformat()
                }
                for r in reminders
            ]
        finally:
            db.close()

    @staticmethod
    def complete_reminder(reminder_id: int) -> bool:
        """Marks reminder as completed."""
        db = SessionLocal()
        try:
            rem = db.query(Reminder).filter(Reminder.id == reminder_id).first()
            if rem:
                rem.is_completed = True
                db.commit()
                return True
            return False
        finally:
            db.close()

    @staticmethod
    def delete_reminder(reminder_id: int) -> bool:
        """Deletes reminder."""
        db = SessionLocal()
        try:
            rem = db.query(Reminder).filter(Reminder.id == reminder_id).first()
            if rem:
                db.delete(rem)
                db.commit()
                return True
            return False
        finally:
            db.close()

