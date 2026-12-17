# Comparação dos modelos do Oracle

[Abrir e selecionar o modelo no painel](https://brun0simoes.github.io/oracle/#modelos) · [Gerar jogos](https://brun0simoes.github.io/oracle/) · [Protocolo](PROTOCOLO.md)

Use o nome da linha no painel para preencher **Modelo**. Ajuste **Jogos** e **Dezenas por jogo** e clique em **Gerar jogos**. O padrão continua sendo V3.2. Modelos diferentes podem chegar à mesma cartela. O painel respeita o histórico do navegador, inclusive ao trocar de modelo. A opção Aleatório usa amostragem uniforme entre combinações ainda disponíveis.

## Comparação histórica com apostas simples

Na Mega, as colunas 4+ contam concursos com ao menos uma quadra em 1.942 regulares e nos 971 finais. A coluna Viradas mostra a maior pontuação de um bilhete nas 17 edições de 2009 a 2025. Na Lotofácil, as colunas 13+ contam concursos entre 3.825 sorteios e nos últimos mil do teste. A coluna 11+ abrange todos os 3.825.

Cada modelo usa a mesma quantidade de jogos por concurso, oito na Mega e dez na Lotofácil. Cada data usa somente datas anteriores no treino. As novas gerações usam a base mais recente disponível. A tabela congela a comparação nos concursos 3099 e 3855 para manter os recortes anteriores.

| Modelo | Mega 4+ | Final 4+ | Viradas máx. | Loto 13+ | Final 13+ | Loto 11+ |
|---|---:|---:|---:|---:|---:|---:|
| V3.2 | 6 | 2 | 3 | 71 | 15 | 2595 |
| V3.1 | 9 | 6 | 3 | 59 | 12 | 2923 |
| Troca local | 6 | 2 | 3 | 75 | 17 | 2602 |
| Revisão | 6 | 2 | 3 | 74 | 15 | 2600 |
| Recuperação | 8 | 5 | 3 | 57 | 12 | 2877 |
| V3.0 | 9 | 5 | 3 | 58 | 12 | 3019 |
| Cobertura | 3 | 2 | 3 | 63 | 12 | 3004 |
| Sem suspensão | 3 | 1 | 3 | 64 | 12 | 3032 |
| Base | 6 | 2 | 3 | 62 | 10 | 2584 |
| Corte V3 | 7 | 2 | 3 | 70 | 17 | 2597 |
| Corte aleatório V3 | 12 | 4 | 3 | 53 | 19 | 2593 |
| Consenso | 6 | 2 | 3 | 58 | 13 | 2578 |
| Memória | 7 | 3 | 3 | 70 | 14 | 2597 |
| Resgate | 5 | 1 | 3 | 58 | 14 | 2618 |
| Livre | 5 | 3 | 2 | 57 | 10 | 2812 |
| Sem memória | 8 | 5 | 3 | 63 | 12 | 2942 |
| Bayes | 5 | 5 | 3 | 63 | 24 | 2558 |
| Ridge residual | 11 | 5 | 3 | 67 | 16 | 2576 |
| Rede neural | 3 | 2 | 3 | 58 | 9 | 2587 |
| XGBoost | 7 | 2 | 3 | 55 | 13 | 2574 |
| Athon | 4 | 2 | 3 | 54 | 13 | 2602 |
| Adaptativo | 4 | 2 | 2 | 62 | 10 | 2584 |
| Poda por erro | 9 | 1 | 2 | 47 | 12 | 2628 |
| Genético | 6 | 5 | 3 | 66 | 18 | 2853 |
| Recozimento | 6 | 3 | 3 | 61 | 14 | 2905 |
| Popularidade | 5 | 4 | 3 | 45 | 8 | 2512 |
| Condicional | 4 | 0 | 3 | 50 | 12 | 1381 |
| Média aleatória | 6,75 | 3,38 | — | 56,68 | 14,82 | — |

O corte aleatório V3 usa uma seleção casual de exclusões sobre uma ordem adaptativa. A média aleatória considera cartelas inteiras sorteadas sem bilhetes repetidos. As faixas centrais de 95% em 100 mil séries foram 2–12 na Mega regular e 42–72 na Lotofácil. O painel permite consultar também bilhetes de pontuação exata e baixar os máximos por concurso.

### O que dá para concluir

A liderança muda por período. Na Lotofácil, Troca local atingiu 75 vezes a meta no histórico completo e 17 no trecho final. Bayes atingiu 63 e 24. A V3.1 conseguiu seis quadras na metade final da Mega. Nenhum método atingiu quatro pontos nas Viradas. As 27 tentativas compartilham dados, e o período final já foi examinado. Escolher o maior total depois do teste introduz viés. A comparação serve para acompanhamento prospectivo. As técnicas de [validação com origem móvel](https://otexts.com/fpp3/tscv.html) e o estudo de [White sobre seleção entre muitas alternativas](https://users.ssc.wisc.edu/~behansen/718/White2000.pdf) orientam essa interpretação.

## Experimento de cobertura

O [estudo de Cushing e Stewart](https://arxiv.org/abs/2307.12430) resolve um problema de cobertura da loteria britânica. Adotamos a ideia de medir quantos resultados um conjunto de bilhetes cobre. As regras e os números foram recalculados para as modalidades brasileiras. Nenhuma garantia britânica se aplica aqui.

O modelo **Cobertura** ordena as dezenas pela mediana das posições de Bayes, Ridge residual, rede neural, XGBoost, Athon e Adaptativo. Desempata pela média e pela dezena. Na Mega distribui as primeiras 48 em oito bilhetes sem interseção. Na Lotofácil mantém seis aparições de cada dezena e interseções de oito ou nove por par de bilhetes. O [otimizador](v32/otimizar.py) examinou 65 grades com trocas que preservam essas restrições. Avaliou todas as 3.268.760 combinações possíveis em cada grade sem consultar os resultados históricos. Priorizou 11+ mantendo a cobertura de 13+ e sem reduzir a de 12+.

| Resultados cobertos | Grade equilibrada anterior | Nova grade | Diferença |
|---|---:|---:|---:|
| 11+ | 2.563.957 | 2.564.780 | +823 |
| 12+ | 588.761 | 588.762 | +1 |
| 13+ | 48.760 | 48.760 | 0 |
| 15 | 10 | 10 | 0 |

O ganho de 11+ equivale a aproximadamente 0,025 ponto percentual. A nova grade não aumentou a chance de 13+ nem de 15 pontos. Os resultados históricos também dependem da ordem das dezenas. A opção é experimental.

## Ampliação de bilhetes

A [Mega-Sena](https://loterias.caixa.gov.br/Paginas/Mega-Sena.aspx) permite 6–20 dezenas e a [Lotofácil](https://loterias.caixa.gov.br/Paginas/Lotofacil.aspx) permite 15–20. O custo é o número de bilhetes multiplicado pelo número de subconjuntos simples de cada um e pelo preço unitário de referência (R$ 6,00 e R$ 3,50, respectivamente). Os preços foram consultados em 17/12/2026. Confirme o preço oficial antes de apostar.

O primeiro ciclo tenta conservar as dezenas do bilhete de origem. As variações seguintes preservam parcialmente uma âncora do modelo escolhido e respeitam seus vetos. O gerador minimiza uma pontuação com a maior interseção anterior, o uso médio no lote, a carga dos últimos 15 lotes e o logaritmo na base dois de um mais a soma das combinações simples compartilhadas com cada bilhete anterior. Preservar a âncora reduz a pontuação. Em caso de esgotamento, o gerador busca combinações inéditas no conjunto permitido. Escolhas aleatórias são um controle sem otimização.

Em lotes ampliados de até 12 jogos o painel mede a união exata por inclusão-exclusão. A comparação abaixo usa 200 sementes fixas e as mesmas cartelas de origem V3.2, sem histórico pessoal, com corte 3099 da Mega e 3856 da Lotofácil. Cada célula das duas últimas colunas é uma média de combinações simples distintas. A referência completa as mesmas dezenas originais uniformemente, mantendo os vetos e evitando jogos idênticos.

| Lote | Simples pagas | Ampliação aleatória | Ampliação otimizada |
|---|---:|---:|---:|
| Mega 8 × 8 | 224 | 224 | 224 |
| Mega 8 × 12 | 7.392 | 7.391,83 | 7.392 |
| Mega 8 × 20 | 310.080 | 308.930,55 | 309.865,81 |
| Lotofácil 10 × 16 | 160 | 160 | 160 |
| Lotofácil 10 × 18 | 8.160 | 8.145,82 | 8.158,67 |
| Lotofácil 10 × 20 | 155.040 | 138.075,43 | 144.110,08 |

Cobertura maior significa menos combinações pagas em duplicidade, sem prever quais dezenas sairão. Os resultados não demonstram lucro nem uma vantagem preditiva. Não atribua às apostas ampliadas os acertos observados nas cartelas simples.

Para reproduzir, execute `node tests/cobertura.mjs` com os JSON deste commit. Para refazer a busca da grade no ambiente Python preparado, execute `python -m v32.otimizar`. O comando `python -m v32 --offline --recalcular` reconstrói as previsões com o histórico disponível. Mudar a base pode alterar as medidas de ampliação.
