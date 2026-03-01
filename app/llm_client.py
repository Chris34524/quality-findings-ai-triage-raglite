import os
import requests
from .utils import safe_json_loads

class LLMClient:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        self.ollama_base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

    def chat_json(self, system_prompt: str, user_prompt: str) -> dict:
        if self.provider != "ollama":
            raise ValueError("This MVP is configured for Ollama. Set LLM_PROVIDER=ollama.")
        payload = {
            "model": self.ollama_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "stream": False,
            "format": "json",
        }
        r = requests.post(f"{self.ollama_base}/api/chat", json=payload, timeout=180)
        r.raise_for_status()
        data = r.json()
        content = data["message"]["content"]
        return safe_json_loads(content)