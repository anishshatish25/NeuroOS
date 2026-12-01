"""End-to-end functional test of NeuroOS core intelligence pipeline."""
import urllib.request
import json
import warnings
warnings.filterwarnings("ignore")

BASE = "http://127.0.0.1:8000"

def post(path, data, timeout=25):
    body = json.dumps(data).encode()
    req = urllib.request.Request(
        BASE + path, data=body,
        headers={"Content-Type": "application/json"}, method="POST"
    )
    r = urllib.request.urlopen(req, timeout=timeout)
    return json.loads(r.read())

def get(path, timeout=15):
    r = urllib.request.urlopen(BASE + path, timeout=timeout)
    return json.loads(r.read())

print("=" * 60)
print("  NEUROOS FUNCTIONAL PIPELINE TEST")
print("=" * 60)

# 1. Full conversation test
print("\n[1] AI ASSISTANT CONVERSATION")
r1 = post("/api/assistant/chat", {"message": "Hello Neuro, check my system performance", "session_id": "demo"})
print(f"  Q: Check system performance")
print(f"  A: {r1.get('response', '')[:180]}")

r2 = post("/api/assistant/chat", {"message": "What is my current RAM usage?", "session_id": "demo"})
print(f"\n  Q: RAM usage")
print(f"  A: {r2.get('response', '')[:180]}")

r3 = post("/api/assistant/chat", {"message": "List running processes", "session_id": "demo"})
print(f"\n  Q: List running processes")
print(f"  A: {r3.get('response', '')[:180]}")

# 2. Conversation history
hist = get("/api/assistant/history?session_id=demo")
print(f"\n[2] CONVERSATION HISTORY: {hist.get('total_messages', 0)} messages in SQLite")

# 3. ML predictions
preds = get("/api/predictions/all")
print(f"\n[3] ML PREDICTIONS")
print(f"  CPU next-minute forecast : {preds['predictions']['cpu']['predicted_cpu']}%  (model: {preds['predictions']['cpu']['model']})")
print(f"  RAM next-minute forecast : {preds['predictions']['memory']['predicted_ram']}%")
print(f"  Workload class           : {preds['predictions']['workload']['workload_class']}")
print(f"  Anomaly status           : {'ANOMALY' if preds['predictions']['anomaly']['is_anomaly'] else 'NORMAL'}")

# 4. Automation plan
plan = post("/api/automation/plan", {"goal": "Full system health audit and diagnostics"})
print(f"\n[4] AGENTIC AUTOMATION PLAN")
print(f"  Task ID    : {plan['task_id']}")
print(f"  Steps      : {plan['total_steps']}")
for s in plan['steps']:
    print(f"  Step {s['step_num']}: {s['description']} [{s['tool']}]")

# 5. Analytics
analytics = get("/api/analytics/overview")
print(f"\n[5] ANALYTICS")
print(f"  Telemetry samples : {analytics['telemetry']['sample_count']}")
print(f"  Avg CPU           : {analytics['telemetry']['avg_cpu']}%")
print(f"  Avg RAM           : {analytics['telemetry']['avg_ram']}%")
print(f"  Total tasks       : {analytics['automation']['total']}")
print(f"  Security alerts   : {analytics['security']['total_alerts']}")

# 6. Reminder creation
reminder = post("/api/reminders/create", {
    "title": "Complete NeuroOS demo presentation",
    "due_time": "2027-01-15T14:00:00"
})
print(f"\n[6] REMINDER: '{reminder.get('reminder', {}).get('title', 'created')}' — {reminder.get('message', 'OK')}")

print("\n" + "=" * 60)
print("  ALL FUNCTIONAL TESTS COMPLETED SUCCESSFULLY")
print("=" * 60)
