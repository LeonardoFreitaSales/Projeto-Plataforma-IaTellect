"""Gera uma cópia SQLCipher consistente da instalação Windows protegida."""
import argparse
import re
import tempfile
from contextlib import closing
from pathlib import Path

from app.config import DB_FILE
from app.db import ENCRYPTED_INSTALL, KEY_ID_FILE, connect, sqlite3


def backup(destination):
    if not ENCRYPTED_INSTALL:
        raise RuntimeError("Este comando exige uma instalação já protegida com SQLCipher.")
    from app.credentials import read_windows_credential

    destination = destination.resolve()
    if destination.is_relative_to(DB_FILE.parent.parent):
        raise ValueError("Escolha uma pasta privada fora do repositório.")
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".iatellect-") as tmp:
        pronta = Path(tmp) / "copia"
        pronta.mkdir()
        _exportar(pronta, read_windows_credential)
        pronta.rename(destination)
    return destination / "banco.sqlcipher"


def _exportar(destination, read_windows_credential):
    key_id = KEY_ID_FILE.read_text(encoding="ascii").strip()
    with closing(connect()) as conn:
        key = read_windows_credential("IaTellect/SQLite/" + key_id)
        if not re.fullmatch(r"[a-f0-9]{64}", key):
            raise RuntimeError("Chave de backup indisponível.")
        key = "x'" + key + "'"
        partial = destination / "banco.sqlcipher"
        conn.execute("ATTACH DATABASE ? AS copia KEY ?", (str(partial), key))
        conn.execute("BEGIN")
        try:
            version = conn.execute("PRAGMA main.user_version").fetchone()[0]
            conn.execute("SELECT sqlcipher_export('copia')").fetchone()
            conn.execute(f"PRAGMA copia.user_version = {int(version)}")
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        conn.execute("DETACH DATABASE copia")
    with closing(sqlite3.connect(partial.as_uri() + "?mode=ro", uri=True)) as check:
        check.set_key(key.encode("ascii"))
        if (check.execute("PRAGMA cipher_integrity_check").fetchall()
                or check.execute("PRAGMA integrity_check").fetchall() != [("ok",)]
                or check.execute("PRAGMA foreign_key_check").fetchall()):
            raise RuntimeError("O backup não passou na verificação.")
    (destination / "banco.id").write_text(key_id + "\n", encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Nova subpasta de um diretório privado existente.")
    print("Backup verificado:", backup(parser.parse_args().destino))
