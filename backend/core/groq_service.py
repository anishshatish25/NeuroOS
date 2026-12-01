import os
from typing import List, Dict, Any, Optional
from backend.config import settings

class GroqService:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY", "")
        self.model = settings.GROQ_MODEL or os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
        self.client = None
        self._init_client()

    def _init_client(self):
        if self.api_key:
            try:
                from groq import Groq
                self.client = Groq(api_key=self.api_key)
            except Exception as e:
                print(f"Error initializing Groq client: {e}")
                self.client = None
        else:
            self.client = None

    def is_configured(self) -> bool:
        return bool(self.api_key and self.client is not None)

    def set_api_key(self, api_key: str, model: Optional[str] = None):
        """Dynamically updates the Groq API key and model."""
        self.api_key = api_key.strip()
        if model:
            self.model = model.strip()
        self._init_client()

    def chat_completion(
        self,
        messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
        temperature: float = 0.2,
        max_tokens: int = 1024
    ) -> Dict[str, Any]:
        """Calls Groq chat completion API with optional tool/function calling."""
        if not self.is_configured():
            return {
                "success": False,
                "error": "GROQ_API_KEY_NOT_CONFIGURED",
                "message": "Groq API key is not configured. Please add your API key in Settings."
            }

        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            if tools:
                kwargs["tools"] = tools
                kwargs["tool_choice"] = "auto"

            response = self.client.chat.completions.create(**kwargs)
            choice = response.choices[0]
            message = choice.message

            tool_calls_data = []
            if message.tool_calls:
                for tc in message.tool_calls:
                    tool_calls_data.append({
                        "id": tc.id,
                        "type": tc.type,
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments
                        }
                    })

            return {
                "success": True,
                "content": message.content or "",
                "tool_calls": tool_calls_data if tool_calls_data else None,
                "finish_reason": choice.finish_reason,
                "model": response.model
            }
        except Exception as e:
            err_str = str(e)
            return {
                "success": False,
                "error": "GROQ_API_CALL_ERROR",
                "message": f"Groq API Error: {err_str}"
            }

groq_service = GroqService()

