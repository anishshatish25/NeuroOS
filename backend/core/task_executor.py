import uuid
import datetime
from typing import Dict, Any, List, Optional
from backend.database import SessionLocal, AutomationTask
from backend.core.tool_registry import ToolRegistry

class TaskExecutor:
    _active_tasks: Dict[str, bool] = {} # task_id -> is_cancelled

    @classmethod
    def create_task_plan(cls, goal: str) -> Dict[str, Any]:
        """
        Decomposes complex multi-step goals into validated sequential execution steps.
        Prepares realistic agentic workflows.
        """
        goal_lower = goal.lower()
        task_id = str(uuid.uuid4())[:8]

        steps = []
        if "workspace" in goal_lower or "project workspace" in goal_lower:
            steps = [
                {"step_num": 1, "description": "Verify and inspect target workspace directory", "tool": "list_directory", "args": {"dir_path": "./data"}},
                {"step_num": 2, "description": "Create AI Projects workspace folder", "tool": "create_folder", "args": {"target_dir": "./data", "folder_name": "AI_Workspace"}},
                {"step_num": 3, "description": "Scan for existing Python project files", "tool": "search_files", "args": {"base_dir": "./data", "extension": ".py"}},
                {"step_num": 4, "description": "Check current system resource availability", "tool": "get_system_metrics", "args": {}},
                {"step_num": 5, "description": "Launch VS Code editor for workspace", "tool": "launch_application", "args": {"app_name": "code"}}
            ]
        elif "meeting" in goal_lower or "online meeting" in goal_lower:
            steps = [
                {"step_num": 1, "description": "Evaluate network throughput and connection stability", "tool": "get_system_metrics", "args": {}},
                {"step_num": 2, "description": "Verify hardware and CPU overhead", "tool": "get_ml_prediction", "args": {"target": "cpu"}},
                {"step_num": 3, "description": "Launch web browser for meeting connection", "tool": "launch_application", "args": {"app_name": "chrome"}},
                {"step_num": 4, "description": "Check for audio-processing application processes", "tool": "get_running_processes", "args": {"limit": 10}}
            ]
        elif "health" in goal_lower or "audit" in goal_lower or "diagnose" in goal_lower:
            steps = [
                {"step_num": 1, "description": "Audit CPU, memory, and storage metrics", "tool": "get_system_metrics", "args": {}},
                {"step_num": 2, "description": "Identify top memory and CPU consuming processes", "tool": "get_running_processes", "args": {"limit": 10}},
                {"step_num": 3, "description": "Run ML anomaly detection model", "tool": "get_ml_prediction", "args": {"target": "anomaly"}},
                {"step_num": 4, "description": "Inspect security alert log for anomalous spikes", "tool": "get_security_alerts", "args": {}},
                {"step_num": 5, "description": "Scan data repository for redundant duplicate files", "tool": "find_duplicate_files", "args": {"directory": "./data"}}
            ]
        else:
            # General multi-step plan
            steps = [
                {"step_num": 1, "description": f"Gather operational context for '{goal}'", "tool": "get_system_metrics", "args": {}},
                {"step_num": 2, "description": "Evaluate system workload capacity", "tool": "get_ml_prediction", "args": {"target": "workload"}}
            ]

        db = SessionLocal()
        try:
            task = AutomationTask(
                id=task_id,
                goal=goal,
                plan=steps,
                status="pending",
                current_step=0,
                total_steps=len(steps),
                created_at=datetime.datetime.utcnow()
            )
            db.add(task)
            db.commit()
        finally:
            db.close()

        cls._active_tasks[task_id] = False

        return {
            "task_id": task_id,
            "goal": goal,
            "status": "pending",
            "total_steps": len(steps),
            "steps": steps
        }

    @classmethod
    def execute_task(cls, task_id: str, confirmed: bool = False) -> Dict[str, Any]:
        """Executes each step of a planned agentic task sequentially with status tracking."""
        db = SessionLocal()
        task = None
        try:
            task = db.query(AutomationTask).filter(AutomationTask.id == task_id).first()
            if not task:
                return {"success": False, "message": f"Task {task_id} not found"}

            task.status = "running"
            db.commit()

            cls._active_tasks[task_id] = False
            executed_results = []

            for idx, step in enumerate(task.plan):
                # Check for cancellation
                if cls._active_tasks.get(task_id, False):
                    task.status = "cancelled"
                    task.completed_at = datetime.datetime.utcnow()
                    db.commit()
                    return {
                        "success": False,
                        "task_id": task_id,
                        "status": "cancelled",
                        "message": "Task was cancelled by the user.",
                        "completed_steps": executed_results
                    }

                task.current_step = idx + 1
                tool_name = step.get("tool")
                tool_args = step.get("args", {})

                # Execute tool
                tool_res = ToolRegistry.execute(tool_name, tool_args, confirmed=confirmed)
                step_result = {
                    "step_num": step.get("step_num"),
                    "description": step.get("description"),
                    "tool": tool_name,
                    "result": tool_res
                }
                executed_results.append(step_result)

                if not tool_res.get("success", False) and tool_res.get("requires_confirmation"):
                    task.status = "waiting_confirmation"
                    task.results = executed_results
                    db.commit()
                    return {
                        "success": False,
                        "task_id": task_id,
                        "status": "waiting_confirmation",
                        "message": tool_res.get("message"),
                        "pending_step": step
                    }

            task.status = "completed"
            task.completed_at = datetime.datetime.utcnow()
            task.results = executed_results
            db.commit()

            return {
                "success": True,
                "task_id": task_id,
                "status": "completed",
                "goal": task.goal,
                "steps_completed": len(executed_results),
                "results": executed_results
            }

        except Exception as e:
            if task:
                task.status = "failed"
                task.error_message = str(e)
                task.completed_at = datetime.datetime.utcnow()
                db.commit()
            return {"success": False, "task_id": task_id, "status": "failed", "error": str(e)}
        finally:
            db.close()

    @classmethod
    def cancel_task(cls, task_id: str) -> bool:
        """Signals task execution loop to halt."""
        cls._active_tasks[task_id] = True
        db = SessionLocal()
        try:
            task = db.query(AutomationTask).filter(AutomationTask.id == task_id).first()
            if task and task.status in ["running", "pending", "waiting_confirmation"]:
                task.status = "cancelled"
                task.completed_at = datetime.datetime.utcnow()
                db.commit()
                return True
            return False
        finally:
            db.close()

    @classmethod
    def get_task_history(cls, limit: int = 20) -> List[Dict[str, Any]]:
        db = SessionLocal()
        try:
            tasks = db.query(AutomationTask).order_by(AutomationTask.created_at.desc()).limit(limit).all()
            return [
                {
                    "id": t.id,
                    "goal": t.goal,
                    "status": t.status,
                    "current_step": t.current_step,
                    "total_steps": t.total_steps,
                    "plan": t.plan,
                    "results": t.results,
                    "error_message": t.error_message,
                    "created_at": t.created_at.isoformat() if t.created_at else None,
                    "completed_at": t.completed_at.isoformat() if t.completed_at else None
                }
                for t in tasks
            ]
        finally:
            db.close()

