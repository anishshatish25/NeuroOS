"""Quick integration test - hits every major API endpoint and reports pass/fail."""
import urllib.request
import json
import warnings
warnings.filterwarnings("ignore")

BASE = "http://127.0.0.1:8000"

def get(path, timeout=12):
    try:
        r = urllib.request.urlopen(BASE + path, timeout=timeout)
        return json.loads(r.read())
    except Exception as e:
        return {"error": str(e)}

def post(path, data, timeout=20):
    try:
        body = json.dumps(data).encode()
        req = urllib.request.Request(
            BASE + path, data=body,
            headers={"Content-Type": "application/json"}, method="POST"
        )
        r = urllib.request.urlopen(req, timeout=timeout)
        return json.loads(r.read())
    except Exception as e:
        return {"error": str(e)}

def check_200(path):
    try:
        r = urllib.request.urlopen(BASE + path, timeout=10)
        return {"success": True, "status": r.status}
    except Exception as e:
        return {"error": str(e)}

tests = [
    ("Health Check",           lambda: get("/api/health")),
    ("System Overview",        lambda: get("/api/system/overview")),
    ("CPU Info",               lambda: get("/api/system/cpu")),
    ("Memory Info",            lambda: get("/api/system/memory")),
    ("Disk Info",              lambda: get("/api/system/disk")),
    ("Network Info",           lambda: get("/api/system/network")),
    ("Process List",           lambda: get("/api/processes/list", timeout=15)),
    ("Optimization Advice",    lambda: get("/api/system/optimization", timeout=15)),
    ("Chat - Hello",           lambda: post("/api/assistant/chat", {"message": "Hello Neuro", "session_id": "test123"})),
    ("Chat - CPU Check",       lambda: post("/api/assistant/chat", {"message": "Check my CPU usage", "session_id": "test123"})),
    ("Chat - Open Chrome",     lambda: post("/api/assistant/chat", {"message": "Open Google Chrome", "session_id": "test123"})),
    ("Chat History",           lambda: get("/api/assistant/history?session_id=test123")),
    ("Applications List",      lambda: get("/api/applications/list", timeout=15)),
    ("Running Apps",           lambda: get("/api/applications/running", timeout=15)),
    ("Files List",             lambda: get("/api/files/list")),
    ("File Search",            lambda: post("/api/files/search", {"base_dir": "./data", "name_pattern": "*.db"})),
    ("ML Predictions",         lambda: get("/api/predictions/all")),
    ("Prediction History",     lambda: get("/api/predictions/history?limit=5")),
    ("Security Alerts",        lambda: get("/api/security/alerts")),
    ("Reminders List",         lambda: get("/api/reminders")),
    ("Create Reminder",        lambda: post("/api/reminders/create", {"title": "Test Reminder", "due_time": "2027-01-01T10:00:00"})),
    ("Settings Get",           lambda: get("/api/settings")),
    ("Analytics Overview",     lambda: get("/api/analytics/overview")),
    ("Automation Plan",        lambda: post("/api/automation/plan", {"goal": "Full system health audit"})),
    ("Automation History",     lambda: get("/api/automation/history")),
    ("Voice Wake Check",       lambda: post("/api/voice/wake-check", {"text": "hey neuro open chrome"})),
    ("Frontend Loads (HTML)",  lambda: check_200("/")),
]

passed = 0
failed = 0
print("\n" + "=" * 65)
print("  NEUROOS FULL INTEGRATION TEST SUITE")
print("=" * 65)

for name, fn in tests:
    result = fn()
    is_error = "error" in result
    if not is_error:
        ok = result.get("success", True) is not False
    else:
        ok = False

    if ok:
        passed += 1
    else:
        failed += 1

    status = "PASS" if ok else "FAIL"
    detail = ""
    if not ok:
        detail = " | " + str(result.get("error", result.get("detail", result.get("message", ""))))[:60]
    print(f"  [{status}] {name:<35}{detail}")

print("=" * 65)
print(f"  Results: {passed} passed, {failed} failed out of {len(tests)} tests")
print("=" * 65)
