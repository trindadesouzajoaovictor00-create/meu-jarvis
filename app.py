from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json

from jarvis.core.assistant import respond
from jarvis.memory.store import init_db, history, save_message, remember

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "jarvis" / "interface" / "index.html"

# Informações que o usuário compartilhou e autorizou usar no perfil pessoal.
INITIAL_PROFILE = (
    "Prefere ser tratado por 'senhor'.",
    "Tem 16 anos.",
    "Está no 1º ano do Ensino Médio.",
    "Faz curso de Informática para Internet.",
    "Tem interesse em tecnologia, programação, inteligência artificial, jogos, música, filmes, robótica e ciência.",
    "Tem especial interesse em handebol e futebol.",
    "Ama Ana Luiza Gomes Nogueira e prefere que o JARVIS se refira a ela como Senhorita Luzinha.",
    "Seu maior objetivo é se tornar um grande engenheiro de software e ser feliz ao lado da Senhorita Luzinha.",
)


class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = WEB.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/health":
            self.send_json({"status": "ok", "assistant": "Meu JARVIS"})
        elif self.path == "/api/history":
            self.send_json({"messages": history()})
        else:
            self.send_json({"error": "Rota não encontrada."}, 404)

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_json({"error": "Rota não encontrada."}, 404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 8000:
                self.send_json({"error": "Mensagem muito grande."}, 413)
                return
            payload = json.loads(self.rfile.read(size) or b"{}")
            message = str(payload.get("message", "")).strip()
            if not message:
                self.send_json({"error": "Digite uma mensagem."}, 400)
                return
            if len(message) > 2000:
                self.send_json({"error": "Limite de 2.000 caracteres."}, 400)
                return
            reply = respond(message)
            save_message("user", message)
            save_message("assistant", reply)
            self.send_json({"reply": reply})
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Não consegui ler essa mensagem."}, 400)

    def log_message(self, fmt, *args):
        print("[JARVIS] " + (fmt % args))


if __name__ == "__main__":
    init_db()
    for fact in INITIAL_PROFILE:
        remember(fact)
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print("Meu JARVIS disponível na porta 8000.")
    server.serve_forever()
