import pytest

from motor import cli, corpus
from motor.algoritmos import KMP, Ingenuo, PadraoInvalido
from motor.pesquisa import inicios_de_linha, localizar, pesquisar
from motor.saida import linhas_resultado

ALGORITMOS = [Ingenuo(), KMP()]


@pytest.fixture(params=ALGORITMOS, ids=lambda a: a.nome)
def alg(request):
    return request.param


# linha e coluna

def test_inicios_de_linha():
    assert inicios_de_linha("ab\ncd\nABABA") == [0, 3, 6]
    assert inicios_de_linha("") == [0]
    assert inicios_de_linha("x\n") == [0, 2]


def test_localizar_varias_linhas():
    assert localizar("ab\ncd\nABABA", [6, 8]) == [(3, 1, "ABABA"), (3, 3, "ABABA")]


def test_localizar_exemplo_do_enunciado():
    assert localizar("ABABABA", [0, 2, 4]) == [
        (1, 1, "ABABABA"), (1, 3, "ABABABA"), (1, 5, "ABABABA"),
    ]


def test_localizar_remove_cr_do_windows():
    assert localizar("x\r\nABA\r\n", [3]) == [(2, 1, "ABA")]


def test_localizar_sem_ocorrencias():
    assert localizar("abc\ndef", []) == []


def test_colunas_em_caracteres_unicode(alg):
    # ç e ã contam como 1 caractere
    texto = "linha um\n\nação ABA\nfim ABA"
    posicoes = alg.buscar(texto, alg.preprocessar("ABA")).posicoes
    assert localizar(texto, posicoes) == [(3, 6, "ação ABA"), (4, 5, "fim ABA")]


def test_espacos_e_pontuacao_na_coluna(alg):
    texto = "\tx = f(a, b);  y = f(a, b);"
    posicoes = alg.buscar(texto, alg.preprocessar("f(a, b);")).posicoes
    assert [(l, c) for l, c, _ in localizar(texto, posicoes)] == [(1, 6), (1, 20)]


# pesquisa em repositórios

def test_exemplo_do_enunciado(alg, criar_repo):
    pasta = criar_repo("demo", {"exemplo.txt": "ABABABA\n"})
    res = pesquisar("ABA", alg, [("org/demo", pasta)])
    assert linhas_resultado(res)[:8] == [
        "org/demo:exemplo.txt:1:1: ABABABA",
        "org/demo:exemplo.txt:1:3: ABABABA",
        "org/demo:exemplo.txt:1:5: ABABABA",
        "",
        "Total org/demo:exemplo.txt: 3",
        "Total org/demo: 3",
        "Total geral: 3",
        "",
    ]


def test_arquivos_e_repositorios_distintos(alg, criar_repo):
    um = criar_repo("um", {
        "a.txt": "xxAB",  # juntando com b.txt daria ABA
        "b.txt": "Axx",   # mas nao pode contar
        "sub/c.txt": "ABA\nfoo ABA",
    }, nao_versionados={"fora.txt": "ABA ABA"})
    dois = criar_repo("dois", {
        "d.txt": "nada aqui",
        "img.bin": b"AB\x00A",  # binario
        "latin.txt": "ABA olá".encode("latin-1"),  # nao e utf-8
    })
    res = pesquisar("ABA", alg, [("org/um", um), ("org/dois", dois)])

    assert [(o.repo, o.caminho, o.linha, o.coluna) for o in res.ocorrencias] == [
        ("org/um", "sub/c.txt", 1, 1),
        ("org/um", "sub/c.txt", 2, 5),
    ]
    r_um, r_dois = res.repos
    assert r_um.totais_por_arquivo == [("sub/c.txt", 2)]
    assert (r_um.total, r_um.pesquisados, r_um.ignorados) == (2, 3, 0)
    assert r_dois.totais_por_arquivo == []
    assert (r_dois.total, r_dois.pesquisados, r_dois.ignorados) == (0, 1, 2)
    assert (res.total, res.pesquisados, res.ignorados) == (2, 4, 2)
    assert res.caracteres == len("xxAB") + len("Axx") + len("ABA\nfoo ABA") + len("nada aqui")

    linhas = linhas_resultado(res)
    assert "Total org/um:sub/c.txt: 2" in linhas
    assert "Total org/um: 2" in linhas
    assert "Total org/dois: 0" in linhas  # repo com 0 aparece
    assert "Total geral: 2" in linhas
    assert "Arquivos pesquisados: 4" in linhas
    assert "Arquivos ignorados: 2" in linhas


