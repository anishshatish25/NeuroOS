from backend.main import health_check
from backend.api.system_routes import get_system_overview, get_cpu, get_memory
from backend.api.application_routes import list_known_apps
from backend.api.prediction_routes import get_all_predictions
from backend.api.assistant_routes import chat, ChatRequest

def test_health_endpoint():
    res = health_check()
    assert res["status"] == "healthy"
    assert res["app"] == "NeuroOS"

def test_system_overview_endpoint():
    res = get_system_overview()
    assert res["success"] is True
    assert "cpu" in res
    assert "memory" in res
    assert "disk" in res

def test_system_cpu_endpoint():
    res = get_cpu()
    assert res["success"] is True
    assert "cpu" in res

def test_system_memory_endpoint():
    res = get_memory()
    assert res["success"] is True
    assert "memory" in res

def test_applications_list_endpoint():
    res = list_known_apps()
    assert res["success"] is True
    assert len(res["applications"]) > 0

def test_predictions_endpoint():
    res = get_all_predictions()
    assert res["success"] is True
    assert "cpu" in res["predictions"]
    assert "workload" in res["predictions"]

def test_chat_endpoint():
    req = ChatRequest(message="check system performance", session_id="test_suite")
    res = chat(req)
    assert res["success"] is True
    assert "response" in res
