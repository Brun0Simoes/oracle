import {$,ico,nums,pad,lotes,csv,data,tabela} from './base.mjs'
import {analise,vincular} from './analise.mjs'
import {rotulo,comparar,configurar,resumo} from './modelos.mjs'
const modelo=$('#modelo'),k=$('#dezenas'),preferencias={}
let modo='mega',d,l,lista=[],ocupado=false,pagina=0,timer
const el=$('#view'),q=$('#q'), estado=$('#aviso')
const titulo={gerador:['Gerador de jogos','Escolha a modalidade e monte sua combinação.'],analise:['Análise do modelo','Entenda cada decisão da cartela e compare os testes.'],historico:['Histórico','Lotes salvos neste navegador, separados por modalidade.']}
titulo.modelos=['Modelos','Escolha uma estratégia com base nas regras e nos testes históricos.']
const telas=()=>Object.hasOwn(titulo,location.hash.slice(1))?location.hash.slice(1):'gerador'
function avisar(s){estado.textContent=s;estado.hidden=!s}
function toast(s){
 clearTimeout(timer);$('#toast').textContent=s;$('#toast').hidden=false
 timer=setTimeout(()=>$('#toast').hidden=true,3500)
}
async function copiar(jogos){
 const t=jogos.map(nums).join('\n')
 try{await navigator.clipboard.writeText(t);toast('Copiado para a área de transferência.')}
 catch{prompt('Copie os jogos abaixo',t)}
}
function gerador(){
 el.classList.toggle('ampliada',l.jogos[0].length>6)
 const usados=new Set(l.jogos.flat()),n=l.analise.riscos.length,vetos=l.analise.vetos
 const tag=x=>usados.has(x)?'used':vetos.includes(x)?'out':'none'
 const fatia=l.jogos.slice(pagina*20,pagina*20+20)
 el.innerHTML=`<div class="layout"><article>
 <div class="head"><div><h2>Jogos gerados</h2><small id="lote">${rotulo(l.modelo||'V3.2')} · ${l.jogos.length} × ${l.jogos[0].length} dezenas</small></div><div class="actions"><button id="copy" aria-label="Copiar todos" class="plain">${ico('copy')}Copiar</button><button id="csv">${ico('download')}Baixar CSV</button></div></div>
 ${fatia.map((j,i)=>`<div class="row"><span>Jogo ${pad(i+1+pagina*20)}</span><div class="balls">${j.map(x=>'<span class="ball">'+pad(x)+'</span>').join('')}</div><button class="plain" data-i="${i}" aria-label="Copiar jogo ${i+1+pagina*20}">${ico('copy',17)}</button></div>`).join('')}
 ${l.jogos.length>20?`<div class="flex"><button id="prev" ${pagina?'':'disabled'}>Anterior</button>${pagina+1} de ${Math.ceil(l.jogos.length/20)}<button id="next" ${pagina*20+20>=l.jogos.length?'disabled':''}>Próxima</button></div>`:''}
 </article><article><div class="head"><h2>${ico('trend',32)}Raio-X do modelo</h2></div><div class="counter">Dezenas utilizadas <b>${usados.size} de ${n}</b></div>
 <div class="matrix">${Array.from({length:n},(_,i)=>`<button class="dot ${tag(i+1)}" data-d="${i+1}" aria-label="Detalhes da dezena ${i+1}">${pad(i+1)}</button>`).join('')}</div>
 <div class="legend"><span><i class="used"></i>Utilizada (${usados.size})</span><span><i class="none"></i>Não utilizada (${n-usados.size-vetos.length})</span><span><i class="out"></i>Excluída (${vetos.length})</span></div>
 <p id="explain" hidden></p>
 ${l.estimativa?.simples>1?'<p class="unicas">'+(l.distintas==null?'A contagem exata de combinações distintas é feita em lotes ampliados de até 12 jogos.':'<b>'+l.distintas.toLocaleString('pt-BR')+'</b> combinações simples distintas de '+l.estimativa.total.toLocaleString('pt-BR')+' pagas se apostar o lote completo.')+'</p>':''}
 <button class="link">Ver análise completa →</button></article></div>
 <p class="hint">Lote de ${data(l.instante)} · Base ${l.corte} · ${l.referencia} jogos padrão e ${l.jogos.length-l.referencia} variações. O histórico evita repetições neste navegador.</p>`
 $('#copy').onclick=()=>copiar(l.jogos)
 $('#csv').onclick=()=>csv('oracle-'+modo+'-'+l.corte,[['Jogo','Concurso base','Modelo','Dezenas','Origem',...l.jogos[0].map((_,i)=>'D'+(i+1))],...l.jogos.map((j,i)=>[i+1,l.corte,rotulo(l.modelo||'V3.2'),j.length,l.passos[i].origem,...j])])
 for(const x of el.querySelectorAll('[data-i]'))x.onclick=()=>copiar([fatia[x.dataset.i]])
 for(const b of el.querySelectorAll('[data-d]'))b.onclick=()=>{
   const x=+b.dataset.d,a=l.analise,r=$('#explain');r.hidden=false
   r.textContent=pad(x)+' · '+(vetos.includes(x)?'Excluída por '+a.metodo:usados.has(x)?'Presente em '+l.jogos.filter(j=>j.includes(x)).length+' jogos':'Elegível, fora deste lote')+' · Índice '+a.riscos[x-1].toFixed(3)+' · '+a.votos[x-1]+' de 6 votos pelo veto.'
 }
 $('.link').onclick=()=>location.hash='analise'
 if($('#prev')){
   $('#prev').onclick=()=>{pagina--;gerador()}
   $('#next').onclick=()=>{pagina++;gerador()}
 }
}
function historico(){
 el.innerHTML=`<div class="detail"><article><h2>Meus lotes · ${lista.length}</h2>
 <p>O primeiro lote padrão é salvo ao abrir a modalidade. A conferência usa o primeiro resultado de data posterior ao registro e ao corte${modo==='mega'?', apenas da Mega da Virada':''}. O armazenamento é local. Limpar os dados do site apaga o controle de repetições.</p>
 ${tabela(['Registro','Base','Jogos','Método','Conferência',''],lista.map((r,i)=>{
  const dia=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Sao_Paulo'}).format(new Date(r.instante))
  const c=d.concursos.find(x=>x.n>r.corte&&x.data>dia&&(modo!=='mega'||x.grupo==='Virada'))
  const resultado=c?'#'+c.n+' · melhor '+Math.max(...r.jogos.map(j=>j.filter(x=>c.jogo.includes(x)).length)):'Aguardando'
  return [data(r.instante),r.corte,r.jogos.length+' × '+r.jogos[0].length,rotulo(r.modelo||'V3.2'),resultado,'<button data-idx="'+i+'">Abrir lote</button>']
 }).reverse())}</article><article><h2>Últimos resultados</h2>
 ${tabela(['Concurso','Data','Dezenas'],d.concursos.slice(-30).reverse().map(c=>[c.n,c.data.split('-').reverse().join('/'),nums(c.jogo)]))}</article></div>`
 for(const x of el.querySelectorAll('[data-idx]'))x.onclick=()=>{l=lista[+x.dataset.idx];pagina=0;location.hash='gerador'}
}
function mostrar(){
 const t=telas()
 document.body.dataset.tela=t
 for(const x of document.querySelectorAll('nav a'))x.classList.toggle('active',x.hash==='#'+t)
 $('h1').textContent=titulo[t][0];$('#sub').textContent=titulo[t][1]
 if(!d||!l)return
 const dataCorte=new Date(d.data+'T12:00:00').toLocaleDateString('pt-BR',{day:'numeric',month:'short',year:'numeric'}).replaceAll(' de ',' ').replace('.','')
 $('#base').textContent='Base até o concurso '+d.corte+' · '+dataCorte
 const quando=d.confirmacao?'Última verificação por '+(d.fonte||'CAIXA')+' em '+data(d.confirmacao)+' (Brasília).':'Base sem confirmação recente.'
 $('#base').title=quando
 const antiga=!['confirmado','espelho'].includes(d.status)||!d.confirmacao||Date.now()-Date.parse(d.confirmacao)>86400000
 avisar([antiga?'Consulta pendente. '+quando:d.status==='espelho'?quando:'',l.corte!==d.corte?'Este lote usa o concurso '+l.corte+'. Gere um novo lote para usar a base atual.':''].filter(Boolean).join(' '))
 if(t==='gerador')gerador()
 if(t==='modelos')comparar(d,m=>{
   if(ocupado)return
   modelo.value=m;resumo(d);location.hash='gerador'
   toast(rotulo(m)+' selecionado. Clique em Gerar jogos.')
 })
 if(t==='analise'){el.innerHTML=analise(d,l);vincular(d,l)}
 if(t==='historico')historico()
}
async function carregar(m,quantidade=0,inicio=false){
 if(ocupado)return
 ocupado=true
 const controles=document.querySelectorAll('form button,form input,form select,#sync,[data-m],.usar')
 controles.forEach(b=>b.disabled=true)
 $('#base').textContent='Verificando base e modelo…'
 try{
  const r=await fetch('./'+m+'.json',{cache:'no-store',signal:AbortSignal.timeout(90000)})
  if(!r.ok)throw Error('Não foi possível consultar a base.')
  const novo=await r.json()
  if(novo.versao!=='3.5'||!novo.seletor35||novo.modalidade!==m||novo.corte!==novo.concursos.length)throw Error('Dados inconsistentes. Atualize a página.')
  if(!novo.modelos||!novo.metodos)throw Error('A nova tabela ainda está sendo publicada.')
  if(d)preferencias[modo]={modelo:modelo.value,dezenas:k.value,quantidade:q.value}
  const ls=quantidade?await lotes(novo,quantidade,modelo.value,Number(k.value)):await lotes(novo)
  if(!d||m!==modo)configurar(novo,preferencias[m]||{...ls.at(-1),quantidade:ls.at(-1).jogos.length})
  modo=m;d=novo;lista=ls;l=ls.at(-1);pagina=0
  resumo(d)
  for(const b of document.querySelectorAll('[data-m]'))b.setAttribute('aria-pressed',String(b.dataset.m===modo))
  document.body.classList.toggle('loto',modo==='lotofacil')
  if(quantidade)location.hash='gerador'
  mostrar()
  if(quantidade)toast(quantidade+' jogo(s) sem repetição · lote salvo')
  else if(!inicio)toast(d.confirmacao?(d.fonte||'CAIXA')+' · '+data(d.confirmacao):'Base local')
 }catch(e){
  if(l)mostrar();else $('#base').textContent='Base indisponível'
  avisar('Operação interrompida. '+e.message+' Tente atualizar os dados.')
 }finally{ocupado=false;controles.forEach(b=>b.disabled=false)}
}
$('#sync').onclick=()=>carregar(modo)
$('#sync').ariaLabel='Atualizar dados'
for(const b of document.querySelectorAll('[data-m]'))b.onclick=()=>carregar(b.dataset.m)
for(const x of [q,k,modelo])x.addEventListener('input',()=>resumo(d))
$('#menos').onclick=()=>{q.stepDown();resumo(d)}
$('#mais').onclick=()=>{q.stepUp();resumo(d)}
$('form').onsubmit=e=>{e.preventDefault();carregar(modo,q.valueAsNumber)}
addEventListener('hashchange',()=>{mostrar();window.scrollTo(0,0)})
mostrar()
carregar(modo,0,true)
