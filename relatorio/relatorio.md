# Motor de busca em repositórios do GitHub: KMP e busca ingênua

Relatório técnico

Aluno: Caio Duarte

## 1. Introdução

Desenvolvi uma ferramenta de linha de comando que cadastra repositórios do GitHub, mantém uma cópia local e procura todas as ocorrências de um texto nos arquivos. A busca pode usar o algoritmo ingênuo ou o KMP, e comparei os dois pelo número de comparações entre caracteres.

## 2. Solução

O código está em Python e foi dividido em módulos:

- algoritmos.py: busca ingênua e KMP;
- corpus.py: cadastro e clone dos repositórios (git clone --depth 1);
- leitura.py: lista os arquivos com git ls-files e lê os de texto;
- pesquisa.py: faz a busca em todos os arquivos e calcula linha e coluna;
- saida.py e cli.py: mostram o resultado e tratam os comandos add, list e search.

Os dois algoritmos têm as mesmas funções: preprocessar(padrão) e buscar(texto). Cada comparação entre caracteres é contada. No KMP, a tabela de prefixos é calculada uma vez por busca e usada em todos os arquivos. Padrão vazio ou com quebra de linha é recusado.

O cadastro fica salvo em um arquivo JSON, então não é preciso clonar de novo nem usar a internet na busca. Se um clone falha, o cadastro não muda. Arquivos binários ou que não estão em UTF-8 são ignorados e contados.

Cada resultado aparece como repositório:arquivo:linha:coluna: linha, com linha e coluna começando em 1. No final aparecem os totais por arquivo, por repositório e geral, além dos arquivos pesquisados e ignorados.

## 3. Análise de complexidade

Usei m para o tamanho do padrão, k para o número de arquivos, N para o total de caracteres de todos os arquivos e z para o número de ocorrências.

**Ingênuo.** Não tem pré-processamento. Em cada posição do texto, compara até m caracteres. No pior caso são cerca de m·N comparações, ou seja, O(m·N). Usa memória O(1).

**KMP.** Montar a tabela custa O(m) tempo e O(m) memória, com no máximo 2m comparações. A busca nunca volta no texto, então faz no máximo 2N comparações, O(N). Como a tabela é feita uma vez só, o total é O(m + N). Se ela fosse refeita em cada arquivo, seria O(k·m + N).

**Outros custos.** Ler e decodificar os arquivos custa O(N). Achar linha e coluna custa O(N + z), e só é feito nos arquivos com resultado. Mostrar as z ocorrências custa O(z) linhas. Esses custos são iguais para os dois algoritmos. A diferença entre eles está só na busca.

## 4. Metodologia

Usei três repositórios públicos de Python, clonados com --depth 1:

| Repositório | Commit | Arquivos | Caracteres |
|---|---|---|---|
| github.com/pallets/flask | 49943b5a94413a530761350f04e896f76e8d620e | 231 | 1.483.620 |
| github.com/psf/requests | 76dfda3dbbe33933fa68700320ad889a3b97aa6a | 122 | 1.566.707 |
| github.com/pallets/click | 08b803cf32ceb2ae6a772c62d5da42757a897d44 | 177 | 1.604.787 |
| Total | | 530 | 4.655.114 |

Escolhi padrões frequentes (mais de 1000 ocorrências), raros (1 a 100) e ausentes (0), e também sequências de espaços, que aparecem muito na indentação. Cada grupo tem padrões com m = 2, 4, 8, 16 e 32.

Fiz duas séries de testes:

- variando m: corpus inteiro, todos os padrões;
- variando N: 20%, 40%, 60%, 80% e 100% dos arquivos, escolhidos com semente fixa.

Medi só o número de comparações, sem tempo. Em cada teste, conferi se os dois algoritmos acharam exatamente as mesmas ocorrências. Para repetir, basta rodar python experimentos/experimento.py.

Os gráficos e as tabelas completas ficam em experimentos/resultados/.

## 5. Resultados

Variando m, com o corpus inteiro (N = 4.655.114). Os valores são números de comparações; a tabela completa está em experimentos/resultados/.

