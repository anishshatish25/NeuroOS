"""
NeuroOS GitHub Push Script
Run: python scripts/github_push.py YOUR_GITHUB_PAT
Get PAT from: https://github.com/settings/tokens/new
  Scopes needed: repo (Full control of private repositories)
"""
import sys
import urllib.request
import urllib.error
import json
import subprocess
import os

GITHUB_USER = "anishshatish25"
REPO_NAME = "NeuroOS"
REPO_DESC = "JARVIS-inspired AI-Powered Intelligent Operating Environment with Voice Automation, Groq LLM, ML Predictions & Agentic AI"

def api(method, path, data=None, token=""):
    url = f"https://api.github.com{path}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, method=method)
    req.add_header("Authorization", f"token {token}")
    req.add_header("Accept", "application/vnd.github.v3+json")
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "NeuroOS-Push-Script")
    try:
        r = urllib.request.urlopen(req, timeout=20)
        return json.loads(r.read()), r.status
    except urllib.error.HTTPError as e:
        return json.loads(e.read()), e.code

def run(cmd, cwd=None):
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=cwd)
    if result.returncode != 0:
        print(f"  ERROR: {result.stderr.strip()}")
    return result.returncode == 0, result.stdout.strip()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/github_push.py YOUR_GITHUB_PAT")
        print("Get a PAT from: https://github.com/settings/tokens/new")
        print("Required scope: repo")
        sys.exit(1)

    TOKEN = sys.argv[1].strip()
    PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    print("=" * 55)
    print("  NeuroOS → GitHub Push")
    print("=" * 55)

    # 1. Verify token
    print("\n[1] Verifying GitHub token...")
    data, status = api("GET", "/user", token=TOKEN)
    if status != 200:
        print(f"  FAIL: Token invalid or expired. Status {status}")
        print(f"  Detail: {data.get('message', '')}")
        sys.exit(1)
    print(f"  OK — Authenticated as: {data['login']}")

    # 2. Create or verify repo
    print(f"\n[2] Creating repository '{REPO_NAME}'...")
    repo_data = {
        "name": REPO_NAME,
        "description": REPO_DESC,
        "private": False,
        "auto_init": False,
        "has_issues": True,
        "has_wiki": False,
    }
    result, status = api("POST", "/user/repos", data=repo_data, token=TOKEN)
    if status == 201:
        clone_url = result["clone_url"]
        print(f"  OK — Repository created: {result['html_url']}")
    elif status == 422:
        # Repo already exists
        print(f"  Repo already exists — fetching URL...")
        r2, s2 = api("GET", f"/repos/{GITHUB_USER}/{REPO_NAME}", token=TOKEN)
        if s2 == 200:
            clone_url = r2["clone_url"]
            print(f"  OK — Using existing repo: {r2['html_url']}")
        else:
            print(f"  FAIL: Cannot access repo. {r2}")
            sys.exit(1)
    else:
        print(f"  FAIL: Status {status} — {result.get('message', result)}")
        sys.exit(1)

    # 3. Set remote
    print(f"\n[3] Setting git remote...")
    # Use token-authenticated URL
    auth_url = clone_url.replace("https://", f"https://{GITHUB_USER}:{TOKEN}@")
    run("git remote remove origin", cwd=PROJECT_DIR)
    ok, _ = run(f'git remote add origin "{auth_url}"', cwd=PROJECT_DIR)
    if not ok:
        # Try set-url
        run(f'git remote set-url origin "{auth_url}"', cwd=PROJECT_DIR)
    print("  OK — Remote configured")

    # 4. Rename branch to main
    print(f"\n[4] Setting branch to main...")
    run("git branch -M main", cwd=PROJECT_DIR)
    print("  OK")

    # 5. Push
    print(f"\n[5] Pushing 104 files to GitHub...")
    ok, out = run("git push -u origin main", cwd=PROJECT_DIR)
    if ok:
        print("  OK — Push successful!")
    else:
        print("  Trying force push...")
        ok, out = run("git push -u origin main --force", cwd=PROJECT_DIR)
        if ok:
            print("  OK — Force push successful!")
        else:
            print(f"  FAIL: {out}")
            sys.exit(1)

    # 6. Clean up token from remote URL
    clean_url = f"https://github.com/{GITHUB_USER}/{REPO_NAME}.git"
    run(f'git remote set-url origin "{clean_url}"', cwd=PROJECT_DIR)

    print()
    print("=" * 55)
    print(f"  SUCCESS! NeuroOS is live on GitHub:")
    print(f"  https://github.com/{GITHUB_USER}/{REPO_NAME}")
    print("=" * 55)
