import json
from typing import Dict, Any, List, Optional
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.monitoring.network_monitor import NetworkMonitor
from backend.monitoring.process_monitor import ProcessMonitor
from backend.computer.application_manager import ApplicationManager
from backend.computer.window_manager import WindowManager
from backend.computer.automation_service import AutomationService
from backend.file_manager.file_service import FileService
from backend.file_manager.file_search import FileSearchService
from backend.file_manager.duplicate_detector import DuplicateDetector
from backend.ml_engine.cpu_prediction import CPUPredictor
from backend.ml_engine.memory_prediction import MemoryPredictor
from backend.ml_engine.workload_classifier import WorkloadClassifier
from backend.ml_engine.anomaly_detection import MLAnomalyDetector
from backend.security.anomaly_monitor import AnomalyMonitor
from backend.core.permission_manager import PermissionManager

class ToolRegistry:
    @staticmethod
    def get_tool_definitions() -> List[Dict[str, Any]]:
        """Returns JSON schema definitions for Groq function/tool calling."""
        return [
            {
                "type": "function",
                "function": {
                    "name": "get_system_metrics",
                    "description": "Retrieves real-time CPU, RAM, disk, and network hardware metrics.",
                    "parameters": {"type": "object", "properties": {}, "required": []}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_running_processes",
                    "description": "Lists top running processes and resource consumption.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "limit": {"type": "integer", "description": "Number of processes to return, default 20"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "launch_application",
                    "description": "Launches an installed desktop application (e.g. Chrome, VS Code, Notepad, Calculator, Explorer).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "app_name": {"type": "string", "description": "Name or alias of application to open"}
                        },
                        "required": ["app_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "close_application",
                    "description": "Closes a running application (requires confirmation).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "app_name": {"type": "string", "description": "Name of application to close"}
                        },
                        "required": ["app_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "list_directory",
                    "description": "Lists files and subdirectories inside a given path.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "dir_path": {"type": "string", "description": "Target directory path"}
                        }
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "search_files",
                    "description": "Searches for files by name keyword or extension across a base folder.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "base_dir": {"type": "string", "description": "Base folder to search in"},
                            "query": {"type": "string", "description": "Filename keyword or pattern"},
                            "extension": {"type": "string", "description": "Optional file extension like .pdf or .py"}
                        },
                        "required": ["base_dir"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_folder",
                    "description": "Creates a new folder at target directory.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target_dir": {"type": "string", "description": "Parent directory path"},
                            "folder_name": {"type": "string", "description": "Name of new folder"}
                        },
                        "required": ["target_dir", "folder_name"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "read_file_content",
                    "description": "Reads text content from a specified file.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "file_path": {"type": "string", "description": "Absolute or relative file path"}
                        },
                        "required": ["file_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "move_file",
                    "description": "Moves a file to a destination folder.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "source_path": {"type": "string", "description": "Path to source file"},
                            "destination_dir": {"type": "string", "description": "Target directory"}
                        },
                        "required": ["source_path", "destination_dir"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "delete_file_or_folder",
                    "description": "Permanently deletes a file or folder (requires explicit user confirmation).",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target_path": {"type": "string", "description": "File or folder to delete"}
                        },
                        "required": ["target_path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "find_duplicate_files",
                    "description": "Identifies duplicate files using SHA-256 hash comparison.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "directory": {"type": "string", "description": "Directory to scan"}
                        },
                        "required": ["directory"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_ml_prediction",
                    "description": "Retrieves Machine Learning forecasts for CPU, RAM, Workload classification, or Anomaly detection.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "target": {"type": "string", "enum": ["cpu", "memory", "workload", "anomaly", "all"], "description": "Target prediction type"}
                        },
                        "required": ["target"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "take_screenshot",
                    "description": "Captures a screenshot of the user's desktop.",
                    "parameters": {"type": "object", "properties": {}}
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "activate_window",
                    "description": "Brings an open window to the foreground by keyword in title.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "title_keyword": {"type": "string", "description": "Keyword matching window title"}
                        },
                        "required": ["title_keyword"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "get_security_alerts",
                    "description": "Retrieves recent security and system anomaly alerts.",
                    "parameters": {"type": "object", "properties": {}}
                }
            }
        ]

    @classmethod
    def execute(cls, tool_name: str, arguments: Dict[str, Any], confirmed: bool = False) -> Dict[str, Any]:
        """
        Validates permissions and dispatches tool execution.
        """
        allowed, req_conf, reason = PermissionManager.check_permission(tool_name, arguments, confirmed=confirmed)
        if not allowed:
            return {
                "success": False,
                "requires_confirmation": req_conf,
                "message": reason,
                "tool": tool_name,
                "arguments": arguments
            }

        try:
            if tool_name == "get_system_metrics":
                cpu = CPUMonitor.get_cpu_info()
                mem = MemoryMonitor.get_memory_info()
                disk = DiskMonitor.get_disk_info()
                net = NetworkMonitor.get_network_info()
                return {
                    "success": True,
                    "metrics": {
                        "cpu": cpu,
                        "memory": mem,
                        "disk": disk,
                        "network": net
                    }
                }

            elif tool_name == "get_running_processes":
                limit = int(arguments.get("limit", 20))
                return {
                    "success": True,
                    "processes": ProcessMonitor.get_processes(limit=limit),
                    "resource_hogs": ProcessMonitor.get_top_resource_hogs(count=5)
                }

            elif tool_name == "launch_application":
                app_name = arguments.get("app_name", "")
                return ApplicationManager.launch(app_name)

            elif tool_name == "close_application":
                app_name = arguments.get("app_name", "")
                return ApplicationManager.close_app(app_name, require_confirmation=True, confirmed=confirmed)

            elif tool_name == "list_directory":
                dir_path = arguments.get("dir_path")
                return FileService.list_directory(dir_path)

            elif tool_name == "search_files":
                base_dir = arguments.get("base_dir", "")
                query = arguments.get("query", "")
                ext = arguments.get("extension")
                return FileSearchService.search(base_dir, query=query, extension=ext)

            elif tool_name == "create_folder":
                target_dir = arguments.get("target_dir", "")
                folder_name = arguments.get("folder_name", "")
                return FileService.create_folder(target_dir, folder_name)

            elif tool_name == "read_file_content":
                file_path = arguments.get("file_path", "")
                return FileService.read_text_file(file_path)

            elif tool_name == "move_file":
                src = arguments.get("source_path", "")
                dest = arguments.get("destination_dir", "")
                return FileService.move_file(src, dest)

            elif tool_name == "delete_file_or_folder":
                target_path = arguments.get("target_path", "")
                return FileService.delete_item(target_path, confirmed=confirmed)

            elif tool_name == "find_duplicate_files":
                directory = arguments.get("directory", "")
                return DuplicateDetector.find_duplicates(directory)

            elif tool_name == "get_ml_prediction":
                target = arguments.get("target", "all").lower()
                cpu_info = CPUMonitor.get_cpu_info()
                mem_info = MemoryMonitor.get_memory_info()
                disk_info = DiskMonitor.get_disk_info()
                
                curr_cpu = cpu_info["overall_percent"]
                curr_ram = mem_info["ram"]["percent"]
                curr_disk = disk_info["summary"]["percent"]
                procs = len(ProcessMonitor.get_processes(limit=200))

                res = {}
                if target in ["cpu", "all"]:
                    cpu_pred = CPUPredictor()
                    res["cpu_prediction"] = cpu_pred.predict([curr_cpu, curr_cpu], curr_ram, procs)
                if target in ["memory", "all"]:
                    ram_pred = MemoryPredictor()
                    res["memory_prediction"] = ram_pred.predict([curr_ram, curr_ram], curr_cpu, procs)
                if target in ["workload", "all"]:
                    clf = WorkloadClassifier()
                    res["workload_classification"] = clf.classify(curr_cpu, curr_ram, procs, curr_disk)
                if target in ["anomaly", "all"]:
                    ano = MLAnomalyDetector()
                    res["anomaly_detection"] = ano.detect(curr_cpu, curr_ram, curr_disk, procs)

                return {"success": True, "predictions": res}

            elif tool_name == "take_screenshot":
                return AutomationService.take_screenshot()

            elif tool_name == "activate_window":
                kw = arguments.get("title_keyword", "")
                return WindowManager.activate_window(kw)

            elif tool_name == "get_security_alerts":
                return {"success": True, "alerts": AnomalyMonitor.get_all_alerts(limit=20)}

            else:
                return {"success": False, "message": f"Unknown tool: '{tool_name}'"}

        except Exception as e:
            return {"success": False, "message": f"Error executing tool '{tool_name}': {str(e)}"}

