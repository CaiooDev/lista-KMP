import subprocess
from pathlib import Path

import pytest


def _git(pasta: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=pasta, check=True, capture_output=True)


@pytest.fixture
def criar_repo(tmp_path):
    # cria um repo git de teste (str = utf-8, bytes = cru)
    def criar(nome: str, arquivos: dict, nao_versionados: dict | None = None,
              base: Path | None = None) -> Path:
        pasta = (base or tmp_path) / nome
        pasta.mkdir(parents=True)
        _git(pasta, "init", "-q")
        for caminho, conteudo in {**arquivos, **(nao_versionados or {})}.items():
            destino = pasta / caminho
            destino.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(conteudo, bytes):
                destino.write_bytes(conteudo)
            else:
                destino.write_bytes(conteudo.encode("utf-8"))
        if arquivos:
            _git(pasta, "add", "--", *arquivos)
        return pasta

    return criar
