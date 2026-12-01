#!/usr/bin/env python3
"""
NeuroOS Application Launcher
Runs FastAPI with Uvicorn and auto-opens the browser.
"""
import os
import sys
import time
import threading
import webbrowser
import uvicorn

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.config import settings


def _open_browser(url: str, delay: float = 2.5):
    """Opens the browser after a short delay to let the server start."""
    time.sleep(delay)
    webbrowser.open(url)


def main():
    url = f"http://{settings.HOST}:{settings.PORT}"
    print("=" * 65)
    print("   NEUROOS – AUTONOMOUS AI OPERATING ENVIRONMENT")
    print(f"   Version {settings.APP_VERSION}  |  Safe Mode: {settings.SAFE_MODE}")
    print("=" * 65)
    print(f"  Web Interface : {url}")
    print(f"  API Docs      : {url}/docs")
    print(f"  Groq Model    : {settings.GROQ_MODEL}")
    print("=" * 65)
    print("  Starting server... (first startup may take ~15s while ML models load)")
    print("=" * 65)

    # Open browser once server is up
    threading.Thread(target=_open_browser, args=(url,), daemon=True).start()

    uvicorn.run(
        "backend.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()
