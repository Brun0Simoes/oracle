export const chave=j=>j.join('-')
export function combinacoes(n,k){
  let x=1
  for(let i=1;i<=k;i++)x=x*(n-i+1)/i
  return Math.round(x)
}
export function estimar(modalidade,quantidade,k){
  const mega=modalidade==='mega', simples=combinacoes(k,mega?6:15)
  return {simples,total:quantidade*simples,custo:quantidade*simples*(mega?6:3.5)}
}
// União exata das combinações simples do lote por inclusão-exclusão.
// Para lotes grandes a enumeração de subconjuntos seria exponencial.
export function cobertura(jogos,k){
  if(jogos.every(j=>j.length===k))return new Set(jogos.map(chave)).size
  if(jogos.length>12)return null
  function contar(inicio,comuns){
    let total=0
    for(let i=inicio;i<jogos.length;i++){
      const inter=comuns?comuns.filter(v=>jogos[i].includes(v)):jogos[i]
      if(inter.length>=k)total+=combinacoes(inter.length,k)-contar(i+1,inter)
    }
    return total
  }
  return contar(0,null)
}
const mascara=j=>j.reduce((m,x)=>{m[x>30?1:0]|=1<<((x-1)%30);return m},[0,0])
const contar=x=>{x-=(x>>>1)&0x55555555;x=(x&0x33333333)+((x>>>2)&0x33333333);return (((x+(x>>>4))&0x0f0f0f0f)*0x01010101)>>>24}

// Alternativa determinística para universos pequenos perto do esgotamento.
function* enumerar(op,k,i=0,parcial=[]){
  if(!k){yield parcial;return}
  for(let z=i;z<=op.length-k;z++)yield* enumerar(op,k-1,z+1,[...parcial,op[z]])
}

