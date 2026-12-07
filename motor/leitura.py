import subprocess
from dataclasses import dataclass
from pathlib import Path


class ErroLeitura(Exception):
    pass


def listar_arquivos(pasta: Path) -> list[str]:
    # tem que ser a pasta de um clone
    if not (pasta / ".git").exists():
        raise ErroLeitura(f"Cópia local ausente ou inválida: {pasta}")

    r = subprocess.run(
        ["git", "ls-files", "-z"],
        capture_output=True, encoding="utf-8", cwd=pasta,
    )

    if r.returncode != 0:
        raise ErroLeitura(f"git ls-files falhou em {pasta}: {r.stderr.strip()}")

    # separa os nomes e tira os vazios
    caminhos = []
    for nome in r.stdout.split("\0"):
        if nome != "":
            caminhos.append(nome)
    return caminhos


def ler_arquivo(pasta: Path, caminho: str) -> str | None:
    # devolve None se for pra ignorar
    completo = pasta / caminho

    # link simbolico nao segue
    if completo.is_symlink():
        return None

    if not completo.is_file():
        return None

    try:
        dados = completo.read_bytes()
    except OSError:
        return None

    # binario
    if b"\0" in dados:
        return None

    # nao e utf-8
    try:
        return dados.decode("utf-8")
    except UnicodeDecodeError:
        return None


@dataclass
class Leitura:
    arquivos: list[tuple[str, str]]   # (caminho, texto)
    ignorados: int


def ler_repositorio(pasta: Path) -> Leitura:
    arquivos = []
    ignorados = 0

    for caminho in listar_arquivos(pasta):
        texto = ler_arquivo(pasta, caminho)

        if texto is None:
            ignorados += 1
        else:
            arquivos.append((caminho, texto))

    return Leitura(arquivos, ignorados)
