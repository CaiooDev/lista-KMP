# uso: python experimentos/experimento.py
# compara ingenuo e kmp nos repos de repos.json (so conta comparacoes)
# salva tabelas e graficos em experimentos/resultados/

import csv
import json
import random
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from experimentos.graficos import grafico_linhas
from motor import corpus
from motor.algoritmos import KMP, Ingenuo
from motor.leitura import ler_repositorio

PASTA = Path(__file__).resolve().parent
RESULTADOS = PASTA / "resultados"
SEMENTE = 2026

# serie m: frequente > 1000, rara 1 a 100, ausente 0, repetitivo = espacos
SERIE_M = [
    ("frequente", "if"),
    ("frequente", "self"),
    ("frequente", "    def "),
    ("frequente", "-" * 16),
    ("frequente", "-" * 32),
    ("rara", "zq"),
    ("rara", "TODO"),
    ("rara", "import o"),
    ("rara", "raise ValueError"),
    ("rara", "from __future__ import annotatio"),
    ("ausente", "§§"),
    ("ausente", "Flsk"),
    ("ausente", "kmpx_abs"),
    ("ausente", "naive_vs_kmp_xyz"),
    ("ausente", "padrao_ausente_no_corpus_inteiro"),
    ("repetitivo", " " * 2),
    ("repetitivo", " " * 4),
    ("repetitivo", " " * 8),
    ("repetitivo", " " * 16),
    ("repetitivo", " " * 32),
]

# serie N: um padrao de cada grupo
SERIE_N_PADROES = [
    ("frequente", "self"),
    ("rara", "raise ValueError"),
    ("ausente", "naive_vs_kmp_xyz"),
    ("repetitivo", " " * 8),
]
FRACOES = [0.2, 0.4, 0.6, 0.8, 1.0]


def rotulo(padrao: str) -> str:
    # nome pra mostrar na tabela
    if padrao.strip(" ") == "":
        return f"{len(padrao)} espaços"
    if len(padrao) > 8 and padrao.strip(padrao[0]) == "":
        return f"{len(padrao)} × '{padrao[0]}'"
    if padrao != padrao.strip(" "):
        return padrao.replace(" ", "␣")
    return padrao


# preparação do corpus

def _git(pasta: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=pasta, capture_output=True,
                          encoding="utf-8", errors="replace")


def preparar_corpus() -> list[dict]:
    # cadastra se precisar e deixa cada repo no commit do repos.json
    config = json.loads((PASTA / "repos.json").read_text(encoding="utf-8"))
    cadastrados = {r["id"]: r for r in corpus.listar()}
    repos = []
    for item in config:
        id_repo = corpus.extrair_id(item["url"])
        if id_repo not in cadastrados:
            print(f"Cadastrando {id_repo}...")
            corpus.adicionar(item["url"])
        pasta = corpus.pasta_do_repo(id_repo)
        atual = _git(pasta, "rev-parse", "HEAD").stdout.strip()
        if atual != item["commit"]:
            print(f"Fixando {id_repo} no commit {item['commit'][:12]}...")
            r = _git(pasta, "fetch", "--depth", "1", "origin", item["commit"])
            if r.returncode != 0:
                raise SystemExit(f"Não foi possível obter o commit de {id_repo}: {r.stderr}")
            r = _git(pasta, "checkout", "--quiet", "--detach", item["commit"])
            if r.returncode != 0:
                raise SystemExit(f"Não foi possível mudar {id_repo} de commit: {r.stderr}")
            todos = corpus.listar()
            for registro in todos:
                if registro["id"] == id_repo:
                    registro["commit"] = item["commit"]
            corpus.salvar_cadastro(todos)
        repos.append({"id": id_repo, "url": item["url"], "commit": item["commit"],
                      "pasta": pasta})
    return repos


def carregar_arquivos(repos: list[dict]) -> tuple[list[tuple[str, str, str]], list[dict]]:
    arquivos, resumo = [], []
    for repo in repos:
        leitura = ler_repositorio(repo["pasta"])
        for caminho, texto in leitura.arquivos:
            arquivos.append((repo["id"], caminho, texto))
        resumo.append({
            "repositorio": repo["id"], "url": repo["url"], "commit": repo["commit"],
            "arquivos_pesquisados": len(leitura.arquivos),
            "arquivos_ignorados": leitura.ignorados,
            "caracteres": sum(len(t) for _, t in leitura.arquivos),
        })
    return arquivos, resumo


# execução

