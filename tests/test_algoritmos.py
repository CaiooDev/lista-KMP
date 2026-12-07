import random

import pytest

from motor.algoritmos import KMP, Ingenuo, PadraoInvalido, obter_algoritmo

ALGORITMOS = [Ingenuo(), KMP()]


def buscar(algoritmo, texto, padrao):
    return algoritmo.buscar(texto, algoritmo.preprocessar(padrao)).posicoes


@pytest.fixture(params=ALGORITMOS, ids=lambda a: a.nome)
def alg(request):
    return request.param


# situações exigidas no item 7 do enunciado

def test_texto_vazio(alg):
    assert buscar(alg, "", "a") == []


def test_padrao_maior_que_o_texto(alg):
    assert buscar(alg, "abc", "abcd") == []


def test_padrao_vazio_rejeitado(alg):
    with pytest.raises(PadraoInvalido):
        alg.preprocessar("")


@pytest.mark.parametrize("padrao", ["a\nb", "\r", "fim\r\n"])
def test_padrao_com_quebra_de_linha_rejeitado(alg, padrao):
    with pytest.raises(PadraoInvalido):
        alg.preprocessar(padrao)


def test_padrao_igual_ao_texto(alg):
    assert buscar(alg, "abc", "abc") == [0]


def test_padrao_de_um_caractere(alg):
    assert buscar(alg, "banana", "a") == [1, 3, 5]


def test_ocorrencias_sobrepostas(alg):
    assert buscar(alg, "aaaa", "aa") == [0, 1, 2]
    assert buscar(alg, "ABABABA", "ABA") == [0, 2, 4]  # exemplo do enunciado


def test_prefixos_e_sufixos_repetidos(alg):
    # falha no meio do padrao
    assert buscar(alg, "aaabaaaab", "aaab") == [0, 5]
    assert buscar(alg, "abcabcabd", "abcabd") == [3]
    assert buscar(alg, "ABC ABCDAB ABCDABCDABDE", "ABCDABD") == [15]


def test_padrao_ausente(alg):
    assert buscar(alg, "abcdef", "xyz") == []


def test_diferenca_de_caixa(alg):
    assert buscar(alg, "Import os\nimport OS\n", "import os") == []
    assert buscar(alg, "ABC abc", "abc") == [4]


def test_espacos_pontuacao_e_acentos(alg):
    texto = "olá, mundo! ação: ok; ação."
    assert buscar(alg, texto, "ação") == [12, 22]
    assert buscar(alg, texto, "ação:") == [12]
    assert buscar(alg, "x = f(a, b);  y = f(a, b);", "f(a, b)") == [4, 18]
    assert buscar(alg, "a b  c", "  ") == [3]


def test_estado_reiniciado_entre_textos(alg):
    # uma busca nao pode afetar a outra
    preparado = alg.preprocessar("ABA")
    primeiro = alg.buscar("xxAB", preparado)
    segundo = alg.buscar("Axx", preparado)
    assert primeiro.posicoes == [] and segundo.posicoes == []
    assert alg.buscar("ABA", preparado).posicoes == [0]


# tabela de prefixos e contagem de comparações

@pytest.mark.parametrize("padrao, tabela", [
    ("ababaca", [0, 0, 1, 2, 3, 0, 1]),
    ("aabaaab", [0, 1, 0, 1, 2, 2, 3]),
    ("abcabd", [0, 0, 0, 1, 2, 0]),
    ("aaaa", [0, 1, 2, 3]),
    ("ABCDABD", [0, 0, 0, 0, 1, 2, 0]),
    ("a", [0]),
])
def test_tabela_de_prefixos(padrao, tabela):
    assert KMP().preprocessar(padrao).tabela == tabela


@pytest.mark.parametrize("texto, padrao, naive, kmp_pre, kmp_busca", [
    ("ABABABA", "ABA", 11, 2, 7),
    ("aaaa", "aa", 6, 1, 4),
    ("aaabaaaab", "aaab", 18, 5, 10),
])
def test_contagem_de_comparacoes(texto, padrao, naive, kmp_pre, kmp_busca):
    ing, kmp = Ingenuo(), KMP()
    p_ing = ing.preprocessar(padrao)
    p_kmp = kmp.preprocessar(padrao)
    assert p_ing.comparacoes == 0
    assert ing.buscar(texto, p_ing).comparacoes == naive
    assert p_kmp.comparacoes == kmp_pre
    assert kmp.buscar(texto, p_kmp).comparacoes == kmp_busca


def test_sem_comparacoes_quando_o_padrao_nao_cabe():
    for alg in ALGORITMOS:
        assert alg.buscar("ab", alg.preprocessar("abc")).comparacoes == 0


def test_obter_algoritmo():
    assert isinstance(obter_algoritmo("kmp"), KMP)
    assert isinstance(obter_algoritmo("naive"), Ingenuo)
    with pytest.raises(ValueError):
        obter_algoritmo("regex")


# comparação entre os dois algoritmos

def referencia(texto, padrao):
    # resposta certa calculada de outro jeito
    return [i for i in range(len(texto) - len(padrao) + 1) if texto.startswith(padrao, i)]


def test_algoritmos_concordam_em_casos_aleatorios():
    gerador = random.Random(2026)
    ing, kmp = Ingenuo(), KMP()
    for _ in range(3000):
        alfabeto = gerador.choice(["ab", "abc", "aé ", "a"])
        texto = "".join(gerador.choice(alfabeto) for _ in range(gerador.randint(0, 40)))
        padrao = "".join(gerador.choice(alfabeto) for _ in range(gerador.randint(1, 6)))
        p_kmp = kmp.preprocessar(padrao)
        r_kmp = kmp.buscar(texto, p_kmp)
        r_ing = ing.buscar(texto, ing.preprocessar(padrao))
        assert r_kmp.posicoes == r_ing.posicoes == referencia(texto, padrao)
        # limites do kmp: 2n e 2(m-1)
        assert r_kmp.comparacoes <= 2 * len(texto)
        assert p_kmp.comparacoes <= 2 * (len(padrao) - 1)