| Grupo | Padrão | m | Ocorrências | Ingênuo | KMP pré | KMP busca |
|---|---|---|---|---|---|---|
| frequente | if | 2 | 4.557 | 4.782.607 | 1 | 4.778.568 |
| frequente | "    def " | 8 | 3.018 | 6.219.163 | 10 | 5.345.301 |
| frequente | 32 hífens | 32 | 1.808 | 4.910.404 | 31 | 4.748.251 |
| raro | zq | 2 | 6 | 4.658.899 | 1 | 4.659.411 |
| raro | import o | 8 | 71 | 4.798.893 | 7 | 4.783.052 |
| raro | from __future__ import annotatio | 32 | 63 | 4.718.372 | 32 | 4.721.812 |
| ausente | §§ | 2 | 0 | 4.654.597 | 1 | 4.655.115 |
| ausente | kmpx_abs | 8 | 0 | 4.672.802 | 7 | 4.676.436 |
| ausente | padrao_ausente_no_corpus_inteiro | 32 | 0 | 4.738.988 | 32 | 4.739.311 |
| espaços | 2 espaços | 2 | 341.630 | 5.358.693 | 1 | 5.017.581 |
| espaços | 8 espaços | 8 | 87.894 | 6.646.425 | 7 | 5.271.315 |
| espaços | 32 espaços | 32 | 1.031 | 7.005.448 | 31 | 5.357.872 |

Variando N:

| Padrão | Arquivos | N | Ocorrências | Ingênuo | KMP pré | KMP busca |
|---|---|---|---|---|---|---|
| self | 106 | 980.221 | 1.367 | 1.024.166 | 3 | 1.015.601 |
| self | 318 | 2.271.170 | 2.779 | 2.380.967 | 3 | 2.360.398 |
| self | 530 | 4.655.114 | 4.307 | 4.856.175 | 3 | 4.823.552 |
| raise ValueError | 106 | 980.221 | 10 | 1.016.179 | 17 | 1.014.439 |
| raise ValueError | 318 | 2.271.170 | 22 | 2.362.287 | 17 | 2.358.683 |
| raise ValueError | 530 | 4.655.114 | 46 | 4.817.818 | 17 | 4.805.186 |
| naive_vs_kmp_xyz | 106 | 980.221 | 0 | 1.011.307 | 15 | 1.010.905 |
| naive_vs_kmp_xyz | 318 | 2.271.170 | 0 | 2.350.361 | 15 | 2.350.059 |
| naive_vs_kmp_xyz | 530 | 4.655.114 | 0 | 4.787.578 | 15 | 4.787.699 |
| 8 espaços | 106 | 980.221 | 25.272 | 1.507.068 | 7 | 1.133.304 |
| 8 espaços | 318 | 2.271.170 | 55.030 | 3.503.917 | 7 | 2.645.194 |
| 8 espaços | 530 | 4.655.114 | 87.894 | 6.646.425 | 7 | 5.271.315 |

Em todos os testes, os dois algoritmos acharam as mesmas ocorrências.

## 6. Discussão

Na maioria dos casos, os dois algoritmos fizeram quase o mesmo número de comparações, perto de N. Isso acontece porque, em código real, o primeiro caractere do padrão costuma não bater logo, então o ingênuo quase nunca chega no pior caso m·N.

O KMP foi melhor nos padrões de espaços. Na indentação, o ingênuo compara os mesmos espaços várias vezes, e o KMP não. Com 32 espaços, o ingênuo fez cerca de 31% mais comparações.

O KMP nem sempre ganhou. Em alguns padrões raros ou ausentes, ele fez um pouco mais de comparações (menos de 0,1%). Isso acontece porque o ingênuo para de testar m − 1 caracteres antes do fim de cada arquivo, e o KMP lê o arquivo até o fim.

Variando N, o número de comparações cresceu de forma linear nos dois algoritmos, como a análise prevê. O pré-processamento do KMP custou no máximo 32 comparações por busca, porque a tabela é feita uma vez só.

## 7. Testes

O projeto tem 88 testes automáticos (python -m pytest). Eles cobrem todos os casos pedidos: texto vazio, padrão maior que o texto, padrão vazio, padrão igual ao texto, padrão de um caractere, ocorrências sobrepostas, prefixos repetidos, padrão ausente, maiúsculas e minúsculas, espaços, pontuação e acentos, e arquivos e repositórios diferentes.

## 8. Conclusão

Os dois algoritmos sempre acharam os mesmos resultados. Na teoria, o KMP é O(m + N) e o ingênuo é O(m·N) no pior caso. Na prática, com código real, os dois ficaram parecidos, e o KMP só foi bem melhor em padrões repetitivos, como os espaços de indentação.
