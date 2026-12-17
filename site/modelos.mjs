import {$,tabela,csv} from './base.mjs'
import {estimar} from './gerador.mjs'

export const descricao={
  'V3.5':'Mantém a V3.3 na Mega e a Troca local na Lotofácil até que outra opção supere a referência no histórico e no período recente.',
  'Dezena 3.5':'Troca a dezena usada de pior posição pela melhor ausente na ordem da V3.4, se a posição melhorar.',
  'Bilhete 3.5':'Substitui até um jogo pelo da V3.4 que mais melhora a soma de posições sem reduzir a cobertura da meta.',
  'Janela 3.5':'Dá preferência ao saldo dos últimos 250 concursos, mesmo se o histórico completo for desfavorável.',
  'Ajuste 3.5':'Muda uma única ocorrência da dezena, priorizando o bilhete com maior redução na sobreposição com os demais.',
  'Confirmação 3.5':'Só aceita a proposta de Bilhete 3.5 quando a soma das posições também melhora pela ordem da V3.3.',
  'V3.4':'Seleciona quatro estratégias automaticamente, combina suas escolhas e revê dezenas subestimadas. Usa os blocos da V3.3.',
  'Líder 3.4':'Usa só a cartela simples e os vetos da primeira colocada na classificação automática.',
  'Sem correção 3.4':'Combina os quatro modelos escolhidos antes de revisar as dezenas subestimadas.',
  'V3.3':'Calibra seis previsores pelos acertos anteriores e usa blocos de baixa sobreposição, inclusive em jogos ampliados.',
  Calibração:'Reavalia cinco faixas de cada previsor pelo desempenho anterior. Aplica a ordem corrigida à grade de Cobertura.',
  Uniforme:'Embaralha a ordem das dezenas com semente fixa por concurso e aplica a grade padrão.',
  Equilibrada:'Distribui a ordem adaptativa na grade equilibrada original da V3.',
  'V3 sem popularidade':'Aplica a poda por erro na grade equilibrada sem penalizar a popularidade estimada.',
  'Duas bases':'Quatro jogos de frequência geral e quatro por consenso de seis previsores, sem repetição interna em cada grupo.',
  Rodízio:'Distribui as dezenas repetidas de Duas bases em pares diferentes de bilhetes.',
  Ampla:'Distribui 48 dezenas distintas de acordo com as duas bases e equilibra as somas.',
  Duplas:'Agrupa as 48 dezenas usando as frequências históricas de pares.',
  'Base 24':'Liga pares de jogos por 24 dezenas, cada uma em dois bilhetes.',
  'Base 12':'Usa pares de dezenas entre as 12 prioritárias para formar oito combinações binárias.',
  'Histórico e 30':'Combina padrões de toda a base com médias dos últimos 30 sorteios e penaliza sobreposição.',
  'Frequência e atraso':'Usa pares, moldura, atraso e cinco bilhetes com distribuição 7/5/3.',
  'Amostra fixa':'Controle clássico com dez sorteios pseudoaleatórios reprodutíveis por concurso.',
  'Rodízio histórico':'Redistribui a cartela Histórico e 30 para reduzir interseções sem mudar frequências.',
  'Rodízio 7/5/3':'Troca dezenas da mesma classe de frequência para reduzir a sobreposição entre jogos.',
  'Grade 25':'Distribui as 25 dezenas numa matriz e seleciona trios de linhas ou colunas.',
  'Duplas 25':'Ordena a Grade 25 pela afinidade histórica de pares de dezenas.',
  ...Object.fromEntries([23,20,18].map(n=>['Base '+n,'Distribui as '+n+' dezenas prioritárias em dez jogos com frequências equilibradas.'])),
  ...Object.fromEntries(Array.from({length:9},(_,i)=>['Grade '+(9-i)+' + Base '+(i+1),
    (9-i)+' da Grade 25 e '+(i+1)+' da Base 18. Seleção por cobertura de 13+ e desempate por 14+.'])),
  'V3.2':'Revisa as exclusões da troca local e pode recuperar um caminho suspenso.',
  'V3.1':'Só muda a escolha da V3 se a alternativa mantiver vantagem em blocos de concursos anteriores.',
  Local:'Troca local. Repõe as dezenas vetadas sem deslocar as outras posições dos bilhetes.',
  Revisão:'Simula trocas a partir de Local e aplica a que passa nos critérios de risco e cobertura.',
  Recuperação:'Parte da V3.1 e permite a volta de uma estratégia suspensa com saldo favorável.',
  V3:'Ordena pela previsão com suspensão de modelos e desconto de popularidade estimada.',
  Cobertura:'Combina pela mediana as posições de seis previsores. Distribui 48 dezenas distintas na Mega e usa uma grade de 25 otimizada na Lotofácil.',
  'Sem suspensão':'Mantém ativos todos os previsores da V3, com o mesmo ajuste de popularidade.',
  Base:'Distribui a classificação adaptativa em 48 dezenas na Mega ou 23 na Lotofácil, sem veto explícito.',
  'Corte V3':'Retira as últimas dezenas de Athon e reorganiza os bilhetes pela ordem adaptativa.',
  'Acaso V3':'Controle da V3. Sorteia apenas as exclusões e mantém a ordem adaptativa das demais dezenas.',
  Consenso:'Prefere retirar as dezenas que receberam mais votos de exclusão dos seis classificadores.',
  Memória:'Usa a frequência de erros em contextos parecidos para identificar exclusões menos arriscadas.',
  Resgate:'Traz de volta metade das vetadas de Local, trocando as de maior risco por outras de menor risco.',
  Livre:'Usa o caminho com o maior saldo recente, sem exigir estabilidade por bloco.',
  'Sem memória':'Executa o seletor da V3.1 sem as opções Memória e Resgate.',
  Bayes:'Suaviza frequências históricas em direção à taxa uniforme, com peso de 200 concursos.',
  'Ridge residual':'Aplica uma regressão linear regularizada para corrigir os erros da frequência suavizada.',
  'Rede neural':'Estima correções com uma rede de 16 neurônios treinada em resultados anteriores.',
  XGBoost:'Usa árvores de decisão sequenciais para estimar os erros da frequência suavizada.',
  Athon:'Combina as correções de três modelos conforme o desempenho passado em cada faixa de frequência.',
  Adaptativo:'Ajusta os pesos dos previsores conforme o erro quadrático recente.',
  'Poda por erro':'Suspende previsores que perderam repetidamente para a previsão uniforme.',
  Genético:'Usa uma grade obtida por seleção, cruzamento e mutação de distribuições.',
  Recozimento:'Usa uma grade otimizada por recozimento simulado para reduzir concentração.',
  Popularidade:'Privilegia dezenas com menor popularidade estimada por ganhadores e arrecadação. Não aumenta a probabilidade individual.',
  Condicional:'Concentra os jogos padrão em 10 dezenas na Mega ou 17 na Lotofácil. Sacrifica cobertura global.',
  Acaso:'Sorteia jogos entre todas as dezenas disponíveis, sem preferência de modelo. A tabela mostra a média esperada.'
}
export const rotulo=m=>({V3:'V3.0',Local:'Troca local',Acaso:'Aleatório', 'Acaso V3':'Corte aleatório V3'}[m]||m)
export const moeda=v=>v.toLocaleString('pt-BR',{style:'currency',currency:'BRL'})
const format=x=>x.toLocaleString('pt-BR',{maximumFractionDigits:2})
const periodos={Completo:'Histórico completo',Final:'Trecho final',Inicial:'Trecho inicial',Viradas:'Mega da Virada'}
export function configurar(d,preferencia){
  const k=d.jogos[0].length
  $('#modelo').replaceChildren(...[...d.metodos,'Acaso'].map(m=>new Option(rotulo(m),m)))
  $('#dezenas').replaceChildren(...Array.from({length:21-k},(_,i)=>new Option(String(i+k),String(i+k))))
  $('#modelo').value=preferencia?.modelo||'V3.5'
  $('#dezenas').value=preferencia?.dezenas||k
  $('#q').value=preferencia?.quantidade||d.jogos.length
}
export function resumo(d){
  if(!d)return
  const mod=d.modalidade,k=Number($('#dezenas').value),q=$('#q').valueAsNumber,m=$('#modelo').value
  const e=estimar(mod,q,k), minimo=d.jogos[0].length
  const aviso=$('#estimativa')
  if(!Number.isInteger(q)||q<1||q>1000){aviso.textContent='Escolha de 1 a 1.000 jogos.';return}
  aviso.innerHTML='<span>'+format(e.total)+(e.total===1?' aposta simples':' apostas simples equivalentes')+' · <strong>'+moeda(e.custo)+'</strong> estimados</span>'+
    (k>minimo?'<span>'+moeda(e.custo/q)+' por jogo · '+e.simples+' combinações</span>':'')+
    '<a href="https://loterias.caixa.gov.br/Paginas/'+(mod==='mega'?'Mega-Sena':'Lotofacil')+'.aspx" target="_blank" rel="noopener">Tabela CAIXA ↗</a>'
  $('#explicacao').textContent=descricao[m]+(m==='V3.4'?' Seleção atual · '+d.seletor.selecionados.map(rotulo).join(' · '):'')
  $('#explicacao').title=descricao[m]
  if(d.seletor35.escolhas[m])$('#explicacao').textContent+=' Escolha atual · '+rotulo(d.seletor35.escolhas[m])
}
export function comparar(d,escolher){
  const mega=d.modalidade==='mega',h=mega?4:13
  const opt=Object.keys(periodos).filter(g=>d.historico[g]).map(g=>'<option value="'+g+'">'+periodos[g]+'</option>').join('')
  $('#view').innerHTML=`<div class="detail"><article><div class="flex"><h2>Comparar e escolher</h2>
    <div class="flex"><select id="periodo" aria-label="Período">${opt}</select>
    <select id="ordenar" aria-label="Ordenar modelos"><option value="meta">Mais ${h}+</option><option value="aux">Mais ${mega?3:11}+</option><option value="altas">Mais ${h+1}+</option><option value="nome">Nome</option></select><button id="tabelaCSV">Baixar CSV</button></div></div>
    <p id="escopo"></p><p>Toque no nome para selecionar. O sinal + indica concursos com pelo menos um acerto nessa faixa. As colunas sem + contam bilhetes exatos.</p>
    <div class="busca"><input type="search" placeholder="Buscar modelo" id="buscar" aria-label="Buscar modelo"><span id="contagem" aria-live="polite"></span></div>
    <div id="comparativo"></div>
    <details><summary>Como funciona a V3.5?</summary>
    <p>A referência é ${mega?'a V3.3':'a Troca local'}. Cada alternativa ganha um ponto quando só ela atinge ${h}+ e perde um quando só a referência atinge. Depois de 100 concursos, a V3.5 exige saldo acumulado de pelo menos dois e saldo positivo nos últimos 250. Escolhe o maior saldo acumulado e desempata pelo recente.</p>
    <p>Dezena e Bilhete testam mudanças pequenas. A terceira alternativa é a cartela inteira da V3.4. Todas continuam em avaliação. Consulte Análise para ver os saldos e exportar os jogos de cada data.</p></details>
    <details><summary>Como funciona a V3.4 automática?</summary>
    <p>A classificação usa apenas resultados de datas anteriores. O modelo combina as quatro primeiras estratégias com cartelas diferentes. Os pesos são 40%, 30%, 20% e 10%. A revisão favorece dezenas que ficaram entre as últimas posições e saíram acima do esperado em situações anteriores. A grade segue a distribuição da V3.3.</p>
    <p>Compare com Líder 3.4 para testar a primeira colocada sozinha e com Sem correção 3.4 para medir o efeito da revisão. Em Análise, consulte as notas de cada estratégia e baixe o histórico de decisões.</p></details>
    <details><summary>Como funciona a V3.3?</summary>
    <p>Seis previsores ordenam as dezenas. A cada concurso, a V3.3 atualiza o histórico de acertos por faixa de posição e corrige a classificação seguinte. A opção Calibração usa a mesma ordem com a grade da estratégia Cobertura.</p>
    <p>${mega?'Os oito bilhetes iniciais têm no máximo cinco dezenas em comum por par, mesmo ampliados até 20. Nenhuma combinação simples se repete entre eles.':'Os dez bilhetes iniciais não repetem combinações simples até 19 dezenas. Com 20, cobrem 154.620 combinações simples distintas das 155.040 pagas.'} Vale para o primeiro lote padrão de cada tamanho, sem jogos anteriores em conflito. Confira a contagem no gerador.</p></details>
    <p>Os modelos usam as mesmas datas de corte e podem gerar cartelas iguais. Os testes são retrospectivos. Examinar muitas alternativas favorece resultados altos por sorte.</p>
    <details><summary>O que mudou com a opção Cobertura?</summary><p>${mega?'Na Mega são 48 dezenas distintas em oito bilhetes simples. Isso evita a repetição de dezenas entre bilhetes e preserva a cobertura máxima de quadra ou mais.':'Na Lotofácil, 65 grades foram comparadas com todos os 3.268.760 resultados possíveis, sem ajustar pelos sorteios reais. A nova grade cobre 2.564.780 resultados com 11+, contra 2.563.957 na grade equilibrada da V3. Há um resultado adicional com 12+ e os mesmos 48.760 com 13+.'}</p>
    <p>Os jogos ampliados mantêm o bilhete de origem quando possível. O gerador penaliza combinações simples repetidas entre dois bilhetes. A quantidade equivalente usada no cálculo de custo inclui eventuais sobreposições.</p>
    <a href="https://github.com/Brun0Simoes/oracle/blob/main/MODELOS.md">Pesquisa e metodologia ↗</a></details>
    </article></div>`
  const atualizar=()=>{
    if(!$('#periodo'))return
    const g=$('#periodo').value,t=d.historico[g],ord=$('#ordenar').value
    const pontuar=x=>ord==='altas'?(t[x][h+1]||0)+(t[x][h+2]||0):t[x][ord]
    const ids=d.metodos.slice().sort((a,b)=>ord==='nome'?rotulo(a).localeCompare(rotulo(b),'pt-BR'):pontuar(b)-pontuar(a))
    const cab=['Modelo',h+'+',(mega?3:11)+'+',h,h+1,h+2,'Melhor','Como funciona']
    const rows=ids.map(m=>[rotulo(m),t[m].meta,t[m].aux,...[h,h+1,h+2].map(i=>t[m][i]||0),t[m].melhor,descricao[m]])
    rows.push(['Aleatório',format(t.Acaso.meta),'—','—','—','—','—',descricao.Acaso])
    ids.push('Acaso')
    $('#escopo').innerHTML=`<b>${format(t.Acaso.n)} concursos</b> · ${mega?'8 jogos de 6':'10 jogos de 15'} dezenas · ${mega?(g==='Viradas'?'edições 2009–2025':'Mega regular'):'Lotofácil'}. A faixa central de 95% das 100 mil simulações aleatórias foi de ${t.Acaso.faixa.join(' a ')} concursos com ${h}+.`
    const normalizar=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
    const busca=normalizar($('#buscar').value.trim())
    const exibir=rows.map(([nome,...cells],i)=>[
      '<button class="usar" data-id="'+ids[i]+'" aria-pressed="'+(ids[i]===$('#modelo').value)+'">'+nome+' <span>↗</span></button>',...cells])
    const visiveis=exibir.filter((_,i)=>normalizar(rows[i][0]).includes(busca))
    $('#contagem').textContent=visiveis.length+' de '+rows.length+' opções'
    $('#comparativo').innerHTML=visiveis.length?tabela(cab,visiveis):'<p>Nenhum modelo encontrado.</p>'
    for(const b of document.querySelectorAll('.usar'))b.onclick=()=>escolher(b.dataset.id)
    $('#tabelaCSV').onclick=()=>csv('modelos-'+d.modalidade+'-'+g,[cab,...rows])
  }
  $('#periodo').onchange=$('#ordenar').onchange=atualizar
  $('#buscar').oninput=atualizar
  $('#modelo').addEventListener('change',atualizar,{signal:criarSinal()})
  atualizar()
}
let controle
function criarSinal(){
  controle?.abort()
  controle=new AbortController()
  return controle.signal
}
