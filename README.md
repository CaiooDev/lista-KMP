# Motor de busca KMP

Ferramenta de linha de comando que cadastra repositórios públicos do GitHub, mantém cópias locais e localiza **todas** as ocorrências de uma cadeia de caracteres nos arquivos de texto versionados. A busca usa o algoritmo de Knuth-Morris-Pratt (KMP) ou a busca ingênua, e os dois são comparados pelo número de comparações entre caracteres.

O relatório técnico (descrição da solução, análise de complexidade, metodologia, resultados e discussão) está em [relatorio/relatorio.pdf](relatorio/relatorio.pdf), e o texto-fonte dele em [relatorio/relatorio.md](relatorio/relatorio.md).

## Requisitos

- Python 3.15 ou mais recente
- Git no `PATH`
- Acesso à Internet só para cadastrar repositórios (`add`). A busca funciona offline.

## Instalação

Com o [uv](https://docs.astral.sh/uv/):

```powershell
uv venv
uv pip install -r requirements.txt
```

Ou com o `venv` do Python:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

O programa em si não tem dependências. O `requirements.txt` instala só o `pytest`, usado nos testes.

## Uso

Rode os comandos na raiz do projeto com o Python do ambiente virtual (`.venv\Scripts\python.exe`, ou só `python` com o ambiente ativado):

```powershell
python busca.py add https://github.com/pallets/flask https://github.com/psf/requests
python busca.py list
python busca.py search "import os" --algorithm kmp
python busca.py search "import os" --algorithm naive
```

- **`add <url> [<url> ...]`:** clona com `git clone --depth 1` e cadastra. URL inválida, repositório já cadastrado ou falha de clone geram uma mensagem de erro, e o cadastro existente fica como estava.
- **`list`:** mostra os repositórios cadastrados, com URL e commit.
- **`search <padrão> [--algorithm kmp|naive]`:** busca literal, com distinção entre maiúsculas e minúsculas, em todo o corpus local. O algoritmo padrão é o `kmp`. Padrão vazio ou com quebra de linha é rejeitado (código de saída 2). Se o padrão começar com `-`, use `--` antes dele: `python busca.py search -- "-x"`.

Formato de cada ocorrência: `dono/nome:caminho:linha:coluna: conteúdo da linha`, com linha e coluna contadas a partir de 1 (a coluna em caracteres Unicode). Ao final aparecem os totais por arquivo, por repositório (inclusive zero) e geral, os arquivos pesquisados e ignorados e as comparações de pré-processamento e de busca.

O cadastro (`dados/cadastro.json`) e as cópias (`dados/repos/`) ficam em `dados/`, que não é versionada.

## Testes

```powershell
python -m pytest
```

Os testes cobrem todas as situações do item 7 do enunciado, além do cadastro, da leitura e da CLI, e não acessam a Internet. O `pytest` está configurado (em `pyproject.toml`) para só coletar `tests/`: nenhum código dos repositórios clonados é executado.

## Experimentos

```powershell
python experimentos/experimento.py
```

O script cadastra os repositórios de `experimentos/repos.json` que faltarem, fixa cada um no commit registrado, executa as séries de experimentos (variação de m e de N) e grava os resultados em `experimentos/resultados/`: CSV, tabelas em `resumo.md` e gráficos em SVG. Ele também confere que os dois algoritmos produzem exatamente o mesmo conjunto de ocorrências.

## Estrutura

```
busca.py              ponto de entrada da CLI
motor/
  algoritmos.py       busca ingênua e KMP (contrato comum, contagem de comparações)
  corpus.py           URL, clone, cadastro (add / list)
  leitura.py          git ls-files e filtro de arquivos de texto UTF-8
  pesquisa.py         consulta no corpus, linha/coluna, totais
  saida.py            formatação dos resultados
  cli.py              comandos add, list e search
tests/                testes automatizados (pytest)
experimentos/         script de experimentos, gráficos e resultados
relatorio/            relatório técnico
dados/                cadastro e clones (fora da entrega)
```
