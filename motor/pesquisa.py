from dataclasses import dataclass, field
from pathlib import Path

from motor.algoritmos import PadraoPreparado
from motor.leitura import ErroLeitura, ler_repositorio


def inicios_de_linha(texto: str) -> list[int]:
    # indice onde comeca cada linha
    inicios = [0]
    for i in range(len(texto)):
        if texto[i] == "\n":
            inicios.append(i + 1)
    return inicios


def localizar(texto: str, posicoes: list[int]) -> list[tuple[int, int, str]]:
    # posicao -> (linha, coluna, conteudo)
    if not posicoes:
        return []
    inicios = inicios_de_linha(texto)
    resultado = []
    l = 0  # linha atual

    for pos in posicoes:
        # avanca ate a linha da posicao
        while l + 1 < len(inicios) and inicios[l + 1] <= pos:
            l += 1

        inicio = inicios[l]
        if l + 1 < len(inicios):
            fim = inicios[l + 1] - 1
        else:
            fim = len(texto)

        # tira o \r do windows
        conteudo = texto[inicio:fim].removesuffix("\r")

        # comeca em 1
        linha = l + 1
        coluna = pos - inicio + 1
        resultado.append((linha, coluna, conteudo))

    return resultado


@dataclass
class Ocorrencia:
    repo: str
    caminho: str
    linha: int
    coluna: int
    conteudo: str


@dataclass
class ResultadoRepo:
    id: str
    totais_por_arquivo: list[tuple[str, int]] = field(default_factory=list)
    total: int = 0
    pesquisados: int = 0
    ignorados: int = 0
    caracteres: int = 0
    comparacoes_busca: int = 0
    erro: str | None = None  # repo que nao deu pra ler


@dataclass
class ResultadoPesquisa:
    padrao: str
    algoritmo: str
    comparacoes_preprocessamento: int
    ocorrencias: list[Ocorrencia] = field(default_factory=list)
    repos: list[ResultadoRepo] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(r.total for r in self.repos)

    @property
    def pesquisados(self) -> int:
        return sum(r.pesquisados for r in self.repos)

    @property
    def ignorados(self) -> int:
        return sum(r.ignorados for r in self.repos)

    @property
    def caracteres(self) -> int:
        return sum(r.caracteres for r in self.repos)

    @property
    def comparacoes_busca(self) -> int:
        return sum(r.comparacoes_busca for r in self.repos)


def pesquisar_arquivo(algoritmo, preparado: PadraoPreparado, repo: str,
                      caminho: str, texto: str) -> tuple[list[Ocorrencia], int]:
    # cada arquivo e buscado separado
    r = algoritmo.buscar(texto, preparado)
    ocorrencias = []
    for linha, coluna, conteudo in localizar(texto, r.posicoes):
        ocorrencias.append(Ocorrencia(repo, caminho, linha, coluna, conteudo))
    return ocorrencias, r.comparacoes


def pesquisar_repositorio(algoritmo, preparado: PadraoPreparado, repo: str,
                          pasta: Path) -> tuple[ResultadoRepo, list[Ocorrencia]]:
    resultado = ResultadoRepo(repo)
    try:
        leitura = ler_repositorio(pasta)
    except (ErroLeitura, OSError) as e:
        # sem copia local, segue pros outros
        resultado.erro = str(e)
        return resultado, []

    resultado.ignorados = leitura.ignorados
    ocorrencias = []
    for caminho, texto in leitura.arquivos:
        achadas, comparacoes = pesquisar_arquivo(algoritmo, preparado, repo, caminho, texto)
        resultado.pesquisados += 1
        resultado.caracteres += len(texto)
        resultado.comparacoes_busca += comparacoes
        if achadas:
            resultado.totais_por_arquivo.append((caminho, len(achadas)))
            resultado.total += len(achadas)
            ocorrencias.extend(achadas)
    return resultado, ocorrencias


def pesquisar(padrao: str, algoritmo, repos: list[tuple[str, Path]]) -> ResultadoPesquisa:
    # repos = lista de (dono/nome, pasta)
    # tabela feita uma vez so pra todos os arquivos
    preparado = algoritmo.preprocessar(padrao)
    resultado = ResultadoPesquisa(padrao, algoritmo.nome, preparado.comparacoes)
    for repo, pasta in repos:
        res_repo, ocorrencias = pesquisar_repositorio(algoritmo, preparado, repo, pasta)
        resultado.repos.append(res_repo)
        resultado.ocorrencias.extend(ocorrencias)
    return resultado
