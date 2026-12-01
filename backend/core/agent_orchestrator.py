import json
import datetime
from typing import Dict, Any, List, Optional
from backend.database import SessionLocal, ConversationHistory
from backend.core.groq_service import groq_service
from backend.core.prompt_manager import PromptManager
from backend.core.tool_registry import ToolRegistry
from backend.core.intent_handler import IntentHandler

class AgentOrchestrator:
    @classmethod
    def process_message(
        cls,
        user_text: str,
        session_id: str = "default",
        confirmed: bool = False,
        pending_tool: Optional[str] = None,
        pending_args: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Coordinates user message through Groq LLM reasoning with dual-mode fallback,
        tool calling, safety permission checks, and conversation persistence.
        """
        db = SessionLocal()
        try:
            # 1. Record incoming user message in SQLite
            user_entry = ConversationHistory(
                session_id=session_id,
                role="user",
                content=user_text,
                created_at=datetime.datetime.utcnow()
            )
            db.add(user_entry)
            db.commit()

            # 2. Check if this is an explicit confirmation of a previous pending tool
            if confirmed and pending_tool:
                tool_res = ToolRegistry.execute(pending_tool, pending_args or {}, confirmed=True)
                resp_content = f"Action '{pending_tool}' has been executed under your confirmation.\nResult: {tool_res.get('message', 'Completed')}"
                
                asst_entry = ConversationHistory(
                    session_id=session_id,
                    role="assistant",
                    content=resp_content,
                    created_at=datetime.datetime.utcnow()
                )
                db.add(asst_entry)
                db.commit()

                return {
                    "response": resp_content,
                    "tool_called": pending_tool,
                    "tool_result": tool_res,
                    "requires_confirmation": False
                }

            # 3. Check for Groq LLM availability
            if groq_service.is_configured():
                # Groq-powered reasoning path
                return cls._handle_with_groq(user_text, session_id, db)
            else:
                # Deterministic Intent Fallback path
                return cls._handle_with_deterministic_intent(user_text, session_id, db)

        finally:
            db.close()

    @classmethod
    def _handle_with_groq(cls, user_text: str, session_id: str, db) -> Dict[str, Any]:
        """Orchestrates multi-turn conversation with Groq tool-calling."""
        # Retrieve recent history (up to last 10 turns)
        history_records = db.query(ConversationHistory).filter(
            ConversationHistory.session_id == session_id
        ).order_by(ConversationHistory.created_at.asc()).all()[-10:]

        messages = [{"role": "system", "content": PromptManager.get_system_prompt()}]
        for r in history_records:
            messages.append({"role": r.role, "content": r.content})

        tools_schema = ToolRegistry.get_tool_definitions()

        # Call Groq
        groq_resp = groq_service.chat_completion(messages=messages, tools=tools_schema)

        if not groq_resp.get("success"):
            # Always try deterministic fallback first before showing any error
            fallback = IntentHandler.match_deterministic_intent(user_text)
            if fallback:
                return cls._execute_matched_tool(fallback["tool"], fallback["args"], session_id, db)

            # Only show Groq error if no deterministic match either
            err_msg = groq_resp.get("message", "Groq LLM unavailable")
            if "404" in err_msg or "does not exist" in err_msg:
                friendly = (
                    "NeuroOS is running in offline mode. The configured Groq model is unavailable — "
                    "please update your model in Settings. I can still execute direct commands like "
                    "'check CPU', 'show memory', 'launch Chrome', 'list processes', 'find files', or 'scan duplicates'."
                )
            else:
                friendly = (
                    f"Groq LLM temporarily unavailable: {err_msg[:100]}. "
                    "Running in offline mode — try direct commands like 'check CPU' or 'launch Chrome'."
                )
            asst_entry = ConversationHistory(
                session_id=session_id, role="assistant", content=friendly,
                created_at=datetime.datetime.utcnow()
            )
            db.add(asst_entry)
            db.commit()
            return {"response": friendly, "requires_confirmation": False}

        tool_calls = groq_resp.get("tool_calls")
        if tool_calls:
            first_tool = tool_calls[0]
            func_name = first_tool["function"]["name"]
            try:
                func_args = json.loads(first_tool["function"]["arguments"])
            except Exception:
                func_args = {}

            tool_res = ToolRegistry.execute(func_name, func_args, confirmed=False)

            if tool_res.get("requires_confirmation"):
                msg = f"Action '{func_name}' requires your confirmation before proceeding: {tool_res.get('message')}"
                return {
                    "response": msg,
                    "requires_confirmation": True,
                    "pending_tool": func_name,
                    "pending_args": func_args
                }

            # Send tool output back to Groq for natural response synthesis
            messages.append({
                "role": "assistant",
                "content": "",
                "tool_calls": [
                    {
                        "id": first_tool["id"],
                        "type": "function",
                        "function": {"name": func_name, "arguments": json.dumps(func_args)}
                    }
                ]
            })
            messages.append({
                "role": "tool",
                "tool_call_id": first_tool["id"],
                "content": json.dumps(tool_res)
            })

            synth_resp = groq_service.chat_completion(messages=messages, temperature=0.3)
            final_text = synth_resp.get("content") or f"Executed '{func_name}': {tool_res.get('message', 'Completed successfully.')}"

            asst_entry = ConversationHistory(
                session_id=session_id,
                role="assistant",
                content=final_text,
                tool_calls=[{"tool": func_name, "args": func_args, "result": tool_res}],
                created_at=datetime.datetime.utcnow()
            )
            db.add(asst_entry)
            db.commit()

            return {
                "response": final_text,
                "tool_called": func_name,
                "tool_result": tool_res,
                "requires_confirmation": False
            }
        else:
            final_text = groq_resp.get("content", "Understood. How may I assist you further?")
            asst_entry = ConversationHistory(
                session_id=session_id,
                role="assistant",
                content=final_text,
                created_at=datetime.datetime.utcnow()
            )
            db.add(asst_entry)
            db.commit()

            return {
                "response": final_text,
                "requires_confirmation": False
            }

    @classmethod
    def _handle_with_deterministic_intent(cls, user_text: str, session_id: str, db) -> Dict[str, Any]:
        """Handles user input using high-speed local intent rules when Groq API key is not yet set."""
        matched = IntentHandler.match_deterministic_intent(user_text)
        if matched:
            return cls._execute_matched_tool(matched["tool"], matched["args"], session_id, db)

        # Conversational fallback explaining status
        text_lower = user_text.lower()
        if any(k in text_lower for k in ["hello", "hi ", "hey", "how are you", "what can"]):
            response_text = (
                "NeuroOS Autonomous Core is online and operational. "
                "I'm ready to help you manage your computer. Try commands like:\n"
                "• 'Check my CPU and RAM' — real-time system metrics\n"
                "• 'Open Chrome' or 'Launch VS Code' — application control\n"
                "• 'List running processes' — process management\n"
                "• 'Find duplicate files' — intelligent file management\n"
                "• 'Predict my workload' — ML predictions\n\n"
                "For full natural-language AI reasoning, configure your Groq API key in Settings."
            )
        else:
            response_text = (
                "NeuroOS Core online (offline mode). I can run direct commands like 'check CPU', "
                "'show memory', 'launch Chrome', 'list processes', or 'search files'. "
                "For advanced AI reasoning, add your Groq API key in Settings."
            )
        asst_entry = ConversationHistory(
            session_id=session_id,
            role="assistant",
            content=response_text,
            created_at=datetime.datetime.utcnow()
        )
        db.add(asst_entry)
        db.commit()

        return {
            "response": response_text,
            "requires_confirmation": False
        }

    @classmethod
    def _execute_matched_tool(cls, tool_name: str, args: dict, session_id: str, db, note: str = "") -> Dict[str, Any]:
        tool_res = ToolRegistry.execute(tool_name, args, confirmed=False)
        if tool_res.get("requires_confirmation"):
            msg = f"Confirmation required: {tool_res.get('message')}"
            return {
                "response": msg,
                "requires_confirmation": True,
                "pending_tool": tool_name,
                "pending_args": args
            }

        # Format pleasant natural response
        msg = f"Task completed: {tool_name}."
        if tool_name == "get_system_metrics" and "metrics" in tool_res:
            m = tool_res["metrics"]
            msg = f"System telemetry: CPU is currently at {m['cpu']['overall_percent']}%, RAM utilization is {m['memory']['ram']['percent']}%, and Disk usage is {m['disk']['summary']['percent']}%."
        elif tool_name == "launch_application":
            msg = tool_res.get("message", "Application launched.")
        elif tool_name == "get_running_processes":
            procs = tool_res.get("processes", [])
            msg = f"Identified {len(procs)} active processes. Top CPU usage: {procs[0]['name'] if procs else 'None'}."
        elif tool_name == "search_files":
            msg = f"Found {tool_res.get('count', 0)} matching files."
        elif tool_name == "take_screenshot":
            msg = tool_res.get("message", "Screenshot captured.")
        elif tool_name == "get_ml_prediction":
            msg = "ML prediction engine processed current system parameters."

        if note:
            msg = f"{note}\n{msg}"

        asst_entry = ConversationHistory(
            session_id=session_id,
            role="assistant",
            content=msg,
            tool_calls=[{"tool": tool_name, "args": args, "result": tool_res}],
            created_at=datetime.datetime.utcnow()
        )
        db.add(asst_entry)
        db.commit()

        return {
            "response": msg,
            "tool_called": tool_name,
            "tool_result": tool_res,
            "requires_confirmation": False
        }