def executar(algoritmo, padrao: str, arquivos) -> dict:
    # tabela uma vez, busca em cada arquivo
    preparado = algoritmo.preprocessar(padrao)
    ocorrencias = []
    comparacoes = 0
    for repo, caminho, texto in arquivos:
        r = algoritmo.buscar(texto, preparado)
        comparacoes += r.comparacoes
        for pos in r.posicoes:
            ocorrencias.append((repo, caminho, pos))
    return {"pre": preparado.comparacoes, "busca": comparacoes, "ocorrencias": ocorrencias}


def medir(serie: str, categoria: str, padrao: str, arquivos, fracao: float) -> dict:
    ing = executar(Ingenuo(), padrao, arquivos)
    kmp = executar(KMP(), padrao, arquivos)
    mesmas = ing["ocorrencias"] == kmp["ocorrencias"]
    if not mesmas:
        raise SystemExit(f"Divergência entre os algoritmos no padrão {padrao!r}!")
    return {
        "serie": serie,
        "categoria": categoria,
        "padrao": rotulo(padrao),
        "m": len(padrao),
        "fracao_arquivos": fracao,
        "arquivos": len(arquivos),
        "N": sum(len(t) for _, _, t in arquivos),
        "ocorrencias": len(kmp["ocorrencias"]),
        "naive_pre": ing["pre"],
        "naive_busca": ing["busca"],
        "naive_total": ing["pre"] + ing["busca"],
        "kmp_pre": kmp["pre"],
        "kmp_busca": kmp["busca"],
        "kmp_total": kmp["pre"] + kmp["busca"],
        "razao_naive_kmp": round((ing["pre"] + ing["busca"]) / (kmp["pre"] + kmp["busca"]), 4),
        "mesmas_ocorrencias": mesmas,
    }


# saída

def gravar_csv(caminho: Path, linhas: list[dict]) -> None:
    with caminho.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def _md(texto) -> str:
    texto = str(texto)
    return texto.replace("|", "\\|")


def tabela_md(linhas: list[dict], colunas: list[tuple[str, str]]) -> str:
    cab = "| " + " | ".join(titulo for _, titulo in colunas) + " |"
    sep = "|" + "|".join("---" for _ in colunas) + "|"
    corpo = []
    for linha in linhas:
        valores = []
        for chave, _ in colunas:
            v = linha[chave]
            if isinstance(v, int) and not isinstance(v, bool):
                v = f"{v:,}".replace(",", ".")
            valores.append(_md(v))
        corpo.append("| " + " | ".join(valores) + " |")
    return "\n".join([cab, sep, *corpo])


COLUNAS_M = [("categoria", "Categoria"), ("padrao", "Padrão"), ("m", "m"),
             ("ocorrencias", "Ocorrências"), ("naive_pre", "Ingênuo pré"),
             ("naive_busca", "Ingênuo busca"), ("kmp_pre", "KMP pré"),
             ("kmp_busca", "KMP busca"), ("razao_naive_kmp", "Ingênuo/KMP")]
COLUNAS_N = [("padrao", "Padrão"), ("fracao_arquivos", "Fração"), ("arquivos", "Arquivos"),
             ("N", "N (caracteres)"), ("ocorrencias", "Ocorrências"),
             ("naive_busca", "Ingênuo busca"), ("kmp_pre", "KMP pré"),
             ("kmp_busca", "KMP busca"), ("razao_naive_kmp", "Ingênuo/KMP")]
COLUNAS_CORPUS = [("repositorio", "Repositório"), ("url", "URL"), ("commit", "Commit"),
                  ("arquivos_pesquisados", "Arquivos pesquisados"),
                  ("arquivos_ignorados", "Arquivos ignorados"), ("caracteres", "Caracteres")]


