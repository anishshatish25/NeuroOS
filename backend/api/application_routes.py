from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional, List
from backend.computer.application_manager import ApplicationManager

router = APIRouter(prefix="/api/applications", tags=["Application Control"])

class LaunchRequest(BaseModel):
    app_name: str
    args: Optional[List[str]] = None

class CloseRequest(BaseModel):
    app_name: str
    confirmed: bool = False

@router.get("/list")
def list_known_apps():
    return {
        "success": True,
        "applications": ApplicationManager.list_known_applications()
    }

@router.get("/running")
def list_running_apps():
    return {
        "success": True,
        "running_applications": ApplicationManager.list_running_applications()
    }

@router.post("/launch")
def launch_application(req: LaunchRequest):
    return ApplicationManager.launch(req.app_name, args=req.args)

@router.post("/close")
def close_application(req: CloseRequest):
    return ApplicationManager.close_app(req.app_name, require_confirmation=True, confirmed=req.confirmed)

