"""Conexão com o modelo de linguagem local servido pelo Ollama.

Não usa chaves de API nem serviços externos. O JARVIS continua com comandos básicos
quando o Ollama não está disponível.
"""
import json
import os
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen

OLLAMA_URL = os.getenv("JARVIS_OLLAMA_URL", "http://127.0.0.1:11434")
MODEL_NAME = os.getenv("JARVIS_MODEL", "qwen2.5:0.5b")


def generate_reply(
    message: str,
    conversation: list[dict] | None = None,
    memories: list[str] | None = None,
) -> str | None:
    """Gera uma resposta contextualizada; retorna None se o Ollama falhar."""
    memory_text = "\n".join(f"- {item}" for item in (memories or []))
    system_prompt = (
        "Você é JARVIS, um assistente pessoal de IA inspirado em um mordomo tecnológico: "
        "educado, atento, calmo, inteligente, objetivo e discretamente bem-humorado. "
        "Fale sempre em português natural do Brasil. Trate a pessoa com respeito e não "
        "use frases artificiais sobre 'assistente comunitário'.\n"
        "Seja conversacional: considere o contexto recente, responda diretamente e faça "
        "uma pergunta curta apenas quando faltar informação essencial. Explique assuntos "
        "complexos em etapas simples. Não invente fatos, capacidades, acesso à localização, "
        "arquivos ou dispositivos. Nunca afirme que executou uma ação externa; peça autorização "
        "antes de qualquer ação que possa alterar dados ou configurações. Se não souber, admita.\n"
        "Você está rodando como modelo local dentro do ambiente de desenvolvimento do projeto. "
        "Não diga que está instalado localmente no Chromebook.\n"
        "Memórias confirmadas do usuário (use somente quando forem relevantes):\n"
        + (memory_text if memory_text else "- Nenhuma memória registrada.")
    )

    messages = [{"role": "system", "content": system_prompt}]
    for item in (conversation or [])[-10:]:
        role = item.get("role")
        content = str(item.get("content", "")).strip()
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content[:2000]})
    messages.append({"role": "user", "content": message})

    payload = {
        "model": MODEL_NAME,
        "stream": False,
        "messages": messages,
        "options": {
            "temperature": 0.65,
            "num_ctx": 2048,
            "num_predict": 350,
            "repeat_penalty": 1.1,
        },
    }
    request = Request(
        OLLAMA_URL.rstrip("/") + "/api/chat",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=60) as response:
            result = json.loads(response.read().decode("utf-8"))
        answer = result.get("message", {}).get("content", "").strip()
        return answer or None
    except (URLError, HTTPError, TimeoutError, ValueError, OSError):
        return None
