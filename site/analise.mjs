import {$,pad,nums,tabela,csv,data} from './base.mjs'
import {descricao,rotulo,moeda} from './modelos.mjs'
import {historico35} from './v35.mjs'
function painel35(l){
 const s=l.seletor35
 if(!s)return ''
 const metodo=l.analise.metodo,base=rotulo(s.base)
 const regra=l.modelo==='V3.5'?'Após 100 concursos, a troca exige saldo acumulado de pelo menos +2 e saldo positivo nos últimos 250. Vence o maior saldo acumulado, com desempate pelo recente.':
   l.modelo==='Janela 3.5'?'Após 100 concursos, esta opção prioriza o maior saldo positivo dos últimos 250 e desempata pelo histórico total.':'Você escolheu esta alternativa diretamente. A classificação abaixo é informativa.'
 return `<section id="selecao35">
 <h2>Decisão da V3.5</h2>
 <div class="resumo35"><div>Referência<b>${base}</b></div><div>Estratégia usada<b>${rotulo(metodo)}</b></div><div>Resultados anteriores<b>${s.n.toLocaleString('pt-BR')}</b></div></div>
 <p>${regra} Um ganho ocorre quando apenas a alternativa chega a ${l.modalidade==='mega'?4:13}+ acertos. Na situação inversa, conta uma perda. Os empates valem zero.</p>
 ${tabela(['Alternativa','Ganhos','Perdas','Saldo total','Últimos 250','Apta na V3.5'],s.placar.map(p=>[p.nome,p.ganhos,p.perdas,p.saldo,p.recente,p.apto?'Sim':'Não']))}
 <p><b>Proposta de dezena</b> · ${s.troca.length?'Sairia '+pad(s.troca[0])+' e entraria '+pad(s.troca[1])+' em todos os jogos afetados, seguindo a classificação da V3.4.':'Nenhuma dezena de fora ficou mais bem colocada.'} ${metodo==='Dezena 3.5'&&s.troca.length?'Troca aplicada.':''}</p>
 <p><b>Proposta de bilhete</b> · ${s.bilhete.length?'O jogo '+pad(s.bilhete[0])+' da referência daria lugar ao jogo '+pad(s.bilhete[1])+' da V3.4. É a maior melhora na soma de posições entre as trocas que preservam a cobertura.':'Nenhuma troca melhorou a soma de posições preservando a cobertura.'} ${metodo==='Bilhete 3.5'&&s.bilhete.length?'Troca aplicada.':''}</p>
 ${metodo==='Ajuste 3.5'?'<p>O ajuste '+(s.linha?'mudou apenas o jogo '+pad(s.linha)+'.':'manteve a referência.')+'</p>':''}
 ${metodo==='Confirmação 3.5'?'<p>'+(s.confirma?'A V3.3 confirmou a troca de bilhete.':'Sem confirmação da V3.3, a cartela original foi mantida.')+'</p>':''}
 <p>A comparação vale para os ${l.modalidade==='mega'?8:10} jogos simples de referência. Ampliações e ajustes para evitar repetições podem mudar a cartela gerada.</p>
 </section>`
}
function painel34(l,med){
 const s=l.seletor
 if(!s)return ''
 const lider=l.modelo==='Líder 3.4',corrigir=l.modelo==='V3.4'
 return `<section id="selecao34"><h2>Seleção automática · ${s.total.toLocaleString('pt-BR')} resultados anteriores</h2>
 <p>${lider?'Apenas o primeiro modelo fornece os bilhetes deste lote.':'A V3.4 seleciona as quatro primeiras estratégias com cartelas diferentes. Os pesos são aplicados às dezenas e aos seus parceiros de jogo.'}</p>
 ${tabela(['Estratégia','Peso','Nota','Curto prazo','Longo prazo'],s.selecionados.map((x,i)=>[rotulo(x),((lider?Number(!i):s.pesos[i])*100).toFixed(0)+'%',...s.ranking.find(r=>r[0]===x).slice(1).map(med)]))}
 <p>Cada modelo recebe 1 ponto ao chegar a ${l.modalidade==='mega'?3:12} acertos, mais 5 ao atingir ${l.modalidade==='mega'?4:13} e mais 2 ao atingir ${l.modalidade==='mega'?5:14}. O saldo desconta a média dos concorrentes. A nota dá 40% ao prazo curto e 60% ao longo. O peso de cada resultado cai pela metade após 100 e 500 concursos, respectivamente.</p>
 <details><summary>Ver a classificação completa</summary>${tabela(['Modelo','Nota','Curto','Longo'],s.ranking.map(([x,...r])=>[rotulo(x),...r.map(med)]))}</details>
 ${lider?'':`<p>O consenso dos modelos recebe 80% do peso e a ordem da V3.3 recebe 20%. A grade distribui as dezenas por posição. ${corrigir?'A revisão elevou estas dezenas acima do quinto inferior da classificação · '+nums(s.voltam)+'.':'Esta opção ignora a revisão final.'} A revisão muda a ordem sem impor vetos.</p>
 <details><summary>Conferir posições e erros</summary>
 <p>Ordem inicial · ${nums(s.antes)}</p>
 ${corrigir?`<p>Ordem corrigida · ${nums(s.ordem)}</p><p>Para cada dezena no quinto inferior, comparamos presenças reais e esperadas em situações anteriores semelhantes. O bônus é o dobro do excesso dividido pelas observações mais 50, limitado entre 0 e 0,15. A memória tem meia-vida de 500 concursos.</p>
 ${tabela(['Dezena','Observações ponderadas','Excesso','Bônus'],s.revisao.map(([x,...r])=>[pad(x),...r.map(med)]))}`:''}</details>`}
 </section>`
}