def graficos(serie_m: list[dict], serie_n: list[dict]) -> list[str]:
    pasta = RESULTADOS / "graficos"
    pasta.mkdir(exist_ok=True)
    criados = []
    for categoria in ["frequente", "rara", "ausente", "repetitivo"]:
        linhas = [l for l in serie_m if l["categoria"] == categoria]
        nome = f"comparacoes_por_m_{categoria}.svg"
        grafico_linhas(
            pasta / nome,
            f"Comparações x m — padrões {categoria}s (N = {linhas[0]['N']:,})".replace(",", "."),
            "m (comprimento do padrão)", "comparações (pré + busca)",
            [
                {"nome": "ingênuo", "algoritmo": "naive",
                 "pontos": [(l["m"], l["naive_total"]) for l in linhas]},
                {"nome": "KMP", "algoritmo": "kmp",
                 "pontos": [(l["m"], l["kmp_total"]) for l in linhas]},
            ],
        )
        criados.append(nome)

    series = []
    for i, (_, padrao) in enumerate(SERIE_N_PADROES):
        linhas = [l for l in serie_n if l["padrao"] == rotulo(padrao)]
        series.append({"nome": f"ingênuo — {rotulo(padrao)}", "algoritmo": "naive",
                       "tracejado": i, "pontos": [(l["N"], l["naive_total"]) for l in linhas]})
        series.append({"nome": f"KMP — {rotulo(padrao)}", "algoritmo": "kmp",
                       "tracejado": i, "pontos": [(l["N"], l["kmp_total"]) for l in linhas]})
    grafico_linhas(pasta / "comparacoes_por_N.svg", "Comparações x N (tamanho do corpus)",
                   "N (caracteres pesquisados)", "comparações (pré + busca)", series)
    criados.append("comparacoes_por_N.svg")

    # so o padrao de espacos
    _, padrao = SERIE_N_PADROES[3]
    linhas = [l for l in serie_n if l["padrao"] == rotulo(padrao)]
    grafico_linhas(pasta / "comparacoes_por_N_repetitivo.svg",
                   f"Comparações x N — padrão de {rotulo(padrao)}",
                   "N (caracteres pesquisados)", "comparações (pré + busca)",
                   [{"nome": "ingênuo", "algoritmo": "naive",
                     "pontos": [(l["N"], l["naive_total"]) for l in linhas]},
                    {"nome": "KMP", "algoritmo": "kmp",
                     "pontos": [(l["N"], l["kmp_total"]) for l in linhas]}])
    criados.append("comparacoes_por_N_repetitivo.svg")
    return criados


def main() -> None:
    RESULTADOS.mkdir(exist_ok=True)
    repos = preparar_corpus()
    arquivos, resumo = carregar_arquivos(repos)
    print(f"Corpus: {len(arquivos)} arquivos, {sum(len(t) for _, _, t in arquivos):,} caracteres")

    serie_m = []
    for categoria, padrao in SERIE_M:
        linha = medir("m", categoria, padrao, arquivos, 1.0)
        serie_m.append(linha)
        print(f"  m={linha['m']:>2} {categoria:<10} {linha['padrao']!r:<36} "
              f"ocorr={linha['ocorrencias']:>6} ingênuo={linha['naive_total']:>9} "
              f"kmp={linha['kmp_total']:>9}")

    # embaralha com semente fixa
    embaralhados = list(arquivos)
    random.Random(SEMENTE).shuffle(embaralhados)
    serie_n = []
    for categoria, padrao in SERIE_N_PADROES:
        for fracao in FRACOES:
            quantidade = round(len(embaralhados) * fracao)
            linha = medir("N", categoria, padrao, embaralhados[:quantidade], fracao)
            serie_n.append(linha)
            print(f"  N={linha['N']:>9} {linha['padrao']!r:<22} ingênuo={linha['naive_total']:>9} "
                  f"kmp={linha['kmp_total']:>9}")

    gravar_csv(RESULTADOS / "corpus.csv", resumo)
    gravar_csv(RESULTADOS / "serie_m.csv", serie_m)
    gravar_csv(RESULTADOS / "serie_n.csv", serie_n)
    criados = graficos(serie_m, serie_n)

    total = {"repositorio": "**Total**", "url": "", "commit": "",
             "arquivos_pesquisados": sum(r["arquivos_pesquisados"] for r in resumo),
             "arquivos_ignorados": sum(r["arquivos_ignorados"] for r in resumo),
             "caracteres": sum(r["caracteres"] for r in resumo)}
    resumo_md = "\n\n".join([
        "# Resultados dos experimentos",
        "Gerado por `python experimentos/experimento.py`. Em todas as configurações, "
        "os dois algoritmos produziram exatamente o mesmo conjunto de ocorrências "
        "(repositório, arquivo, posição).",
        "## Corpus", tabela_md(resumo + [total], COLUNAS_CORPUS),
        "## Série m (corpus completo)", tabela_md(serie_m, COLUNAS_M),
        f"## Série N (amostras com semente {SEMENTE})", tabela_md(serie_n, COLUNAS_N),
        "## Gráficos", "\n".join(f"![{n}](graficos/{n})" for n in criados),
    ]) + "\n"
    (RESULTADOS / "resumo.md").write_text(resumo_md, encoding="utf-8")
    print(f"Resultados gravados em {RESULTADOS}")


if __name__ == "__main__":
    main()
