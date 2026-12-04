"""Conexão, inicialização e migrações do banco de dados."""
import getpass
import os
import sys
import re
import sqlite3
import threading

from .config import DATA_DIR, DB_FILE, SCHEMA_FILE
from .security import hash_password
from .utils import key_of, new_id, norm_name, now_iso

KEY_ID_FILE = DATA_DIR / ".sqlcipher-id"
ENCRYPTED_INSTALL = KEY_ID_FILE.is_file()
if ENCRYPTED_INSTALL:
    from sqlcipher3 import dbapi2 as sqlite3
    from .credentials import read_windows_credential

DB_LOCK = threading.Lock()


def connect():
    if os.environ.get("VERCEL") == "1":
        from .turso_db import Connection
        return Connection(os.environ.get("TURSO_DATABASE_URL", ""), os.environ.get("TURSO_AUTH_TOKEN", ""))

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if DATA_DIR.is_symlink() or (hasattr(DATA_DIR, "is_junction") and DATA_DIR.is_junction()):
        raise RuntimeError("A pasta data desta versão não pode ser um atalho para outro local.")
    if DB_FILE.is_symlink():
        raise RuntimeError("O banco desta versão não pode ser um atalho para outro arquivo.")
    key = None
    if ENCRYPTED_INSTALL:
        key_id = KEY_ID_FILE.read_text(encoding="ascii").strip()
        if not re.fullmatch(r"[0-9a-f]{32}", key_id) or not DB_FILE.is_file():
            raise RuntimeError("Instalação criptografada incompleta. Consulte o guia de recuperação.")
        key = read_windows_credential("IaTellect/SQLite/" + key_id)
        if not re.fullmatch(r"[0-9a-f]{64}", key):
            raise RuntimeError("Chave do banco indisponível no cofre do Windows.")
    conn = sqlite3.connect(DB_FILE, timeout=10)
    if key:
        try:
            conn.set_key(("x'" + key + "'").encode("ascii"))
            conn.execute("SELECT count(*) FROM sqlite_master").fetchone()
        except Exception:
            conn.close()
            raise
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _columns(conn, table):
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}


def _add_column(conn, table, column, definition):
    if column not in _columns(conn, table):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def init_database(create_admin=True):
    """Cria/atualiza as tabelas (inclusive bancos v2) e garante o admin inicial."""
    conn = connect()
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        # Migracao de bancos criados pela v2
        _add_column(conn, "disciplines", "ownerId", "TEXT REFERENCES users(id) ON DELETE SET NULL")
        for column in ("authorId", "authorName", "authorRole", "changes", "scopeDisciplineId"):
            _add_column(conn, "history", column, "TEXT")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_disciplines_owner ON disciplines(ownerId)")
        conn.execute("PRAGMA user_version = 3")
        conn.commit()
        if create_admin:
            ensure_admin(conn)
            conn.commit()
        conn.execute("DELETE FROM sessions WHERE userId IN (SELECT id FROM users WHERE passwordHash IS NULL OR passwordHash = '')")
        conn.execute("DELETE FROM sessions WHERE expiresAt < ?", (now_iso(),))
        conn.commit()
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    finally:
        conn.close()


def ensure_admin(conn):
    if conn.execute("SELECT 1 FROM users WHERE role = 'admin' LIMIT 1").fetchone():
        return
    name = norm_name(os.environ.get("ADMIN_NAME") or "admin")
    password = os.environ.get("ADMIN_PASSWORD") or ""
    if not password:
        if not sys.stdin.isatty():
            raise ValueError("No primeiro acesso, use um terminal interativo para definir a senha do administrador.")
        password = getpass.getpass("Senha inicial do administrador (mínimo 8 caracteres): ")
        if password != getpass.getpass("Confirme a senha: "):
            raise ValueError("As senhas não conferem.")
    if len(password) < 8:
        raise ValueError("ADMIN_PASSWORD deve ter pelo menos 8 caracteres.")
    stamp = now_iso()
    conn.execute(
        "INSERT INTO users (id, name, nameKey, role, passwordHash, createdAt, updatedAt) VALUES (?,?,?,?,?,?,?)",
        (new_id(), name, key_of(name), "admin", hash_password(password), stamp, stamp),
    )
    print("Administrador criado.", flush=True)


def reset_admin_password():
    init_database(create_admin=True)
    conn = connect()
    try:
        admin = conn.execute("SELECT id, name FROM users WHERE role = 'admin' ORDER BY createdAt LIMIT 1").fetchone()
        first = getpass.getpass(f"Nova senha para '{admin['name']}' (minimo 8 caracteres): ")
        if first != getpass.getpass("Repita a senha: "):
            print("As senhas nao conferem.")
            return 1
        if len(first) < 8:
            print("A senha deve ter pelo menos 8 caracteres.")
            return 1
        conn.execute("UPDATE users SET passwordHash = ?, updatedAt = ? WHERE id = ?", (hash_password(first), now_iso(), admin["id"]))
        conn.execute("DELETE FROM sessions WHERE userId = ?", (admin["id"],))
        conn.commit()
        print("Senha redefinida.")
        return 0
    finally:
        conn.close()
