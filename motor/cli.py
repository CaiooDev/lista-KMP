import argparse
import sys

from motor import corpus, saida
from motor.algoritmos import ALGORITMOS, PadraoInvalido, obter_algoritmo
from motor.pesquisa import pesquisar


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="busca",
        description="Motor de busca de cadeias de caracteres em repositórios do GitHub.",
    )
    sub = parser.add_subparsers(dest="comando", required=True, metavar="comando")

    p_add = sub.add_parser("add", help="clona e cadastra repositórios públicos do GitHub")
    p_add.add_argument("urls", nargs="+", metavar="url",
                       help="URL do repositório, ex.: https://github.com/pallets/flask")

    sub.add_parser("list", help="lista os repositórios cadastrados")

    p_search = sub.add_parser("search", help="busca um padrão em todo o corpus local")
    p_search.add_argument("padrao", help="cadeia literal, sensível a maiúsculas "
                                         "(use -- antes se ela começar com '-')")
    p_search.add_argument("--algorithm", "-a", choices=list(ALGORITMOS), default="kmp",
                          help="algoritmo de busca (padrão: kmp)")
    return parser


def _erro(mensagem: str) -> None:
    print(f"erro: {mensagem}", file=sys.stderr)


def _imprimir(linhas: list[str]) -> None:
    sys.stdout.write("\n".join(linhas) + "\n")


def comando_add(urls: list[str]) -> int:
    falhas = 0
    for url in urls:
        try:
            novo = corpus.adicionar(url)
        except (corpus.UrlInvalida, corpus.RepoJaCadastrado, corpus.ErroClone,
                corpus.ErroCadastro, OSError) as e:
            _erro(str(e))
            falhas += 1
        else:
            print(f"Adicionado: {novo['id']} (commit {novo['commit'][:12]})")
    return 1 if falhas else 0


def comando_list() -> int:
    try:
        repos = corpus.listar()
    except corpus.ErroCadastro as e:
        _erro(str(e))
        return 1
    _imprimir(saida.linhas_cadastro(repos, lambda id_repo: corpus.pasta_do_repo(id_repo).exists()))
    return 0


def comando_search(padrao: str, nome_algoritmo: str) -> int:
    try:
        repos = corpus.listar()
    except corpus.ErroCadastro as e:
        _erro(str(e))
        return 1
    if not repos:
        _erro("nenhum repositório cadastrado; use 'add' antes de pesquisar.")

    algoritmo = obter_algoritmo(nome_algoritmo)
    pares = [(r["id"], corpus.pasta_do_repo(r["id"])) for r in repos]
    try:
        resultado = pesquisar(padrao, algoritmo, pares)
    except PadraoInvalido as e:
        _erro(f"consulta rejeitada: {e}")
        return 2
    _imprimir(saida.linhas_resultado(resultado))
    return 0


def main(argv: list[str] | None = None) -> int:
    # evita erro ao imprimir acento
    for fluxo in (sys.stdout, sys.stderr):
        if hasattr(fluxo, "reconfigure"):
            fluxo.reconfigure(errors="replace")

    args = criar_parser().parse_args(argv)
    if args.comando == "add":
        return comando_add(args.urls)
    if args.comando == "list":
        return comando_list()
    return comando_search(args.padrao, args.algorithm)
