"""Ponto de entrada da demonstração na Vercel."""
import os
import sys
import threading
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
os.environ["COOKIE_SECURE"] = "1"
os.environ["LIA_GROQ_ENABLED"] = "0"

from app.config import SCHEMA_FILE
from app.db import connect, ensure_admin
from app.http_server import PanelHandler

_lock = threading.Lock()
_ready = False


def initialize_demo():
    global _ready
    with _lock:
        if _ready:
            return
        if os.environ.get("VERCEL") != "1":
            raise RuntimeError("A demonstração exige o ambiente Vercel.")
        with closing(connect()) as conn:
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='users'").fetchone():
                conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
            ensure_admin(conn)
            conn.commit()
        _ready = True


class handler(PanelHandler):
    def _handle_api(self, parsed, raw):
        initialize_demo()
        return super()._handle_api(parsed, raw)
