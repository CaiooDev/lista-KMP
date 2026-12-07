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

    # tem que ser do github
    if not url.startswith(GITHUB):
        raise UrlInvalida(f"Não é uma URL do GitHub: {url}")

    # fica so dono/nome
    resto = url.removeprefix(GITHUB)

    partes = resto.split("/")

    # precisa ter dono e nome
    if len(partes) != 2 or partes[0] == "" or partes[1] == "":
        raise UrlInvalida(f"URL deve ter o formato {GITHUB}dono/nome: {url}")

    dono = partes[0]
    nome = partes[1]
    return f"{dono}/{nome}"


DADOS = Path(__file__).resolve().parent.parent / "dados"
REPOS = DADOS / "repos"
CADASTRO = DADOS / "cadastro.json"


class ErroClone(Exception):
    pass


def _apagar_forcado(funcao, caminho, _erro):
    # no windows o git deixa arquivo somente leitura
    os.chmod(caminho, stat.S_IWRITE)
    funcao(caminho)


def _git(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    # roda o git sem pedir senha
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GCM_INTERACTIVE="never")
    try:
        return subprocess.run(
            ["git", *args], capture_output=True, encoding="utf-8",
            errors="replace", cwd=cwd, env=env,
        )
    except FileNotFoundError:
        raise ErroClone("O git não foi encontrado. Instale o git e tente de novo.")


def _remover_se_vazia(pasta: Path) -> None:
    try:
        pasta.rmdir()
    except OSError:
        pass


def clonar(id_repo: str) -> str:
    # clona e devolve o commit
    url = GITHUB + id_repo
    pasta = REPOS / id_repo

    # pasta ja existe, nao mexe nela
    if pasta.exists():
        raise ErroClone(
            f"A pasta de {id_repo} já existe ({pasta}), mas o repositório não "
            f"está no cadastro. Apague a pasta e tente de novo."
        )

    pasta.parent.mkdir(parents=True, exist_ok=True)
    r = _git(["clone", "--depth", "1", url, str(pasta)])

    # deu erro, apaga o que sobrou
    if r.returncode != 0:
        if pasta.exists():
            shutil.rmtree(pasta, onexc=_apagar_forcado)
        _remover_se_vazia(pasta.parent)
        raise ErroClone(f"Falha ao clonar {id_repo}: {r.stderr.strip()}")

    # acha o commit
    r = _git(["rev-parse", "HEAD"], cwd=pasta)
    if r.returncode != 0:
        shutil.rmtree(pasta, onexc=_apagar_forcado)
        raise ErroClone(f"Clone de {id_repo} sem commit legível: {r.stderr.strip()}")
    return r.stdout.strip()


class ErroCadastro(Exception):
    pass


def carregar_cadastro() -> list[dict]:
    # sem arquivo = cadastro vazio
    if not CADASTRO.exists():
        return []

    # json quebrado da erro
    texto = CADASTRO.read_text(encoding="utf-8")
    try:
        return json.loads(texto)
    except json.JSONDecodeError as e:
        raise ErroCadastro(f"Cadastro corrompido em {CADASTRO}: {e}")


def salvar_cadastro(repos: list[dict]) -> None:
    DADOS.mkdir(parents=True, exist_ok=True)

    texto = json.dumps(repos, indent=2, ensure_ascii=False)

    # grava no tmp e troca, pra nao corromper
    tmp = CADASTRO.with_suffix(".json.tmp")
    tmp.write_text(texto, encoding="utf-8")
    os.replace(tmp, CADASTRO)


class RepoJaCadastrado(Exception):
    pass


def adicionar(url: str) -> dict:
    id_repo = extrair_id(url)

    repos = carregar_cadastro()

    # ja cadastrado? (sem diferenciar maiuscula)
    for repo in repos:
        if repo["id"].lower() == id_repo.lower():
            raise RepoJaCadastrado(f"{repo['id']} já está cadastrado.")

    commit = clonar(id_repo)

    novo = {
        "id": id_repo,
        "url": GITHUB + id_repo,
        "commit": commit,
    }

    repos.append(novo)
    try:
        salvar_cadastro(repos)
    except OSError:
        # nao salvou, desfaz o clone
        pasta = pasta_do_repo(id_repo)
        if pasta.exists():
            shutil.rmtree(pasta, onexc=_apagar_forcado)
        raise
    return novo


def listar() -> list[dict]:
    return carregar_cadastro()


def pasta_do_repo(id_repo: str) -> Path:
    return REPOS / id_repo
