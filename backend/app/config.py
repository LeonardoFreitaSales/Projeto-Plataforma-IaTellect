"""Configuração da plataforma."""
import os
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

from .credentials import load_groq_key

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = ROOT.parent / "frontend"
TEST_MODE = os.environ.get("TEST_MODE") == "1"
DATA_DIR = ROOT.parent / "data"
if TEST_MODE:
    test_path = os.environ.get("TEST_DATA_DIR")
    if not test_path or not Path(test_path).is_absolute():
        raise ValueError("TEST_MODE exige TEST_DATA_DIR absoluto e separado dos dados reais.")
    test_dir = Path(test_path).resolve()
    real_data = DATA_DIR.resolve()
    if test_dir.is_relative_to(real_data) or real_data.is_relative_to(test_dir):
        raise ValueError("A pasta de teste deve estar separada dos dados reais.")
    DATA_DIR = test_dir
DB_FILE = DATA_DIR / "Banco de Dados SQLite.db"
SCHEMA_FILE = ROOT / "sql" / "schema.sql"
HOST = os.environ.get("HOST") or "127.0.0.1"
PORT = int(os.environ.get("PORT") or "3002")
COOKIE_SECURE = os.environ.get("COOKIE_SECURE", "").lower() in ("1", "true", "sim", "yes")
TRUST_PROXY = os.environ.get("TRUST_PROXY", "").lower() in ("1", "true", "sim", "yes")
TRUSTED_PROXY_IPS = {ip_address(ip.strip()) for ip in os.environ.get("TRUSTED_PROXY_IPS", "").split(",") if ip.strip()}
ALLOWED_ORIGINS = {o.strip().lower() for o in (os.environ.get("ALLOWED_ORIGINS") or "").split(",") if o.strip()}

for origin in ALLOWED_ORIGINS:
    parsed = urlsplit(origin)
    if (parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username is not None
            or origin != f"{parsed.scheme}://{parsed.netloc}"):
        raise ValueError("ALLOWED_ORIGINS exige origens completas, por exemplo https://painel.exemplo.br")

LIA_GROQ_ENABLED = not TEST_MODE and os.environ.get("LIA_GROQ_ENABLED") == "1" and bool(load_groq_key())
GROQ_MODEL = os.environ.get("GROQ_MODEL") or "openai/gpt-oss-20b"

COOKIE_NAME = "iatellect_sessao"
SESSION_DAYS = 7
PBKDF2_ITERATIONS = 310_000
MAX_BODY = 1_000_000
HISTORY_LIMIT = 500

STATUSES = ("proibido", "restricao", "permitido")
TYPES = ("prova", "trabalho", "atividade", "pesquisa", "outro")
MATRICULA_STATUS = ("pendente", "aprovada", "recusada")

MIME_TYPES = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg", ".webp": "image/webp", ".ico": "image/x-icon",
    ".woff2": "font/woff2",
}
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    ),
}