def test_consulta_sem_ocorrencias_e_valida(alg, criar_repo):
    pasta = criar_repo("r", {"a.txt": "abc"})
    res = pesquisar("xyz", alg, [("org/r", pasta)])
    assert res.total == 0 and res.ocorrencias == []
    assert "Total geral: 0" in linhas_resultado(res)


def test_mesmo_conjunto_de_ocorrencias_nos_dois_algoritmos(criar_repo):
    pasta = criar_repo("r", {
        "a.py": "import os\nimport sys\nimport os.path\n",
        "b.md": "aaaa aaa aa a\n" * 5,
    })
    for padrao in ["import", "aa", "a", "os", "ausente"]:
        res_ing = pesquisar(padrao, Ingenuo(), [("org/r", pasta)])
        res_kmp = pesquisar(padrao, KMP(), [("org/r", pasta)])
        assert res_ing.ocorrencias == res_kmp.ocorrencias


def test_tabela_calculada_uma_vez_por_consulta(criar_repo):
    class KMPEspiao(KMP):
        chamadas = 0

        def preprocessar(self, padrao):
            KMPEspiao.chamadas += 1
            return super().preprocessar(padrao)

    um = criar_repo("um", {"a.txt": "ABA", "b.txt": "ABA ABA"})
    dois = criar_repo("dois", {"c.txt": "xABAx"})
    res = pesquisar("ABA", KMPEspiao(), [("org/um", um), ("org/dois", dois)])
    assert KMPEspiao.chamadas == 1
    assert res.total == 4
    assert res.comparacoes_preprocessamento == 2


def test_padrao_invalido_rejeitado_antes_de_ler(alg, tmp_path):
    with pytest.raises(PadraoInvalido):
        pesquisar("", alg, [("org/x", tmp_path / "nao-existe")])


def test_repositorio_sem_copia_local_nao_derruba_a_busca(alg, criar_repo, tmp_path):
    pasta = criar_repo("ok", {"a.txt": "ABA"})
    res = pesquisar("ABA", alg, [("org/sumiu", tmp_path / "sumiu"), ("org/ok", pasta)])
    sumiu, ok = res.repos
    assert sumiu.erro is not None and sumiu.total == 0
    assert ok.erro is None and ok.total == 1
    assert res.total == 1


# linha de comando

@pytest.fixture
def corpus_temporario(tmp_path, monkeypatch):
    # usa uma pasta temporaria no lugar de dados/
    dados = tmp_path / "dados"
    monkeypatch.setattr(corpus, "DADOS", dados)
    monkeypatch.setattr(corpus, "REPOS", dados / "repos")
    monkeypatch.setattr(corpus, "CADASTRO", dados / "cadastro.json")
    return dados


def test_cli_search_e_list(corpus_temporario, criar_repo, capsys):
    criar_repo("org/demo", {"exemplo.txt": "ABABABA\n"}, base=corpus_temporario / "repos")
    corpus.salvar_cadastro([{"id": "org/demo", "url": "https://github.com/org/demo", "commit": "abc123"}])

    assert cli.main(["search", "ABA", "--algorithm", "naive"]) == 0
    saida = capsys.readouterr().out.splitlines()
    assert saida[:3] == [
        "org/demo:exemplo.txt:1:1: ABABABA",
        "org/demo:exemplo.txt:1:3: ABABABA",
        "org/demo:exemplo.txt:1:5: ABABABA",
    ]
    assert "Total geral: 3" in saida

    assert cli.main(["list"]) == 0
    assert capsys.readouterr().out.startswith("org/demo  https://github.com/org/demo  commit abc123")


def test_cli_rejeita_padrao_vazio(corpus_temporario, capsys):
    assert cli.main(["search", ""]) == 2
    assert "consulta rejeitada" in capsys.readouterr().err


def test_cli_algoritmo_desconhecido(corpus_temporario):
    with pytest.raises(SystemExit) as erro:
        cli.main(["search", "x", "--algorithm", "regex"])
    assert erro.value.code == 2


def test_cli_add_com_url_invalida_nao_altera_cadastro(corpus_temporario, capsys):
    corpus.salvar_cadastro([{"id": "org/demo", "url": "u", "commit": "c"}])
    assert cli.main(["add", "https://gitlab.com/org/x", "https://github.com/ORG/Demo"]) == 1
    erros = capsys.readouterr().err
    assert "Não é uma URL do GitHub" in erros
    assert "já está cadastrado" in erros
    assert corpus.carregar_cadastro() == [{"id": "org/demo", "url": "u", "commit": "c"}]
