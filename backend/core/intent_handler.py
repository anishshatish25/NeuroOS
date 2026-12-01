import re
from typing import Dict, Any, Optional

class IntentHandler:
    @staticmethod
    def match_deterministic_intent(user_text: str) -> Optional[Dict[str, Any]]:
        """
        Rule-based intent parser for offline mode.
        Covers greetings, system metrics, process info, app control, file ops, ML, security.
        """
        text = user_text.lower().strip()

        # 0. Greetings / conversational
        if any(k in text for k in ["hello", "hi neuro", "hey neuro", "good morning", "how are you", "what can you do", "help me"]):
            return None  # Let the deterministic fallback message handle these

        # 1. System metrics
        if any(k in text for k in ["check cpu", "cpu usage", "system performance", "system metrics", "show memory", "ram usage", "check ram", "how much ram", "system status", "system health", "hardware stats"]):
            return {
                "intent": "system_metrics",
                "tool": "get_system_metrics",
                "args": {}
            }

        # 2. Running processes
        if any(k in text for k in ["what applications are running", "running processes", "list processes", "running tasks", "show processes", "top processes", "resource hogs"]):
            return {
                "intent": "running_processes",
                "tool": "get_running_processes",
                "args": {"limit": 15}
            }

        # 3. Launch application
        m_launch = re.search(r"(?:open|launch|start|run)\s+(?:the\s+)?([a-zA-Z0-9_\-\s]+)", text)
        if m_launch:
            app_target = m_launch.group(1).strip()
            # Ignore false matches like "open files" or "open folder"
            if app_target not in ["files", "folder", "my folder", "my files", "settings", "the terminal"]:
                return {
                    "intent": "launch_application",
                    "tool": "launch_application",
                    "args": {"app_name": app_target}
                }

        # 4. Close application
        m_close = re.search(r"(?:close|exit|terminate|kill)\s+(?:the\s+)?([a-zA-Z0-9_\-\s]+)", text)
        if m_close:
            app_target = m_close.group(1).strip()
            return {
                "intent": "close_application",
                "tool": "close_application",
                "args": {"app_name": app_target}
            }

        # 5. Create folder
        m_folder = re.search(r"create\s+(?:a\s+)?folder\s+(?:named\s+|called\s+)?([a-zA-Z0-9_\-\s]+)", text)
        if m_folder:
            folder_name = m_folder.group(1).strip()
            return {
                "intent": "create_folder",
                "tool": "create_folder",
                "args": {"target_dir": "./data", "folder_name": folder_name}
            }

        # 6. Search files
        m_search = re.search(r"(?:search|find)\s+(?:all\s+)?([a-zA-Z0-9_\*\.\s]+)\s+files?", text)
        if m_search:
            pattern = m_search.group(1).strip()
            ext = None
            if "pdf" in pattern:
                ext = ".pdf"
            elif "python" in pattern or "py" in pattern:
                ext = ".py"
            elif "doc" in pattern:
                ext = ".docx"
            return {
                "intent": "search_files",
                "tool": "search_files",
                "args": {"base_dir": "./data", "query": pattern.replace("all", "").strip(), "extension": ext}
            }

        # 7. Screenshot
        if any(k in text for k in ["take screenshot", "capture screen", "screenshot", "grab screen"]):
            return {
                "intent": "take_screenshot",
                "tool": "take_screenshot",
                "args": {}
            }

        # 8. Machine Learning Predictions
        if any(k in text for k in ["predict cpu", "predict ram", "predict workload", "forecast usage", "future performance", "ml prediction"]):
            return {
                "intent": "ml_prediction",
                "tool": "get_ml_prediction",
                "args": {"target": "all"}
            }

        # 9. Duplicate detection
        if any(k in text for k in ["find duplicates", "duplicate files", "duplicate images", "check duplicates"]):
            return {
                "intent": "find_duplicates",
                "tool": "find_duplicate_files",
                "args": {"directory": "./data"}
            }

        # 10. Security alerts
        if any(k in text for k in ["security alerts", "security status", "anomalies", "show alerts", "check security"]):
            return {
                "intent": "security_alerts",
                "tool": "get_security_alerts",
                "args": {}
            }

        return None

