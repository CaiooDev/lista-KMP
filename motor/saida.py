from motor.pesquisa import Ocorrencia, ResultadoPesquisa


def formatar_ocorrencia(o: Ocorrencia) -> str:
    # repo:caminho:linha:coluna: conteudo
    return f"{o.repo}:{o.caminho}:{o.linha}:{o.coluna}: {o.conteudo}"


def linhas_resultado(res: ResultadoPesquisa) -> list[str]:
    linhas = []
    for o in res.ocorrencias:
        linhas.append(formatar_ocorrencia(o))
    if linhas:
        linhas.append("")

    # totais (repo aparece mesmo com 0)
    for repo in res.repos:
        for caminho, total in repo.totais_por_arquivo:
            linhas.append(f"Total {repo.id}:{caminho}: {total}")
        if repo.erro is None:
            linhas.append(f"Total {repo.id}: {repo.total}")
        else:
            linhas.append(f"Total {repo.id}: {repo.total} (não pesquisado: {repo.erro})")
    linhas.append(f"Total geral: {res.total}")

    linhas.append("")
    linhas.append(f"Algoritmo: {res.algoritmo}")
    linhas.append(f"Repositórios: {len(res.repos)}")
    linhas.append(f"Arquivos pesquisados: {res.pesquisados}")
    linhas.append(f"Arquivos ignorados: {res.ignorados}")
    linhas.append(f"Caracteres pesquisados: {res.caracteres}")
    linhas.append(f"Comparações no pré-processamento: {res.comparacoes_preprocessamento}")
    linhas.append(f"Comparações na busca: {res.comparacoes_busca}")
    return linhas


def linhas_cadastro(repos: list[dict], pasta_existe) -> list[str]:
    if not repos:
        return ["Nenhum repositório cadastrado."]
    linhas = []
    for repo in repos:
        linha = f"{repo['id']}  {repo['url']}  commit {repo['commit'][:12]}"
        if not pasta_existe(repo["id"]):
            linha += "  (cópia local ausente)"
        linhas.append(linha)
    linhas.append(f"Total: {len(repos)} repositório(s)")
    return linhas