export function analise(d,l){
 const a=l.analise,mega=d.modalidade==='mega',h=mega?4:13,q=mega?8:10
 const usados=l.jogos.flat(), esc=a.revisao
 const top=a.trocas.slice().sort((x,y)=>y[2]-y[3]-x[2]+x[3])
 const med=v=>v.toFixed(3).replace('.',',')
 const so=a.recuperado,m=l.modelo||'V3.2',nome=rotulo(m),modo32=m==='V3.2'
 const variacao=l.jogos.length!==l.referencia
 const txtCusto=l.estimativa?' · '+moeda(l.estimativa.custo)+' estimados':''
 const espelho=modo32?'':'<p>Os diagnósticos de risco, revisão e recuperação abaixo permitem comparar com a V3.2. Apenas as regras de <b>'+nome+'</b> e seus vetos indicados acima valem neste lote.</p>'
 return `<div class="detail"><article><div class="flex"><h2>Como os jogos foram montados</h2><button id="rel">Baixar relatório</button></div>
 <p><b>${nome}</b> · ${l.jogos.length} jogos de ${l.jogos[0].length} dezenas${txtCusto} · ${data(l.instante)} · Base ${l.corte}.</p>
 <p>${descricao[m]} Caminho aplicado <b>${rotulo(a.metodo)}</b>. Vetos do lote <b>${nums(a.vetos)}</b>.</p>
 ${l.originais?.length?'<details><summary>Cartela original do modelo</summary>'+tabela(['Jogo','Dezenas'],l.originais.map((j,i)=>[pad(i+1),nums(j)]))+'</details>':''}
 ${l.calibracao?`<details open><summary>Calibração das posições</summary>
 <p>Da esquerda para a direita, cada faixa reúne 20% das dezenas, começando pelas primeiras no ranking. Os números são desvios em pontos percentuais em relação à taxa uniforme. Cada novo concurso reduz o peso dos anteriores em 0,5%. A estimativa inclui o equivalente a 100 concursos uniformes para reduzir oscilações.</p>
 ${tabela(['Previsor','1ª','2ª','3ª','4ª','5ª'],l.calibracao.desvios.map((r,i)=>[['Bayes','Ridge residual','Rede neural','XGBoost','Athon','Adaptativo'][i],...r.map(x=>med(x*100))]))}
 <p>A nota combina 80% da média dos desvios com 20% do consenso das posições ajustado à escala dos desvios. A nota serve para ordenar as dezenas e não representa uma chance de acerto.</p>
 <p>Ordem aplicada · ${nums(l.calibracao.ordem)}</p>
 ${m==='V3.3'?'<p>A V3.3 usa blocos predefinidos para os primeiros jogos de cada tamanho. Se houver repetição com o histórico ou sobrarem jogos a preencher, o gerador busca variações.</p>':''}</details>`:''}
 ${painel35(l)}
 ${painel34(l,med)}
 ${espelho}
 <p>A comparação lê todos os concursos anteriores da modalidade${mega?', incluindo os regulares da Mega-Sena. A Mega da Virada é avaliada à parte':''}. Compara frequência suavizada, regressão, rede neural, XGBoost, combinação de correções e média adaptativa. Os pesos mudam conforme o erro dos modelos após cada resultado confirmado.</p></article>
 <article><h2>1. Quais dezenas poderiam ter sido descartadas por engano?</h2>
 <p>Vetos iniciais da V3.2 <b>${nums(a.iniciais)}</b>. A troca local retira as últimas dezenas na classificação das previsões corrigidas e só preenche as vagas. Quanto menor a posição abaixo, mais próxima do corte.</p>
 <p>O índice combina 70% do histórico de erros em vetos parecidos e 30% da memória geral. Considera a posição, os votos dos seis classificadores, o último sorteio e a dezena. O peso dos erros de veto diminui 0,5% por concurso. Um índice alto recomenda cautela ao excluir. É uma pontuação, não uma probabilidade calibrada.</p>
 ${tabela(['Dezena','Posição','Votos pelo veto','Índice','Decisão','Usos no lote'],a.riscos.map((x,i)=>[pad(i+1),a.posicoes[i],a.votos[i]+' / 6',med(x),a.vetos.includes(i+1)?'Excluída':modo32&&a.iniciais.includes(i+1)?'Liberada':'Elegível',usados.filter(n=>n===i+1).length]))}</article>
 <article><h2>2. Simulação de caminhos da V3.2</h2>
 <p>Foram analisadas ${a.total} trocas de uma excluída por uma presente. O modelo testa os mesmos 256 sorteios para todas elas. Em 128, as dezenas vetadas recebem peso 1,7. Os demais são uniformes. Esse cenário força erros de descarte para medir o impacto. A distribuição original atingiu ${h-1}+ em ${a.simulados} simulações.</p>
 <p>A revisão exige saldo positivo de cenários e diferença de índice acima de 0,02. Maximiza a diferença mais o saldo dividido por 256. Trocar duas posições preserva a cobertura teórica de ${h}+ no lote padrão. ${esc.length?'A revisão propôs a volta de '+pad(esc[0])+' no lugar de '+pad(esc[1])+'.':'Nenhuma troca passou pelos dois critérios.'}</p>
 <details><summary>Examinar todas as ${a.total} alternativas</summary>${tabela(['Volta','Sai','Ganhos','Perdas','Saldo','Diferença','Proposta'],top.map(([x,y,g,p,v])=>[pad(x),pad(y),g,p,g-p,med(v),esc[0]===x&&esc[1]===y?'Sim':'—']))}</details></article>
 <article><h2>3. Recuperação e autocorreção da V3.2</h2><p>Uma estratégia suspensa continua em teste. A recuperação exige 25 ou mais observações nas últimas 200 suspensões, vantagem padronizada acima de 1,25 e saldo na meta de ${h}+ igual ou maior que zero contra a 3.1. Cada concurso vale cinco pontos pela meta e mais um por atingir ${h-1}+. O maior índice elegível substitui a revisão.</p>
 ${tabela(['Caminho','Suspenso','Observações','Saldo na meta','Vantagem','Elegível'],a.caminhos.map(m=>[m.nome,m.suspenso?'Sim':'Não',m.n,m.saldo,med(m.z),m.apto?'Sim':'Não']))}
 <p>${so?'A V3.2 recuperou '+so+' e usou os vetos desse caminho.':'Nenhum caminho suspenso passou pelo filtro. Vale a decisão da revisão.'}</p>
 <details><summary>O que cada caminho faz</summary><p>V3 usa uma grade equilibrada e penaliza a popularidade estimada. Sem suspensão mantém todos os previsores da V3 ativos. Base usa a ordem adaptativa. Local preenche só as vagas do corte. Consenso retira as mais votadas. Memória usa o risco aprendido. Resgate recupera metade dos vetos de Local. A V3.1 prefere a V3 e exige vantagem em ao menos três dos últimos quatro blocos de 50 concursos para trocar.</p><p>Saldos dos blocos da V3.1 · ${a.saldos}</p></details></article>
 <article><h2>4. Distribuição e duplicatas</h2>
 <p>${l.referencia} jogos do lote vieram da cartela padrão. ${l.jogos.length-l.referencia} são variações personalizadas. O gerador examinou ${l.tentativas} candidatos e rejeitou ${l.repetidos} repetições. O controle vale para este navegador e modalidade, enquanto o histórico for mantido.</p>
 ${l.modelo?`<p>${m==='Acaso'?'As combinações são sorteadas uniformemente, com rejeição de repetições.':variacao?'Cada ampliação tenta manter o bilhete original. Nas variações, parte dele é preservada. Entre até 24 candidatos, o custo soma uso médio das dezenas, carga recente, o dobro da maior sobreposição e uma penalidade logarítmica pelas combinações simples comuns entre pares. Manter dezenas do bilhete de origem reduz o custo. Se essas opções se esgotarem, o gerador busca outras combinações inéditas permitidas.':'Os bilhetes padrão foram usados sem alterações.'} O custo é uma pontuação interna. A equivalência em apostas simples contabiliza todas as combinações pagas, inclusive as que podem aparecer em mais de um jogo. As gerações adicionais não treinam o modelo.</p>`:'<p>Lote anterior à seleção de modelos, mantido no histórico.</p>'}
 <details><summary>Ver a origem de cada jogo</summary>${tabela(['Jogo','Origem','Preservadas','Maior sobreposição','Combinações comuns por pares','Custo'],l.passos.map((x,i)=>[pad(i+1),x.origem,x.preservadas??'—',x.max,x.duplicadas??'—',med(x.custo)]))}</details></article>
 <article><div class="flex"><h2>5. Testes históricos</h2><button id="audit">Auditoria dos modelos</button></div>
 <p>Contagens de concursos com ao menos um bilhete na meta e de bilhetes por faixa exata. O teste usa ${q} jogos de ${mega?6:15} dezenas por concurso, somente com dados de dias anteriores. As previsões personalizadas não foram testadas nesta comparação. A base histórica foi explorada antes. A diferença observada não demonstra vantagem sobre o acaso.</p>
 <p>${mega?'Concursos 1140 a 3099, sem o especial 3010. Final desde 2121. Viradas separadas.':'Concursos 31 a 3855. Final desde 2856.'} Revisão testa as trocas sem recuperação. Recuperação testa o retorno de caminhos sobre a 3.1.</p>
 ${['Completo','Inicial','Final','Viradas'].filter(g=>d.historico[g]).map(g=>{
 const t=d.historico[g],s=t['V3.2']
 return `<details ${g==='Completo'?'open':''}><summary>${g} · ${s.n} concursos</summary>${tabela(['Método',h+'+',h,h+1,h+2,'Melhor','Ganhos vs. 3.1','Perdas vs. 3.1'],Object.entries(t).map(([m,v])=>m==='Acaso'?[m,med(v.meta),'—','—','—','—','—','—']:[m,v.meta,v[h]||0,v[h+1]||0,v[h+2]||0,v.melhor,v['ganhouV3.1'],v['perdeuV3.1']]))}
 <p>Faixa central de 95% em 100 mil séries aleatórias · ${t.Acaso.faixa.join(' a ')} concursos. A revisão propôs ${s.revisoes} trocas. Vetos de dezenas sorteadas passaram de ${s.antes} para ${s.apos} antes da recuperação. A 3.2 recuperou caminhos em ${s.recuperacoes} concursos.</p></details>`}).join('')}
 <p><a href="https://github.com/Brun0Simoes/oracle/blob/main/PROTOCOLO.md">Ler protocolo completo ↗</a></p></article></div>`
}

