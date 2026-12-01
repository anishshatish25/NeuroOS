from enum import Enum
from typing import Dict, Any, Tuple

class PermissionLevel(str, Enum):
    READ_ONLY = "read_only"       # Read telemetry, search files, read documentation
    REVERSIBLE = "reversible"     # Launch application, create folder, screenshot
    SENSITIVE = "sensitive"       # Move files, close application, type text
    DESTRUCTIVE = "destructive"   # Delete files, terminate processes, power options

class PermissionManager:
    # Tool name to permission level mapping
    TOOL_PERMISSIONS: Dict[str, PermissionLevel] = {
        "get_system_metrics": PermissionLevel.READ_ONLY,
        "get_running_processes": PermissionLevel.READ_ONLY,
        "search_files": PermissionLevel.READ_ONLY,
        "list_directory": PermissionLevel.READ_ONLY,
        "read_file_content": PermissionLevel.READ_ONLY,
        "find_duplicate_files": PermissionLevel.READ_ONLY,
        "get_ml_prediction": PermissionLevel.READ_ONLY,
        "get_security_alerts": PermissionLevel.READ_ONLY,
        "ask_document": PermissionLevel.READ_ONLY,
        "list_reminders": PermissionLevel.READ_ONLY,

        "launch_application": PermissionLevel.REVERSIBLE,
        "create_folder": PermissionLevel.REVERSIBLE,
        "take_screenshot": PermissionLevel.REVERSIBLE,
        "activate_window": PermissionLevel.REVERSIBLE,
        "minimize_window": PermissionLevel.REVERSIBLE,
        "create_reminder": PermissionLevel.REVERSIBLE,

        "move_file": PermissionLevel.SENSITIVE,
        "copy_file": PermissionLevel.SENSITIVE,
        "type_text": PermissionLevel.SENSITIVE,
        "press_hotkey": PermissionLevel.SENSITIVE,
        "close_application": PermissionLevel.SENSITIVE,

        "delete_file_or_folder": PermissionLevel.DESTRUCTIVE,
        "terminate_process": PermissionLevel.DESTRUCTIVE
    }

    @classmethod
    def check_permission(cls, tool_name: str, arguments: Dict[str, Any], confirmed: bool = False) -> Tuple[bool, bool, str]:
        """
        Returns: (is_allowed, requires_confirmation, reason_message)
        """
        level = cls.TOOL_PERMISSIONS.get(tool_name, PermissionLevel.SENSITIVE)

        if level in (PermissionLevel.READ_ONLY, PermissionLevel.REVERSIBLE):
            return True, False, "Approved automatically by policy."

        if level == PermissionLevel.SENSITIVE:
            if tool_name == "close_application" and not confirmed:
                return False, True, f"Closing application '{arguments.get('app_name', '')}' requires confirmation to avoid loss of unsaved work."
            return True, False, "Sensitive action permitted."

        if level == PermissionLevel.DESTRUCTIVE:
            if not confirmed:
                target = arguments.get("target_path") or arguments.get("pid") or "target resource"
                return False, True, f"Destructive operation on '{target}' requires explicit user confirmation."
            return True, False, "User confirmed destructive action."

        return True, False, "Action permitted."

