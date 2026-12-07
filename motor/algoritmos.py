from dataclasses import dataclass


@dataclass
class PadraoPreparado:
    padrao: str
    tabela: list[int] | None
    comparacoes: int


@dataclass
class ResultadoBusca:
    posicoes: list[int]
    comparacoes: int


class Contador:
    def __init__(self):
        self.total = 0

    def igual(self, a: str, b: str) -> bool:
        self.total += 1
        return a == b


class PadraoInvalido(ValueError):
    """Padrão recusado pelo contrato da busca (vazio ou com quebra de linha)."""


def validar_padrao(padrao: str) -> None:
    # Validação de entrada, fora do algoritmo: estas comparações não entram
    # na contagem do Contador.
    if len(padrao) == 0:
        raise PadraoInvalido("O padrão não pode ser vazio.")
    for c in padrao:
        if c == "\n" or c == "\r":
            raise PadraoInvalido("O padrão não pode conter quebras de linha.")


class Ingenuo:
    nome = "naive"

    def preprocessar(self, padrao: str) -> PadraoPreparado:
        validar_padrao(padrao)
        return PadraoPreparado(padrao, None, 0)

    def buscar(self, texto: str, preparado: PadraoPreparado) -> ResultadoBusca:
        contador = Contador()
        posicoes = []
        n = len(texto)
        padrao = preparado.padrao
        m = len(padrao)
        for i in range(n - m + 1):
            j = 0
            while j < m and contador.igual(texto[i + j], padrao[j]):
                j += 1
            if j == m:
                posicoes.append(i)
        return ResultadoBusca(posicoes, contador.total)


class KMP:
    nome = "kmp"

    def preprocessar(self, padrao: str) -> PadraoPreparado:
        # tabela[i] = tamanho do maior prefixo próprio de padrao[:i + 1]
        # que também é sufixo dele (função de falha).
        validar_padrao(padrao)
        contador = Contador()
        m = len(padrao)
        tabela = [0] * m
        k = 0  # tamanho do prefixo que está procurando no momento
        i = 1  # diferente
        while i < m:
            if contador.igual(padrao[i], padrao[k]):
                k += 1
                tabela[i] = k
                i += 1
            elif k > 0:
                # Não achou: voltA para o próximo prefixo menor, sem avançar i.
                k = tabela[k - 1]
            else:
                tabela[i] = 0
                i += 1
        return PadraoPreparado(padrao, tabela, contador.total)

    def buscar(self, texto: str, preparado: PadraoPreparado) -> ResultadoBusca:
        contador = Contador()
        posicoes = []
        n = len(texto)
        padrao = preparado.padrao
        tabela = preparado.tabela
        m = len(padrao)
        i = 0  # posição no texto (nunca volta)
        j = 0  # posição no padrão
        while i < n:
            if contador.igual(texto[i], padrao[j]):
                i += 1
                j += 1
                if j == m:
                    posicoes.append(i - m)
                    # Continua a partir do maior prefixo que já está casado.
                    j = tabela[j - 1]
            elif j > 0:
                # Não bateu usa a tabela para não comparar de novo
                j = tabela[j - 1]
            else:
                i += 1
        return ResultadoBusca(posicoes, contador.total)

