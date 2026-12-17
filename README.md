# Oracle 3.5

[**Comparar os modelos e escolher no painel**](https://brun0simoes.github.io/oracle/#modelos) · [Tabela completa no GitHub e pesquisa de cobertura](MODELOS.md)

[Abrir o gerador](https://brun0simoes.github.io/oracle/) · [Análise do modelo](https://brun0simoes.github.io/oracle/#analise) · [Protocolo do experimento](PROTOCOLO.md) · [Execuções da atualização](https://github.com/Brun0Simoes/oracle/actions/workflows/pages.yml)

Aplicação em português para montar jogos simples da Mega da Virada e da Lotofácil, auditar as decisões e comparar estratégias em sorteios passados. O histórico serve para estudar hipóteses. Em sorteios uniformes, qualquer conjunto de bilhetes distintos do mesmo tamanho tem a mesma probabilidade de prêmio máximo. Não há garantia de prêmio nem demonstração de retorno financeiro.

## O que a V3.5 mudou

A primeira geração usa a V3.5. Se já houver lotes neste navegador, escolha **V3.5** no gerador. A aba **Análise** exibe a estratégia escolhida, os ganhos e perdas e as modificações consideradas. O botão **Histórico da V3.5** exporta as decisões e os bilhetes por concurso. Estão disponíveis 47 estratégias na Mega e 60 na Lotofácil, além de Aleatório em cada modalidade.

A versão automática toma como referência a V3.3 na Mega e a Troca local na Lotofácil. Só muda com saldo favorável em dois períodos. As cinco variantes podem ser selecionadas diretamente para estudar cada decisão.

| Estratégia | Mega regular 4+ de 1.942 | Lotofácil 13+ de 3.825 |
|---|---:|---:|
| V3.5 automática | 11 | 74 |
| Bilhete 3.5 | 13 | 75 |
| Ajuste 3.5 | 12 | 75 |
| Confirmação 3.5 | 12 | 75 |
| Dezena 3.5 | 12 | 66 |
| Janela 3.5 | 10 | 67 |
| V3.4 | 10 | 61 |
| V3.3 | 12 | 54 |
| V3.2 | 6 | 71 |
| V3.1 | 9 | 59 |
| Troca local | 6 | 75 |
| Média aleatória | 6,75 | 56,68 |

Na Mega, Bilhete 3.5 ganhou uma quadra sobre a V3.3. Na Lotofácil, o melhor total entre as novas estratégias empatou com a Troca local. A versão automática ficou um concurso abaixo das duas referências. Nenhuma variante conseguiu quadra nas 17 Viradas. A busca entre várias alternativas aumenta a chance de um destaque casual.

Consulte [a tabela completa, os recortes e os testes da V3.5](MODELOS.md). Com o Docker em execução, rode `docker compose exec oracle python -m v32.comparar35` para ver o confronto pareado e os concursos posteriores à base usada no desenvolvimento.

## Usar pelo navegador

1. Escolha a modalidade. A primeira abertura salva a cartela padrão com 8 jogos de 6 dezenas ou 10 jogos de 15 dezenas. Confira o número e a data do concurso usado como base.
2. Em **Modelos**, escolha o período e clique no nome de uma estratégia ou use a lista no gerador. Defina de 1 a 1.000 jogos e, separadamente, de 6 a 20 dezenas por jogo na Mega ou de 15 a 20 na Lotofácil. Confira o valor estimado e clique em **Gerar jogos**. O botão consulta a versão publicada antes de montar novas combinações. A escolha se aplica ao próximo lote.
3. Clique em uma dezena no mapa para consultar o motivo da sua classificação. Abra **Análise do modelo** para consultar vetos iniciais e finais, índices de risco, todas as trocas simuladas, critérios de recuperação e acertos por período. Baixe o relatório JSON do lote ou a auditoria histórica CSV.
4. Em **Histórico**, reabra lotes e acompanhe os acertos. A conferência considera o primeiro sorteio posterior ao corte e ao dia do registro em Brasília. Na Mega, considera apenas a próxima Virada disponível. O registro no próprio dia fica fora da conferência desse dia.

Os lotes ficam no IndexedDB do navegador. A mesma combinação em outra ordem conta como repetição. Uma transação por vez verifica o histórico e salva o lote, inclusive entre abas do mesmo site. Outros dispositivos, navegadores, perfis e endereços têm armazenamento separado. Limpar os dados do site apaga esse controle. Pessoas diferentes podem receber a mesma cartela padrão. Nenhuma aposta é comprada.

## Subir com Docker

Instale o Docker com Compose e inicie o Docker Desktop se estiver no Windows. Em um terminal, execute os comandos abaixo apenas para uma instalação nova.

```powershell
git clone https://github.com/Brun0Simoes/oracle.git
cd oracle
docker compose up -d --build
docker compose ps
```

Abra [localhost na porta 8086](http://127.0.0.1:8086). A porta é restrita ao computador local. Para mudar a porta no PowerShell, defina `$env:PORT="8087"` antes de subir. Para examinar o serviço use `docker compose logs --tail 50 oracle`. Para parar use `docker compose down`. O histórico dos concursos atualizado é mantido no volume `estado`. O histórico de jogos pessoais continua no navegador.

Para atualizar uma instalação existente, entre na pasta clonada e rode os comandos abaixo.

```powershell
git pull --ff-only
docker compose up -d --build
```

O serviço consulta os resultados da CAIXA na inicialização, a cada hora e nas requisições de dados, com intervalo mínimo de dois minutos por modalidade. Se encontrar concursos novos, valida numeração, datas e dezenas e recalcula os modelos antes de substituir o arquivo. Se a consulta falhar, preserva a última base e exibe um aviso. A primeira consulta após um concurso novo pode demorar.

## Publicar ou atualizar no GitHub Pages

Este repositório já tem o fluxo [Oracle Pages](.github/workflows/pages.yml). Para publicar outra cópia, selecione **Settings → Pages → Build and deployment → Source → GitHub Actions**. Em **Actions → Oracle Pages → Run workflow**, escolha a branch principal e execute. Acompanhe a etapa de publicação e abra o endereço do ambiente github-pages. Consulte a [documentação do Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

A cada envio para main ou execução manual, o GitHub recalcula as duas modalidades. Também verifica novos sorteios diariamente às 21h17, 22h17, 23h17, 00h17, 06h17, 12h17 e 18h17 de Brasília, sujeito à fila do Actions. Essas execuções automáticas só refazem o treino se houver novidade. O workflow restaura o histórico anterior do cache, valida e publica somente a pasta site. Em caso de falha no teste, a publicação anterior continua disponível.

O Pages serve arquivos estáticos. **Atualizar dados** busca a última versão publicada. Os visitantes não recebem credenciais para disparar um treino. Se o resultado acabou de sair, aguarde a publicação seguinte ou use a execução manual. O painel informa a base usada e sinaliza consultas com falha ou confirmação há mais de 24 horas. Os dados iniciais em dados/ são o histórico local do projeto até 15/12/2026. Novos concursos vêm dos serviços públicos da [Mega-Sena](https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena) e da [Lotofácil](https://servicebus2.caixa.gov.br/portaldeloterias/api/lotofacil).

A CAIXA pode recusar chamadas de servidores do GitHub. Quando isso ocorre, a aplicação consulta o [espelho comunitário](https://loteriascaixa-api.herokuapp.com/api). Confere a sequência e compara as datas e dezenas dos dez últimos concursos em comum. A tela identifica o uso do espelho. Se ele estiver atrasado ou divergir, a aplicação mantém o histórico anterior e avisa. Para publicar uma atualização feita no seu computador com acesso direto à CAIXA, use os comandos abaixo com acesso de escrita ao repositório. Confira o status da fonte antes de enviar.

```powershell
docker compose run --rm --build -v "${PWD}/site:/out" oracle python -m v32 --destino /out --recalcular
git add site/mega.json site/lotofacil.json
git commit -m "Atualiza histórico e cartelas"
git push origin main
```

## O que a versão 3.2 mede

A [classificação original](v3/previsao.py) combina frequência suavizada, regressão, rede neural, XGBoost e correção de resíduos. A [versão 3.1](v31/aprendiz.py) monitora os caminhos mesmo quando suspensos. A [versão 3.2](v32/motor.py) aprende com os vetos anteriores, simula a cobertura de todas as trocas individuais e pode recuperar um caminho suspenso. A troca local preserva a posição dos demais números nos jogos. Os blocos de sorteios de uma mesma data são avaliados antes de incorporar os resultados do dia.

O modo Cobertura busca ampliar o conjunto de resultados cobertos. Consulte a [comparação das grades, dos modelos e das ampliações](MODELOS.md).

O [gerador do navegador](site/gerador.mjs) respeita os vetos finais, compara candidatos, evita combinações repetidas e penaliza concentração no lote e uso excessivo nos últimos 15 lotes. As variações personalizadas têm sua própria explicação. Só a cartela padrão entra na comparação histórica. Gerar mais variações muda a distribuição e o controle de repetição. O modelo aprende com resultados observados, nunca com palpites gerados pelo usuário.

| Janela | Concursos | 3.2 | 3.1 | Troca local | Média de cartelas aleatórias |
|---|---:|---:|---:|---:|---:|
| Mega regular, 4+ | 1.942 | 6 | 9 | 6 | 6,75 |
| Mega regular, trecho final | 971 | 2 | 6 | 2 | 3,38 |
| Mega da Virada, 4+ | 17 | 0 | 0 | 0 | 0,06 |
| Lotofácil, 13+ | 3.825 | 71 | 59 | 75 | 56,68 |
| Lotofácil, trecho final | 1.000 | 15 | 12 | 17 | 14,82 |

Na Mega regular, a 3.2 fez cinco quadras e uma quina. Na Lotofácil, fez 70 jogos de 13 e um de 14. A revisão isolada reduziu os vetos errados da Mega de 1.180 para 1.179 e aumentou os da Lotofácil de 4.493 para 4.496. A recuperação substituiu a revisão em 20 concursos regulares e 238 da Lotofácil. A 3.2 não superou a troca local em nenhuma modalidade na contagem total de concursos na meta.

As faixas centrais de 95% em 100 mil séries aleatórias são 2–12 e 42–72. As janelas já foram examinadas em versões anteriores. A comparação é retrospectiva. Os resultados publicados em site/mega.json e site/lotofacil.json incluem os bilhetes padrão da 3.2 e as contagens por concurso.

## Reproduzir e testar

Rode estes comandos na pasta do repositório com Docker e Node.js 24. O primeiro refaz a análise a partir dos dados empacotados sem acessar a CAIXA e grava cópias em .run. Os demais testam as simulações, as cartelas empacotadas e o gerador.

```powershell
docker compose run --rm --build -v "${PWD}/.run:/out" oracle python -m v32 --offline --recalcular --destino /out
docker compose run --rm oracle python -m unittest discover -s tests -v
node --test tests/gerador.test.mjs
```

A fonte Inter é distribuída sob a [SIL Open Font License](site/LICENSE-inter.txt).
