from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
from email.parser import BytesParser
from email.policy import default
import json, mimetypes, re

from jarvis.core.assistant import respond
from jarvis.automation.browser import inspect_public_page
from jarvis.memory.store import init_db, history, save_message, remember, add_music, list_music, set_music_favorite

ROOT=Path(__file__).resolve().parent
WEB=ROOT/"jarvis"/"interface"/"index.html"
MUSIC_DIR=ROOT/"data"/"music"
ALLOWED_AUDIO={".mp3",".wav",".ogg",".m4a",".aac",".flac",".webm"}
ALLOWED_MOODS={"animado","tranquilo","romantico","foco"}
INITIAL_PROFILE=(
"Prefere ser tratado por 'senhor'.","Tem 16 anos.","Está no 1º ano do Ensino Médio.",
"Faz curso de Informática para Internet.",
"Tem interesse em tecnologia, programação, inteligência artificial, jogos, música, filmes, robótica e ciência.",
"Tem especial interesse em handebol e futebol.",
"Gosta de rock internacional, incluindo Back in Black e Sweet Child O' Mine, e de outros rocks dos Estados Unidos.",
"Gosta de rap de anime, especialmente Anirap, Neko e Markin.",
"Gosta de Tribalistas, Claudinho & Buchecha, música pop e músicas de sofrência.",
"Ama Ana Luiza Gomes Nogueira e prefere que o JARVIS se refira a ela como Senhorita Luzinha.",
"Seu maior objetivo é se tornar um grande engenheiro de software e ser feliz ao lado da Senhorita Luzinha.",
)

class Handler(BaseHTTPRequestHandler):
    def send_json(self,data,status=200):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body))); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/","/index.html"):
            body=WEB.read_bytes(); self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
        elif self.path=="/api/health": self.send_json({"status":"ok","assistant":"Meu JARVIS"})
        elif self.path=="/api/history": self.send_json({"messages":history()})
        elif self.path=="/api/music": self.send_json({"tracks":list_music()})
        elif self.path.startswith("/music/"):
            filename=unquote(self.path[len("/music/"):])
            if not filename or Path(filename).name!=filename or Path(filename).suffix.lower() not in ALLOWED_AUDIO:
                self.send_json({"error":"Arquivo inválido."},400); return
            target=MUSIC_DIR/filename
            if not target.is_file(): self.send_json({"error":"Música não encontrada."},404); return
            self.send_response(200); self.send_header("Content-Type",mimetypes.guess_type(filename)[0] or "application/octet-stream")
            self.send_header("Content-Length",str(target.stat().st_size)); self.send_header("Cache-Control","no-store")
            self.end_headers()
            with target.open("rb") as audio:
                while chunk:=audio.read(65536): self.wfile.write(chunk)
        else: self.send_json({"error":"Rota não encontrada."},404)

    def do_POST(self):
        if self.path=="/api/music/upload":
            try:
                size=int(self.headers.get("Content-Length","0"))
                if size<=0 or size>50*1024*1024: raise ValueError("Envio vazio ou maior que 50 MB.")
                body=self.rfile.read(size)
                raw=(f"Content-Type: {self.headers.get('Content-Type','')}\r\nMIME-Version: 1.0\r\n\r\n").encode()+body
                parsed=BytesParser(policy=default).parsebytes(raw)
                if not parsed.is_multipart(): self.send_json({"error":"Envio inválido."},400); return
                mood="tranquilo"; favorite=False; count=0; MUSIC_DIR.mkdir(parents=True,exist_ok=True)
                for part in parsed.iter_parts():
                    field=part.get_param("name",header="content-disposition"); filename=part.get_filename()
                    if field=="mood": mood=part.get_content().strip().lower()
                    elif field=="favorite": favorite=part.get_content().strip().lower() in ("1","true","on","yes")
                    elif field=="files" and filename:
                        original=Path(filename.replace("\\","/")).name; suffix=Path(original).suffix.lower()
                        if suffix not in ALLOWED_AUDIO: continue
                        stem=re.sub(r"[^A-Za-z0-9À-ÿ._ -]","",Path(original).stem).strip(" .") or "musica"
                        base=re.sub(r"[^A-Za-z0-9_-]","",stem.replace(" ","_"))[:55] or "musica"
                        stored=base+suffix; target=MUSIC_DIR/stored; n=2
                        while target.exists(): stored=f"{base}_{n}{suffix}"; target=MUSIC_DIR/stored; n+=1
                        data=part.get_payload(decode=True) or b""
                        if not data: continue
                        target.write_bytes(data)
                        add_music(stored,Path(original).stem,mood if mood in ALLOWED_MOODS else "tranquilo",favorite); count+=1
                self.send_json({"uploaded":count,"tracks":list_music()})
            except ValueError as e: self.send_json({"error":str(e)},400)
            except Exception: self.send_json({"error":"Não foi possível salvar as músicas."},500)
            return
        if self.path=="/api/music/favorite":
            try:
                size=int(self.headers.get("Content-Length","0"))
                if size>8000: raise ValueError()
                payload=json.loads(self.rfile.read(size) or b"{}"); filename=str(payload.get("filename",""))
                if Path(filename).name!=filename: self.send_json({"error":"Arquivo inválido."},400); return
                set_music_favorite(filename,bool(payload.get("favorite"))); self.send_json({"tracks":list_music()})
            except (ValueError,json.JSONDecodeError): self.send_json({"error":"Pedido inválido."},400)
            return
        if self.path=="/api/browser/open":
            try:
                size=int(self.headers.get("Content-Length","0"))
                if size<=0 or size>4000: self.send_json({"error":"Pedido inválido."},400); return
                payload=json.loads(self.rfile.read(size) or b"{}")
                url=str(payload.get("url","")).strip()
                if not url or len(url)>2000: self.send_json({"error":"Informe uma URL válida."},400); return
                result=inspect_public_page(url)
                self.send_json(result)
            except ValueError as e: self.send_json({"error":str(e)},400)
            except RuntimeError as e: self.send_json({"error":str(e)},503)
            except (json.JSONDecodeError,UnicodeDecodeError): self.send_json({"error":"Pedido inválido."},400)
            return
        if self.path!="/api/chat": self.send_json({"error":"Rota não encontrada."},404); return
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size>8000: self.send_json({"error":"Mensagem muito grande."},413); return
            payload=json.loads(self.rfile.read(size) or b"{}"); message=str(payload.get("message","")).strip()
            if not message: self.send_json({"error":"Digite uma mensagem."},400); return
            if len(message)>2000: self.send_json({"error":"Limite de 2.000 caracteres."},400); return
            reply=respond(message); save_message("user",message); save_message("assistant",reply); self.send_json({"reply":reply})
        except (ValueError,json.JSONDecodeError): self.send_json({"error":"Não consegui ler essa mensagem."},400)

    def log_message(self,fmt,*args): print("[JARVIS] "+(fmt%args))

if __name__=="__main__":
    init_db()
    for fact in INITIAL_PROFILE: remember(fact)
    MUSIC_DIR.mkdir(parents=True,exist_ok=True)
    server=ThreadingHTTPServer(("0.0.0.0",8000),Handler)
    print("Meu JARVIS disponível na porta 8000.")
    server.serve_forever()
