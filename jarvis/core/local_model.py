"""Conexão opcional com um modelo local servido pelo Ollama.

O JARVIS continua funcionando sem o Ollama: nesse caso, usa as respostas básicas.
Nenhuma chave de API é necessária.
"""
import json
import os
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen

OLLAMA_URL = os.getenv("JARVIS_OLLAMA_URL", "http://127.0.0.1:11434")
MODEL_NAME = os.getenv("JARVIS_MODEL", "qwen2.5:0.5b")


def generate_reply(message: str) -> str | None:
    """Retorna uma resposta do Ollama ou None se o serviço não estiver disponível."""
    url = OLLAMA_URL.rstrip("/") + "/api/chat"
    payload = {
        "model": MODEL_NAME,
        "stream": False,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Você é o JARVIS, um assistente pessoal prestativo. "
                    "Responda em português do Brasil, com clareza e naturalidade. "
                    "Não invente informações nem diga que realizou ações que não realizou. "
                    "Se não souber algo, seja transparente."
                ),
            },
            {"role": "user", "content": message},
        ],
        "options": {"temperature": 0.7, "num_ctx": 1024, "num_predict": 300},
    }
    request = Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=20) as response:
            result = json.loads(response.read().decode("utf-8"))
        answer = result.get("message", {}).get("content", "").strip()
        return answer or None
    except (URLError, HTTPError, TimeoutError, ValueError, OSError):
        return None
