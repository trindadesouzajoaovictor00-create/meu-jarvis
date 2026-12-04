from datetime import datetime
from zoneinfo import ZoneInfo

from jarvis.memory.store import remember, recall

def respond(message: str) -> str:
    text = message.strip()
    normalized = text.casefold()

    if any(word in normalized for word in ("olá", "ola", "oi", "e aí", "eai", "bom dia", "boa tarde", "boa noite")):
        return "Olá! Sou o seu JARVIS. Ainda estou na minha primeira versão, mas já consigo conversar e guardar algumas informações."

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
        return "Por enquanto posso conversar por texto, informar data e hora e guardar informações simples. A próxima etapa será conectar um modelo de IA que rode sem API externa."

    return "Entendi. Minha base já está funcionando, mas ainda não conectamos um modelo de linguagem local. Por enquanto, posso responder a comandos simples e guardar informações. Isso será ampliado nas próximas etapas."
