"""Confere um ZIP de distribuição contra o git archive de um commit confiável."""
import argparse
import hashlib
import io
import stat
import subprocess
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]


def verificar_zip(pacote, referencia):
    esperados = {item.filename: item for item in referencia.infolist()}
    itens = pacote.infolist()
    if len(itens) != len(esperados) or {i.filename for i in itens} != esperados.keys():
        raise ValueError("Inventário diferente do commit de referência.")

    for item in itens:
        partes = item.filename.rstrip("/").casefold().split("/")
        nome = partes[-1]
        proibido = (
            any(p in {".git", "node_modules", "__pycache__", "secrets", "secret"} for p in partes)
            or ("data" in partes and item.filename not in {"data/", "data/.gitkeep"})
            or (nome.startswith(".env") and nome != ".env.example")
            or nome.startswith(("senha_admin_inicial", "recuperacao-banco", "recuperacao-arquivos"))
            or nome.endswith((".db", ".sqlite", ".sqlite3", ".sqlcipher", ".key", ".pem", ".pfx",
                              ".p12", ".zip", ".7z", ".gpg", ".dpapi", "-wal", "-shm", "-journal"))
            or nome == ".sqlcipher-id"
        )
        if proibido or stat.S_ISLNK(item.external_attr >> 16):
            raise ValueError("O pacote contém um arquivo restrito ou link simbólico.")
        original = esperados[item.filename]
        if item.file_size != original.file_size:
            raise ValueError("Tamanho diferente do conteúdo versionado.")
        with pacote.open(item) as entrada, referencia.open(original) as fonte:
            if hashlib.file_digest(entrada, "sha256").digest() != hashlib.file_digest(fonte, "sha256").digest():
                raise ValueError("Conteúdo diferente do commit de referência.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("--commit", default="HEAD")
    args = parser.parse_args()
    commit = subprocess.check_output(
        ["git", "rev-parse", "--verify", "--end-of-options", args.commit + "^{commit}"],
        cwd=ROOT, text=True).strip()
    modelo = subprocess.check_output(["git", "archive", "--format=zip", commit], cwd=ROOT)
    try:
        with ZipFile(args.zip) as pacote, ZipFile(io.BytesIO(modelo)) as referencia:
            verificar_zip(pacote, referencia)
    except (ValueError, BadZipFile, RuntimeError, OSError) as exc:
        parser.exit(1, f"Pacote reprovado: {exc}\n")
    print(f"Pacote conferido com o commit {commit[:12]}.")


if __name__ == "__main__":
    main()
