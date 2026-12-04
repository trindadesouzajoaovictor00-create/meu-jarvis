# Meu JARVIS

Minha inteligência artificial pessoal, desenvolvida do zero.

## Estado atual

- Interface de conversa no navegador.
- Memória persistente em SQLite.
- Respostas básicas para saudação, data, hora e memória.
- Contexto recente e memórias relevantes enviados ao modelo.
- Conector para um modelo de linguagem local via [Ollama](https://ollama.com/).
- Sem necessidade de chave de API externa.

## Ativar o modelo local

O conector usa por padrão o modelo `qwen2.5:1.5b` e espera que o Ollama esteja rodando no mesmo ambiente em que o servidor do JARVIS está executando.

1. Instale e inicie o Ollama nesse ambiente.
2. Baixe o modelo:

   ```bash
   ollama pull qwen2.5:1.5b
   ```

3. Inicie o JARVIS normalmente:

   ```bash
   python3 app.py
   ```

Para escolher outro modelo, defina `JARVIS_MODEL`. Para usar outro endereço do Ollama, defina `JARVIS_OLLAMA_URL`.

Exemplo:

```bash
JARVIS_MODEL=qwen2.5:1.5b python3 app.py
```

Se o Ollama não estiver disponível, o JARVIS continua funcionando no modo básico.

> **Importante:** quando o projeto roda no GitHub Codespaces, ele está sendo executado em um computador na nuvem. Isso serve para desenvolver e testar, mas não significa que o modelo esteja rodando offline no Chromebook. A execução totalmente local no Chromebook será uma etapa separada e depende das permissões da instituição e dos limites de hardware.
