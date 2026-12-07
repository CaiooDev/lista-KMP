import json
import os
import shutil
import stat
import subprocess
from pathlib import Path


class UrlInvalida(ValueError):
    pass
GITHUB = "https://github.com/"


def extrair_id(url: str) -> str:
    #limpa o url
    url = url.strip()
    url = url.rstrip("/")
    url = url.removesuffix(".git")

    # Conferir o GitHub.
    if not url.startswith(GITHUB):
        raise UrlInvalida(f"Não é uma URL do GitHub: {url}")

    # 3. Ficar só com o que vem depois do endereço ("dono/nome").
    resto = url.removeprefix(GITHUB)

    # 4. Quebrar em pedaços pela barra.
    partes = resto.split("/")

    # 5. Precisa ter exatamente 2 pedaços, e nenhum vazio.
    if len(partes) != 2 or partes[0] == "" or partes[1] == "":
        raise UrlInvalida(f"URL deve ter o formato {GITHUB}dono/nome: {url}")

    # 6. Devolver "dono/nome".
    dono = partes[0]
    nome = partes[1]
    return f"{dono}/{nome}"

DADOS = Path(__file__).resolve().parent.parent / "dados"
REPOS = DADOS / "repos"
CADASTRO = DADOS / "cadastro.json"


class ErroClone(Exception):
    pass


def _apagar_forcado(funcao, caminho, _erro):
    # Tira o "somente leitura" (o git usa no Windows) e tenta apagar de novo.
    os.chmod(caminho, stat.S_IWRITE)
    funcao(caminho)


def clonar(id_repo: str) -> str:
    # Clona o repositório e devolve o hash do commit baixado.
    url = GITHUB + id_repo
    pasta = REPOS / id_repo

    # Se a pasta já existe, não clona nem apaga nada: ela não é desta chamada.
    if pasta.exists():
        raise ErroClone(f"A pasta de {id_repo} já existe: {pasta}")

    # Rodar: git clone
    r = subprocess.run(
        ["git", "clone", "--depth", "1", url, str(pasta)],
        capture_output=True, text=True,
    )

    # Se falhar: apagar o que sobrou e avisar com a mensagem do git.
    if r.returncode != 0:
        if pasta.exists():
            shutil.rmtree(pasta, onexc=_apagar_forcado)
        raise ErroClone(f"Falha ao clonar {id_repo}: {r.stderr.strip()}")

    # acha o commit
    r = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        capture_output=True, text=True, cwd=pasta,
    )
    return r.stdout.strip()

class ErroCadastro(Exception):
    pass


def carregar_cadastro() -> list[dict]:
    # Se o arquivo não existe, não há nada cadastrado.
    if not CADASTRO.exists():
        return []

    # Ler o texto e converter para lista.
    #    Se o JSON estiver quebrado avisar
    texto = CADASTRO.read_text(encoding="utf-8")
    try:
        return json.loads(texto)
    except json.JSONDecodeError as e:
        raise ErroCadastro(f"Cadastro corrompido em {CADASTRO}: {e}")


def salvar_cadastro(repos: list[dict]) -> None:
    # Garantir que a pasta dados/ existe.
    DADOS.mkdir(parents=True, exist_ok=True)

    # Converter a lista em texto.
    texto = json.dumps(repos, indent=2, ensure_ascii=False)

    # Gravar no temporário e depois trocar pelo original.
    tmp = CADASTRO.with_suffix(".json.tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, CADASTRO)

class RepoJaCadastrado(Exception):
    pass


def adicionar(url: str) -> dict:
    id_repo = extrair_id(url)

    repos = carregar_cadastro()

    for repo in repos:
        if repo["id"] == id_repo:
            raise RepoJaCadastrado(f"{id_repo} já está cadastrado.")

    # Clonar
    commit = clonar(id_repo)

    # 5. Montar o registro do repositório.
    novo = {
        "id": id_repo,
        "url": GITHUB + id_repo,
        "commit": commit,
    }

    # 6. Acrescentar na lista e salvar.
    repos.append(novo)
    salvar_cadastro(repos)
    return novo


def listar() -> list[dict]:
    return carregar_cadastro()