export function vincular(d,l){
 const exportar=document.createElement('button')
 exportar.id='trilha35'
 exportar.textContent='Histórico da V3.5'
 $('#audit').before(exportar)
 exportar.onclick=()=>csv('selecao-35-'+d.modalidade,historico35(d))
 const botao=document.createElement('button')
 botao.textContent='Histórico da V3.4'
 botao.id='trilha'
 $('#audit').after(botao)
 botao.onclick=()=>csv('selecao-34-'+d.modalidade,[['Concurso','Base até','Data','1º · 40%','2º · 30%','3º · 20%','4º · 10%','Ordem','Recuperadas','Jogos V3.4','Acertos','Sorteadas'],...d.trilha.map(([n,c,ids,ordem,voltam])=>{
   const r=d.concursos[n-1]
   const js=d.molde34.map(linha=>linha.map(i=>ordem[i]).sort((a,b)=>a-b))
   return [n,c,r.data,...ids.map(i=>rotulo(d.metodos[i])),nums(ordem),nums(voltam),js.map(nums).join(' / '),js.map(j=>j.filter(x=>r.jogo.includes(x)).length),nums(r.jogo)]
 })])
 $('#rel').onclick=()=>{
   const a=document.createElement('a')
   a.href=URL.createObjectURL(new Blob([JSON.stringify({lote:l,testes:d.historico},null,2)],{type:'application/json'}))
   a.download='oracle-'+d.modalidade+'-'+l.corte+'.json'; a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
 }
 $('#audit').onclick=()=>csv('auditoria-'+d.modalidade,[['Concurso','Base até','Data','Grupo','Escolha 3.2','Vetos iniciais 3.2','Troca proposta 3.2 (entra e sai)','Vetos finais 3.2','Falsos descartes 3.2','Suspensos 3.2',...d.metodos,'Acertos 3.2','Jogos 3.2','Sorteadas'],...d.auditoria.map(r=>[...r.slice(0,-1),r.at(-1).map(nums).join(' / '),nums(d.concursos[r[0]-1].jogo)])])
}
