from backend.core.permission_manager import PermissionManager
from backend.core.tool_registry import ToolRegistry
from backend.core.intent_handler import IntentHandler
from backend.core.task_executor import TaskExecutor

def test_permission_manager():
    # Read-only operation allowed automatically
    allowed, req_conf, _ = PermissionManager.check_permission("get_system_metrics", {})
    assert allowed is True
    assert req_conf is False

    # Destructive operation requires confirmation
    allowed_del, req_conf_del, _ = PermissionManager.check_permission("delete_file_or_folder", {"target_path": "test.txt"}, confirmed=False)
    assert allowed_del is False
    assert req_conf_del is True

    # User confirmed allows destructive operation
    allowed_conf, _, _ = PermissionManager.check_permission("delete_file_or_folder", {"target_path": "test.txt"}, confirmed=True)
    assert allowed_conf is True

def test_tool_registry():
    defs = ToolRegistry.get_tool_definitions()
    assert len(defs) >= 10
    names = [d["function"]["name"] for d in defs]
    assert "get_system_metrics" in names
    assert "launch_application" in names
    assert "search_files" in names

    exec_res = ToolRegistry.execute("get_system_metrics", {})
    assert exec_res["success"] is True
    assert "metrics" in exec_res

def test_intent_handler():
    m1 = IntentHandler.match_deterministic_intent("check cpu usage")
    assert m1 is not None
    assert m1["tool"] == "get_system_metrics"

    m2 = IntentHandler.match_deterministic_intent("open google chrome")
    assert m2 is not None
    assert m2["tool"] == "launch_application"

def test_task_executor():
    plan = TaskExecutor.create_task_plan("Prepare my project workspace")
    assert plan["task_id"] is not None
    assert plan["total_steps"] >= 3
    assert plan["status"] == "pending"

