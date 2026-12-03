"""Regressões com arquivos fictícios, sem abrir o banco da instalação."""
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from verificar_pacote import verificar_zip


def zip_ficticio(itens):
    dados = io.BytesIO()
    with ZipFile(dados, "w") as arquivo:
        for nome, valor in itens.items():
            arquivo.writestr(nome, valor)
    return ZipFile(dados)


class Distribuicao(unittest.TestCase):
    arquivos = {"backend/server.py": "exemplo", "data/.gitkeep": ""}

    def test_codigo_versionado(self):
        with zip_ficticio(self.arquivos) as pacote, zip_ficticio(self.arquivos) as referencia:
            verificar_zip(pacote, referencia)

    def test_arquivo_extra_ou_conteudo_trocado(self):
        for mudanca in ({"outro.txt": "teste"}, {"backend/server.py": "alterou"}):
            with self.subTest(mudanca=mudanca), zip_ficticio(self.arquivos | mudanca) as pacote:
                with zip_ficticio(self.arquivos) as referencia, self.assertRaises(ValueError):
                    verificar_zip(pacote, referencia)

    def test_dados_privados_mesmo_se_versionados(self):
        for nome in ("data/banco.db", "data/.sqlcipher-id", ".env", ".git/config",
                     "backup.zip", "senha_admin_inicial.txt", "recuperacao-banco.txt"):
            itens = self.arquivos | {nome: "ficticio"}
            with self.subTest(nome=nome), zip_ficticio(itens) as pacote:
                with zip_ficticio(itens) as referencia, self.assertRaises(ValueError):
                    verificar_zip(pacote, referencia)


class ConfiguracaoDeTeste(unittest.TestCase):
    def test_rejeita_antes_de_conectar_inclusive_no_reset(self):
        real = BACKEND.parent / "data"
        codigo = """
import sys
def impedir_banco(evento, argumentos):
    if evento == 'sqlite3.connect':
        raise AssertionError('tentativa de abrir banco')
sys.addaudithook(impedir_banco)
from app.cli import main
main()
"""
        for caminho in ("", "relativo", str(real), str(real / "subdir"), str(real.parent)):
            with self.subTest(caminho=caminho):
                processo = subprocess.run(
                    [sys.executable, "-B", "-c", codigo, "--reset-admin"], cwd=BACKEND,
                    env=dict(os.environ, TEST_MODE="1", TEST_DATA_DIR=caminho, LIA_GROQ_ENABLED="0"),
                    stdin=subprocess.DEVNULL, capture_output=True, timeout=10)
                self.assertNotEqual(processo.returncode, 0)
                self.assertIn(b"ValueError", processo.stderr)
                self.assertNotIn(b"AssertionError", processo.stderr)

    def test_aceita_pasta_temporaria(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(
                [sys.executable, "-B", "-c",
                 "from pathlib import Path; import sys; from app.config import DATA_DIR; "
                 "assert DATA_DIR == Path(sys.argv[1]).resolve()", tmp], cwd=BACKEND,
                env=dict(os.environ, TEST_MODE="1", TEST_DATA_DIR=tmp, LIA_GROQ_ENABLED="0"),
                check=True, timeout=10)


if __name__ == "__main__":
    unittest.main()
