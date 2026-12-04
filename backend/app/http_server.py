from contextlib import nullcontext
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit
from app.config import ALLOWED_ORIGINS, COOKIE_SECURE, MAX_BODY, MIME_TYPES, FRONTEND_DIR, SECURITY_HEADERS
from app.context import Ctx
from app.db import DB_LOCK, connect
from app.routes import api
from app.utils import HTTPError


STATIC_FILES = {path: FRONTEND_DIR / "index.html" for path in ("/index.html", "/acesso.html")}
STATIC_FILES["/"] = FRONTEND_DIR / "apresentacao.html"
STATIC_FILES.update({"/" + nome: FRONTEND_DIR / nome for nome in ("privacidade.html", "termos.html")})
PUBLIC_DIRS = {"css", "js", "img"}


class PanelHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "PainelPoliticas"

    def log_message(self, format_string, *args):
        return

    def _dispatch(self):
        try:
            parsed = urlsplit(self.path)
            raw = self._read_raw()
            if parsed.path == "/api" or parsed.path.startswith("/api/"):
                self._handle_api(parsed, raw)
            else:
                self._static(parsed.path)
        except HTTPError as exc:
            self._send_json(exc.status, {"error": str(exc)})
        except Exception as exc:  # noqa: BLE001
            print(f"Erro interno do servidor ({type(exc).__name__}).", file=sys.stderr)
            self._send_json(500, {"error": "Erro interno do servidor."})

    do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _dispatch

    def _read_raw(self):
        try:
            length = int(self.headers.get("Content-Length") or "0")
        except ValueError:
            length = 0
        if length > MAX_BODY:
            self.close_connection = True
            raise HTTPError(413, "Corpo da requisição excede 1 MB.")
        return self.rfile.read(length) if length > 0 else b""

    def _check_origin(self):
        if self.command in ("GET", "HEAD"):
            return
        origins = self.headers.get_all("Origin") or []
        scheme = "https" if COOKIE_SECURE else "http"
        host = self.headers.get("Host", "").lower()
        allowed = ALLOWED_ORIGINS | {f"{scheme}://{host}"}
        if len(origins) != 1 or origins[0].lower() not in allowed:
            raise HTTPError(403, "Origem não permitida.")

    def _handle_api(self, parsed, raw):
        self._check_origin()
        rest = parsed.path[5:].strip("/")
        parts = [unquote(p) for p in rest.split("/")] if rest else []
        # A reformulação só lê a sessão; aguardar a API externa não deve bloquear o painel.
        somente_reformular = parts == ["lia", "reformular"] and self.command == "POST"
        with (nullcontext() if somente_reformular else DB_LOCK):
            conn = connect()
            try:
                ctx = Ctx(conn, self, self.command, parts, parsed.query, raw)
                status, body = api(ctx)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                conn.close()
        self._send_json(status, body, ctx.cookies)

    def _send_headers(self, status, content_type, length, extra=(), cache="no-store"):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", cache)
        self.send_header("Content-Length", str(length))
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)
        for cookie in extra:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()

    def _send_json(self, status, body, cookies=()):
        raw = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._send_headers(status, "application/json; charset=utf-8", len(raw), cookies)
        if self.command != "HEAD":
            self.wfile.write(raw)

    def _static(self, path):
        if self.command not in ("GET", "HEAD"):
            self._send_json(405, {"error": "Método não permitido."})
            return
        target = None
        if path in STATIC_FILES:
            target = STATIC_FILES[path]
        else:
            parts = unquote(path).split("/")
            if len(parts) == 3 and parts[1] in PUBLIC_DIRS:
                directory = FRONTEND_DIR / parts[1]
                candidate = (directory / parts[2]).resolve()
                if candidate.parent == directory.resolve() and candidate.suffix.lower() in MIME_TYPES:
                    target = candidate
        if target is None or not target.is_file():
            self._send_json(404, {"error": "Arquivo não encontrado."})
            return
        raw = target.read_bytes()
        self._send_headers(200, MIME_TYPES.get(target.suffix.lower(), "application/octet-stream"), len(raw), cache="no-cache")
        if self.command != "HEAD":
            self.wfile.write(raw)


class PanelServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
