# Motor de busca KMP

Motor de busca de padrões em texto baseado no algoritmo Knuth-Morris-Pratt.

## Estrutura

```
busca.py          ponto de entrada
motor/
  algoritmos.py   Fase 1: algoritmos de casamento
  corpus.py       Fase 3: corpus
  leitura.py      Fase 4: leitura de arquivos
  pesquisa.py     Fase 5: pesquisa
  saida.py        Fase 6: saída
  cli.py          Fase 6: linha de comando
tests/            testes (pytest)
experimentos/     experimentos e medições
relatorio/        relatório
dados/            clones e cadastro (fora da entrega)
```

## Como rodar

```powershell
.venv\Scripts\activate
pip install -r requirements.txt
python busca.py
```

## Testes

```powershell
python -m pytest
```