export function gerar(d,quantidade,historico=[],rng=Math.random,modelo='V3.5',k=d.jogos[0].length){
  if(!Number.isInteger(quantidade)||quantidade<1||quantidade>1000)throw Error('Use de 1 a 1.000 jogos inteiros.')
  const minimo=d.modalidade==='mega'?6:15
  if(!Number.isInteger(k)||k<minimo||k>20)throw Error('Selecione de '+minimo+' a 20 dezenas.')
  const aleatorio=modelo==='Acaso'
  if(!aleatorio&&!Object.hasOwn(d.modelos,modelo))throw Error('Modelo desconhecido.')
  const ref=aleatorio?{metodo:'Acaso',vetos:[],jogos:[]}:d.modelos[modelo]
  const a={...d.analise,metodo:ref.metodo,vetos:ref.vetos},n=a.riscos.length
  const permitidas=Array.from({length:n},(_,i)=>i+1).filter(x=>!a.vetos.includes(x))
  const vistos=new Set(),freq=Array(n+1).fill(0),jogos=[],passos=[]
  for(const lote of historico)for(const j of lote.jogos)
    if(j.length===k&&j.every(x=>!a.vetos.includes(x)))vistos.add(chave(j))
  const disponiveis=combinacoes(permitidas.length,k)-vistos.size
  if(disponiveis<quantidade)throw Error('Com estes vetos restam '+disponiveis+' jogos inéditos. Reduza o lote ou mude o modelo.')
  const carga=Array(n+1).fill(0)
  for(const lote of historico.slice(-15))for(const j of lote.jogos)for(const x of j)carga[x]++
  const normal=Math.max(...carga,1),mascaras=[]
  const redundancia=Array.from({length:k+1},(_,x)=>combinacoes(x,minimo))
  let repetidos=0,tentativas=0,referencia=0
  function avaliar(j,origem,ancora){
    tentativas++
    if(vistos.has(chave(j))){repetidos++;return null}
    const [u,v]=mascara(j)
    let max=0,duplicadas=0
    for(const [i,l] of mascaras){
      const comuns=contar(u&i)+contar(v&l)
      max=Math.max(max,comuns)
      duplicadas+=redundancia[comuns]
    }
    const preservadas=ancora?j.filter(d=>ancora.includes(d)).length:0
    const custo=aleatorio?0:2*max+Math.log2(1+duplicadas)+
      j.reduce((s,x)=>s+freq[x]+.5*carga[x]/normal,0)/k-.35*preservadas
    return {j,max,custo,origem,duplicadas,preservadas}
  }
  function incluir(r){
    jogos.push(r.j);mascaras.push(mascara(r.j));vistos.add(chave(r.j))
    const {j,custo,...passo}=r
    passos.push({...passo,custo:+custo.toFixed(4)})
    for(const x of j)freq[x]++
  }
  if(k===minimo)for(const j of ref.jogos){
    if(jogos.length===quantidade)break
    const r=avaliar(j,modelo,j)
    if(r){incluir(r);referencia++}
  }
  const caminho=['V3.5','Janela 3.5'].includes(modelo)?ref.metodo:modelo
  const blocos=caminho==='V3.4'?d.blocos34:caminho==='V3.3'?d.ampliadas:null
  if(blocos&&k>minimo)for(const [i,j] of blocos[k].entries()){
    if(jogos.length===quantidade)break
    const r=avaliar(j,modelo+' · blocos',ref.jogos[i])
    if(r)incluir(r)
  }
  const reserva=enumerar(permitidas,k)
  function amostra(lista,n){
    const arr=lista.slice()
    for(let i=0;i<n;i++){
      const z=i+Math.floor(rng()*(arr.length-i))
      ;[arr[i],arr[z]]=[arr[z],arr[i]]
    }
    return arr.slice(0,n)
  }
  while(jogos.length<quantidade){
    let melhor=null
    const ancora=aleatorio?null:ref.jogos[jogos.length%ref.jogos.length]
    const avaliarAmostra=(t)=>{
      // Primeiro ciclo ampliado preserva todas as dezenas do bilhete original.
      // Em ciclos posteriores, variamos parte dele para permitir lotes extensos.
      const preservar=aleatorio?0:k>minimo&&jogos.length<ref.jogos.length?minimo:
        Math.max(1,minimo-1-t%Math.ceil(minimo/3))
      const prefixo=preservar?amostra(ancora,preservar):[]
      const op=permitidas.filter(x=>!prefixo.includes(x))
      const j=prefixo.concat(amostra(op,k-preservar)).sort((a,b)=>a-b)
      return avaliar(j,aleatorio?'Aleatória':modelo+' · '+(preservar===minimo?'ampliação':'variação'),ancora)
    }
    for(let t=0;t<(aleatorio?1:24);t++){
      const r=avaliarAmostra(t)
      if(r&&(!melhor||r.custo<melhor.custo))melhor=r
    }
    // Se as ampliações da âncora já foram usadas, ampliar a busca sem quebrar vetos.
    for(let t=0;!melhor&&t<80;t++){
      const j=amostra(permitidas,k).sort((a,b)=>a-b)
      melhor=avaliar(j,'Alternativa inédita',ancora)
    }
    while(!melhor){
      const proxima=reserva.next()
      if(proxima.done)throw Error('Não há combinações novas suficientes.')
      melhor=avaliar(proxima.value,'Reserva inédita',ancora)
    }
    incluir(melhor)
  }
  return {jogos,passos,repetidos,tentativas,referencia,corte:d.corte,modalidade:d.modalidade,
    data:d.data,instante:new Date().toISOString(),analise:a,confirmacao:d.confirmacao,modelo,
    dezenas:k,estimativa:estimar(d.modalidade,quantidade,k),originais:ref.jogos,
    calibracao:['V3.3','Calibração'].includes(modelo)?d.calibracao:undefined,
    seletor:['V3.4','Líder 3.4','Sem correção 3.4'].includes(modelo)?d.seletor:undefined,
    seletor35:modelo.endsWith('3.5')?d.seletor35:undefined,
    distintas:cobertura(jogos,minimo)}
}
