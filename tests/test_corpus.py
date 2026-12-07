import os

import pytest

from motor import corpus
from motor.leitura import ErroLeitura, ler_arquivo, ler_repositorio, listar_arquivos


@pytest.fixture
def corpus_temporario(tmp_path, monkeypatch):
    dados = tmp_path / "dados"
    monkeypatch.setattr(corpus, "DADOS", dados)
    monkeypatch.setattr(corpus, "REPOS", dados / "repos")
    monkeypatch.setattr(corpus, "CADASTRO", dados / "cadastro.json")
    return dados


# url

@pytest.mark.parametrize("url", [
    "https://github.com/pallets/flask",
    "https://github.com/pallets/flask/",
    "https://github.com/pallets/flask.git",
    "  https://github.com/pallets/flask.git/  ",
])
def test_extrair_id_valido(url):
    assert corpus.extrair_id(url) == "pallets/flask"


@pytest.mark.parametrize("url", [
    "https://gitlab.com/pallets/flask",
    "https://github.com/pallets",
    "https://github.com/pallets/flask/extra",
    "https://github.com//flask",
    "https://github.com/",
    "banana",
])
def test_extrair_id_invalido(url):
    with pytest.raises(corpus.UrlInvalida):
        corpus.extrair_id(url)


# cadastro

def test_cadastro_vazio_quando_nao_existe(corpus_temporario):
    assert corpus.carregar_cadastro() == []


def test_cadastro_persiste_entre_execucoes(corpus_temporario):
    repos = [{"id": "joão/ação", "url": "u", "commit": "c"}]
    corpus.salvar_cadastro(repos)
    assert corpus.carregar_cadastro() == repos
    assert sorted(p.name for p in corpus_temporario.iterdir()) == ["cadastro.json"]


def test_cadastro_corrompido_nao_vira_vazio(corpus_temporario):
    corpus_temporario.mkdir()
    corpus.CADASTRO.write_text("[{ quebrado", encoding="utf-8")
    with pytest.raises(corpus.ErroCadastro):
        corpus.carregar_cadastro()
    assert corpus.CADASTRO.read_text(encoding="utf-8") == "[{ quebrado"


def test_adicionar_sem_internet(corpus_temporario, monkeypatch):
    monkeypatch.setattr(corpus, "clonar", lambda id_repo: "f" * 40)
    novo = corpus.adicionar("https://github.com/org/repo.git/")
    assert novo == {"id": "org/repo", "url": "https://github.com/org/repo", "commit": "f" * 40}
    assert corpus.listar() == [novo]


def test_adicionar_repetido_nao_clona_de_novo(corpus_temporario, monkeypatch):
    corpus.salvar_cadastro([{"id": "org/repo", "url": "u", "commit": "c"}])

    def nao_deveria_clonar(id_repo):
        raise AssertionError("clonou um repositório já cadastrado")

    monkeypatch.setattr(corpus, "clonar", nao_deveria_clonar)
    with pytest.raises(corpus.RepoJaCadastrado):
        corpus.adicionar("https://github.com/ORG/Repo")


def test_falha_de_clone_preserva_cadastro(corpus_temporario, monkeypatch):
    existente = [{"id": "org/a", "url": "u", "commit": "c"}]
    corpus.salvar_cadastro(existente)

    def falha(id_repo):
        raise corpus.ErroClone("sem rede")

    monkeypatch.setattr(corpus, "clonar", falha)
    with pytest.raises(corpus.ErroClone):
        corpus.adicionar("https://github.com/org/b")
    assert corpus.carregar_cadastro() == existente


def test_clonar_nao_apaga_pasta_existente(corpus_temporario):
    pasta = corpus.REPOS / "org" / "a"
    pasta.mkdir(parents=True)
    (pasta / "arquivo.txt").write_text("importante", encoding="utf-8")
    with pytest.raises(corpus.ErroClone):
        corpus.clonar("org/a")
    assert (pasta / "arquivo.txt").read_text(encoding="utf-8") == "importante"


# leitura

def test_lista_apenas_arquivos_versionados(criar_repo):
    pasta = criar_repo("r", {"a.py": "x", "sub/b.txt": "y"}, nao_versionados={"fora.txt": "z"})
    assert listar_arquivos(pasta) == ["a.py", "sub/b.txt"]


def test_pasta_sem_clone_e_erro(tmp_path):
    with pytest.raises(ErroLeitura):
        listar_arquivos(tmp_path)


def test_ler_arquivo_texto_preserva_conteudo(tmp_path):
    (tmp_path / "t.txt").write_bytes("olá\r\nação\n".encode("utf-8"))
    assert ler_arquivo(tmp_path, "t.txt") == "olá\r\nação\n"


def test_ignora_binario_nao_utf8_pasta_e_ausente(tmp_path):
    (tmp_path / "bin.dat").write_bytes(b"abc\x00def")
    (tmp_path / "latin.txt").write_bytes("olá".encode("latin-1"))
    (tmp_path / "pasta").mkdir()
    assert ler_arquivo(tmp_path, "bin.dat") is None
    assert ler_arquivo(tmp_path, "latin.txt") is None
    assert ler_arquivo(tmp_path, "pasta") is None
    assert ler_arquivo(tmp_path, "nao-existe.txt") is None


def test_nao_segue_link_simbolico(tmp_path):
    (tmp_path / "alvo.txt").write_text("texto", encoding="utf-8")
    try:
        os.symlink(tmp_path / "alvo.txt", tmp_path / "link.txt")
    except OSError:
        pytest.skip("o sistema não permitiu criar link simbólico")
    assert ler_arquivo(tmp_path, "link.txt") is None


def test_ler_repositorio_conta_ignorados(criar_repo):
    pasta = criar_repo("r", {
        "a.py": "import os\n",
        "img.png": b"\x89PNG\x00\x01",
        "velho.txt": "olá".encode("latin-1"),
    })
    leitura = ler_repositorio(pasta)
    assert leitura.arquivos == [("a.py", "import os\n")]
    assert leitura.ignorados == 2
