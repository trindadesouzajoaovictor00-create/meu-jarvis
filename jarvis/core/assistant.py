from datetime import datetime
from zoneinfo import ZoneInfo

from jarvis.core.local_model import generate_reply
from jarvis.memory.store import remember, recall


def respond(message: str) -> str:
    text = message.strip()
    normalized = text.casefold()

    if any(word in normalized for word in ("olá", "ola", "oi", "e aí", "eai", "bom dia", "boa tarde", "boa noite")):
        return "Olá! Sou o seu JARVIS. Estou pronto para ajudar."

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
            return "Certo. Guardei essa informação na memória deste projeto."

    if "o que você lembra" in normalized or "o que voce lembra" in normalized:
        facts = recall()
        if not facts:
            return "Ainda não tenho fatos salvos. Você pode dizer: 'Lembre que ...'."
        return "Estas são as informações que tenho guardadas:\n" + "\n".join(f"• {item}" for item in facts)

    if "ajuda" in normalized or "o que você faz" in normalized or "o que voce faz" in normalized:
        return (
            "Posso conversar por texto, informar data e hora e guardar informações. "
            "Quando um modelo local estiver disponível, também poderei responder perguntas mais abertas."
        )

    # Primeiro tenta usar a IA local. Se ela não estiver ligada, mantém o modo básico.
    answer = generate_reply(text)
    if answer:
        return answer

    return (
        "Recebi sua mensagem! Minha conversa inteligente ainda não está conectada. "
        "Quando o Ollama estiver instalado e com o modelo configurado, poderei responder "
        "perguntas abertas sem usar uma API externa."
    )
