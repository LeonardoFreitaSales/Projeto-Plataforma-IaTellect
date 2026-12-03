"""Valida o backup com SQLCipher real e uma credencial fictícia em memória."""
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from unittest.mock import patch

from sqlcipher3 import dbapi2 as cipher

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class BackupProtegido(unittest.TestCase):
    def test_restauracao_isolada(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            dados = raiz / "instalacao" / "data"
            dados.mkdir(parents=True)
            identificador = secrets.token_hex(16)
            chave = secrets.token_hex(32)
            (dados / ".sqlcipher-id").write_text(identificador, encoding="ascii")
            with patch.dict(os.environ, TEST_MODE="1", TEST_DATA_DIR=str(dados), LIA_GROQ_ENABLED="0"):
                # A configuração é carregada no processo exclusivo deste teste.
                from app import credentials, db
                import backup_banco

                self.assertEqual(db.DATA_DIR, dados.resolve())
                with closing(cipher.connect(db.DB_FILE)) as origem:
                    origem.set_key(("x'" + chave + "'").encode("ascii"))
                    origem.execute("CREATE TABLE exemplo (valor TEXT)")
                    origem.execute("INSERT INTO exemplo VALUES ('ficticio')")
                    origem.commit()

                def credencial(alvo):
                    self.assertEqual(alvo, "IaTellect/SQLite/" + identificador)
                    return chave

                with patch.object(credentials, "read_windows_credential", credencial), patch.object(
                    db, "read_windows_credential", credencial
                ):
                    pasta = raiz / "backup"
                    with patch.object(Path, "write_text", side_effect=OSError("falha fictícia no marcador")):
                        with self.assertRaises(OSError):
                            backup_banco.backup(pasta)
                    self.assertFalse(pasta.exists())
                    self.assertEqual(list(raiz.glob(".iatellect-*")), [])
                    arquivo = backup_banco.backup(pasta)
                    with self.assertRaises(FileExistsError):
                        backup_banco.backup(pasta)

                    destino = raiz / "restaurado"
                    destino.mkdir()
                    banco = destino / db.DB_FILE.name
                    marcador = destino / ".sqlcipher-id"
                    shutil.copyfile(arquivo, banco)
                    shutil.copyfile(pasta / "banco.id", marcador)
                    with patch.multiple(db, DATA_DIR=destino, DB_FILE=banco, KEY_ID_FILE=marcador):
                        with closing(db.connect()) as copia:
                            self.assertEqual(copia.execute("SELECT valor FROM exemplo").fetchone()[0], "ficticio")
                            self.assertEqual(copia.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                    with closing(sqlite3.connect(banco.as_uri() + "?mode=ro", uri=True)) as sem_chave:
                        with self.assertRaises(sqlite3.DatabaseError):
                            sem_chave.execute("SELECT valor FROM exemplo").fetchall()


if __name__ == "__main__":
    unittest.main()
