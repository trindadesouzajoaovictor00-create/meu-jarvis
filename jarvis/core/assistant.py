from datetime import datetime
from zoneinfo import ZoneInfo

from jarvis.core.local_model import generate_reply
from jarvis.memory.store import remember, recall, history


def respond(message: str) -> str:
    text = message.strip()
    normalized = text.casefold()
    compact = " ".join(normalized.split())

    # Comandos determinísticos continuam funcionando sem depender do modelo.
    greetings = {"olá", "ola", "oi", "e aí", "eai", "bom dia", "boa tarde", "boa noite"}
    if compact in greetings:
        return "Boa tarde, senhor. Estou à disposição. O que vamos resolver?"

    if "que horas" in compact or "hora agora" in compact:
        now = datetime.now(ZoneInfo("America/Sao_Paulo"))
        return f"Agora são {now:%H:%M}, senhor."

    if "que dia" in compact or "qual a data" in compact or "data de hoje" in compact:
        today = datetime.now(ZoneInfo("America/Sao_Paulo"))
        return f"Hoje é {today:%d/%m/%Y}, senhor."

    memory_prefixes = ("lembre que ", "lembre-se que ", "guarde que ", "memorize que ", "anote que ")
    prefix = next((item for item in memory_prefixes if compact.startswith(item)), None)
    if prefix:
        fact = text[len(prefix):].strip()
        if fact:
            remember(fact)
            return "Muito bem, senhor. Registrei essa informação na minha memória."

    memory_questions = (
        "o que você lembra", "o que voce lembra",
        "o que você sabe sobre mim", "o que voce sabe sobre mim",
        "oq vc sabe sobre mim", "oq você sabe sobre mim",
        "o que sabe sobre mim", "quais informações você tem sobre mim",
        "quais informacoes voce tem sobre mim", "me conheça", "me conheca",
    )
    if any(phrase in compact for phrase in memory_questions):
        facts = recall(limit=50)
        if not facts:
            return "Ainda estou conhecendo o senhor. Pode me contar sobre seus gostos, rotina e objetivos."
        return "Até o momento, senhor, sei o seguinte sobre você:\n" + "\n".join(f"• {item}" for item in facts)

    if "ajuda" in compact or "o que você faz" in compact or "o que voce faz" in compact:
        return (
            "Posso conversar usando meu modelo de IA local, informar data e hora e guardar "
            "informações importantes. Ainda não executo ações no computador nem acesso "
            "seus arquivos sem uma integração específica, senhor."
        )

    # Seleciona uma abordagem especializada conforme a intenção do senhor.
    science_terms = ("explique", "ensine", "me ensine", "conceito", "como funciona",
                     "por que", "porquê", "física", "química", "matemática",
                     "astronomia", "ciência", "relatividade", "quântica", "robótica")
    code_terms = ("código", "programa", "programar", "python", "java", "javascript",
                  "html", "css", "debug", "erro no código", "função", "classe")
    project_terms = ("crie um projeto", "criar um projeto", "desenvolva um projeto",
                     "novo projeto", "construa um sistema", "arquitetura", "planeje um sistema")
    improvement_terms = ("melhore seu código", "melhore seu próprio código",
                         "se auto melhorar", "se automelhorar", "analise seu código",
                         "melhore a si mesmo", "atualize seu próprio sistema")

    if any(term in compact for term in improvement_terms):
        mode = "self_improvement"
    elif any(term in compact for term in project_terms):
        mode = "project"
    elif any(term in compact for term in code_terms):
        mode = "coding"
    elif any(term in compact for term in science_terms):
        mode = "science"
    else:
        mode = "general"

    answer = generate_reply(
        text,
        conversation=history(limit=4),
        memories=recall(limit=15),
        mode=mode,
    )
    if answer:
        return answer

    return (
        "Não consegui alcançar o modelo local agora, senhor. Verifique se o Ollama está "
        "rodando no ambiente do JARVIS e tente novamente."
    )
