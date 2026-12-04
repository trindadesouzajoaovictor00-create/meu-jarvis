from datetime import datetime
from zoneinfo import ZoneInfo

from jarvis.core.local_model import generate_reply
from jarvis.memory.store import remember, recall, history


def respond(message: str) -> str:
    text = message.strip()
    normalized = text.casefold()

    # Comandos determinísticos continuam funcionando sem depender do modelo.
    greetings = {"olá", "ola", "oi", "e aí", "eai", "bom dia", "boa tarde", "boa noite"}
    if normalized in greetings:
        return "Olá! Estou à disposição. O que vamos resolver hoje?"

    if "que horas" in normalized or "hora agora" in normalized:
        now = datetime.now(ZoneInfo("America/Sao_Paulo"))
        return f"Agora são {now:%H:%M}."

    if "que dia" in normalized or "qual a data" in normalized or "data de hoje" in normalized:
        today = datetime.now(ZoneInfo("America/Sao_Paulo"))
        return f"Hoje é {today:%d/%m/%Y}."

    if normalized.startswith(("lembre que ", "guarde que ", "memorize que ")):
        fact = text.split(" ", 2)[-1].strip()
        if fact:
            remember(fact)
            return "Entendido. Salvei essa informação na memória do JARVIS."

    if "o que você lembra" in normalized or "o que voce lembra" in normalized:
        facts = recall()
        if not facts:
            return "Ainda não tenho informações salvas. Você pode me dizer: 'Lembre que ...'."
        return "Estas são as informações que tenho guardadas:\n" + "\n".join(f"• {item}" for item in facts)

    if "ajuda" in normalized or "o que você faz" in normalized or "o que voce faz" in normalized:
        return (
            "Posso conversar usando meu modelo de IA local, informar data e hora e guardar "
            "informações importantes. Estou em desenvolvimento e, por enquanto, não executo "
            "ações no computador nem acesso seus arquivos sem uma integração específica."
        )

    # Envia ao modelo um trecho recente da conversa e as memórias salvas.
    answer = generate_reply(text, conversation=history(limit=10), memories=recall(limit=10))
    if answer:
        return answer

    return (
        "Não consegui alcançar o modelo local agora. Verifique se o Ollama está rodando "
        "no ambiente do JARVIS e tente novamente."
    )
