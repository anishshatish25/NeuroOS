import os

views = [
    'dashboard', 'assistant', 'applications', 'files',
    'monitoring', 'security', 'analytics', 'documents',
    'reminders', 'settings'
]

template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="0; url=/?view={view}">
    <title>Redirecting to NeuroOS {view}</title>
    <script>
        window.location.replace("/?view={view}");
    </script>
</head>
<body style="background: #040814; color: #00f3ff; font-family: sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh;">
    <div>Loading NeuroOS {view}...</div>
</body>
</html>
"""

frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")

for v in views:
    path = os.path.join(frontend_dir, f"{v}.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(template.format(view=v))

print("Created 10 sub-page redirect files.")

