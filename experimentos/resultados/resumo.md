# Resultados dos experimentos

Gerado por `python experimentos/experimento.py`. Em todas as configurações, os dois algoritmos produziram exatamente o mesmo conjunto de ocorrências (repositório, arquivo, posição).

## Corpus

| Repositório | URL | Commit | Arquivos pesquisados | Arquivos ignorados | Caracteres |
|---|---|---|---|---|---|
| pallets/flask | https://github.com/pallets/flask | 49943b5a94413a530761350f04e896f76e8d620e | 231 | 5 | 1.483.620 |
| psf/requests | https://github.com/psf/requests | 76dfda3dbbe33933fa68700320ad889a3b97aa6a | 122 | 8 | 1.566.707 |
| pallets/click | https://github.com/pallets/click | 08b803cf32ceb2ae6a772c62d5da42757a897d44 | 177 | 2 | 1.604.787 |
| **Total** |  |  | 530 | 15 | 4.655.114 |

## Série m (corpus completo)

| Categoria | Padrão | m | Ocorrências | Ingênuo pré | Ingênuo busca | KMP pré | KMP busca | Ingênuo/KMP |
|---|---|---|---|---|---|---|---|---|
| frequente | if | 2 | 4.557 | 0 | 4.782.607 | 1 | 4.778.568 | 1.0008 |
| frequente | self | 4 | 4.307 | 0 | 4.856.175 | 3 | 4.823.552 | 1.0068 |
| frequente | ␣␣␣␣def␣ | 8 | 3.018 | 0 | 6.219.163 | 10 | 5.345.301 | 1.1635 |
| frequente | 16 × '-' | 16 | 4.747 | 0 | 4.873.160 | 15 | 4.745.547 | 1.0269 |
| frequente | 32 × '-' | 32 | 1.808 | 0 | 4.910.404 | 31 | 4.748.251 | 1.0341 |
| rara | zq | 2 | 6 | 0 | 4.658.899 | 1 | 4.659.411 | 0.9999 |
| rara | TODO | 4 | 7 | 0 | 4.667.160 | 3 | 4.668.578 | 0.9997 |
| rara | import o | 8 | 71 | 0 | 4.798.893 | 7 | 4.783.052 | 1.0033 |
| rara | raise ValueError | 16 | 46 | 0 | 4.817.818 | 17 | 4.805.186 | 1.0026 |
| rara | from __future__ import annotatio | 32 | 63 | 0 | 4.718.372 | 32 | 4.721.812 | 0.9993 |
| ausente | §§ | 2 | 0 | 0 | 4.654.597 | 1 | 4.655.115 | 0.9999 |
| ausente | Flsk | 4 | 0 | 0 | 4.660.321 | 3 | 4.660.540 | 1.0 |
| ausente | kmpx_abs | 8 | 0 | 0 | 4.672.802 | 7 | 4.676.436 | 0.9992 |
| ausente | naive_vs_kmp_xyz | 16 | 0 | 0 | 4.787.578 | 15 | 4.787.699 | 1.0 |
| ausente | padrao_ausente_no_corpus_inteiro | 32 | 0 | 0 | 4.738.988 | 32 | 4.739.311 | 0.9999 |
| repetitivo | 2 espaços | 2 | 341.630 | 0 | 5.358.693 | 1 | 5.017.581 | 1.068 |
| repetitivo | 4 espaços | 4 | 228.402 | 0 | 5.982.868 | 3 | 5.130.807 | 1.1661 |
| repetitivo | 8 espaços | 8 | 87.894 | 0 | 6.646.425 | 7 | 5.271.315 | 1.2609 |
| repetitivo | 16 espaços | 16 | 10.754 | 0 | 6.957.236 | 15 | 5.348.399 | 1.3008 |
| repetitivo | 32 espaços | 32 | 1.031 | 0 | 7.005.448 | 31 | 5.357.872 | 1.3075 |

## Série N (amostras com semente 2026)

| Padrão | Fração | Arquivos | N (caracteres) | Ocorrências | Ingênuo busca | KMP pré | KMP busca | Ingênuo/KMP |
|---|---|---|---|---|---|---|---|---|
| self | 0.2 | 106 | 980.221 | 1.367 | 1.024.166 | 3 | 1.015.601 | 1.0084 |
| self | 0.4 | 212 | 1.691.209 | 2.034 | 1.772.292 | 3 | 1.757.253 | 1.0086 |
| self | 0.6 | 318 | 2.271.170 | 2.779 | 2.380.967 | 3 | 2.360.398 | 1.0087 |
| self | 0.8 | 424 | 3.158.199 | 3.658 | 3.307.085 | 3 | 3.280.496 | 1.0081 |
| self | 1.0 | 530 | 4.655.114 | 4.307 | 4.856.175 | 3 | 4.823.552 | 1.0068 |
| raise ValueError | 0.2 | 106 | 980.221 | 10 | 1.016.179 | 17 | 1.014.439 | 1.0017 |
| raise ValueError | 0.4 | 212 | 1.691.209 | 19 | 1.758.126 | 17 | 1.755.238 | 1.0016 |
| raise ValueError | 0.6 | 318 | 2.271.170 | 22 | 2.362.287 | 17 | 2.358.683 | 1.0015 |
| raise ValueError | 0.8 | 424 | 3.158.199 | 39 | 3.277.752 | 17 | 3.273.356 | 1.0013 |
| raise ValueError | 1.0 | 530 | 4.655.114 | 46 | 4.817.818 | 17 | 4.805.186 | 1.0026 |
| naive_vs_kmp_xyz | 0.2 | 106 | 980.221 | 0 | 1.011.307 | 15 | 1.010.905 | 1.0004 |
| naive_vs_kmp_xyz | 0.4 | 212 | 1.691.209 | 0 | 1.749.347 | 15 | 1.748.954 | 1.0002 |
| naive_vs_kmp_xyz | 0.6 | 318 | 2.271.170 | 0 | 2.350.361 | 15 | 2.350.059 | 1.0001 |
| naive_vs_kmp_xyz | 0.8 | 424 | 3.158.199 | 0 | 3.263.625 | 15 | 3.263.223 | 1.0001 |
| naive_vs_kmp_xyz | 1.0 | 530 | 4.655.114 | 0 | 4.787.578 | 15 | 4.787.699 | 1.0 |
| 8 espaços | 0.2 | 106 | 980.221 | 25.272 | 1.507.068 | 7 | 1.133.304 | 1.3298 |
| 8 espaços | 0.4 | 212 | 1.691.209 | 41.439 | 2.592.086 | 7 | 1.963.886 | 1.3199 |
| 8 espaços | 0.6 | 318 | 2.271.170 | 55.030 | 3.503.917 | 7 | 2.645.194 | 1.3246 |
| 8 espaços | 0.8 | 424 | 3.158.199 | 69.864 | 4.739.695 | 7 | 3.651.233 | 1.2981 |
| 8 espaços | 1.0 | 530 | 4.655.114 | 87.894 | 6.646.425 | 7 | 5.271.315 | 1.2609 |

## Gráficos

![comparacoes_por_m_frequente.svg](graficos/comparacoes_por_m_frequente.svg)
![comparacoes_por_m_rara.svg](graficos/comparacoes_por_m_rara.svg)
![comparacoes_por_m_ausente.svg](graficos/comparacoes_por_m_ausente.svg)
![comparacoes_por_m_repetitivo.svg](graficos/comparacoes_por_m_repetitivo.svg)
![comparacoes_por_N.svg](graficos/comparacoes_por_N.svg)
![comparacoes_por_N_repetitivo.svg](graficos/comparacoes_por_N_repetitivo.svg)
