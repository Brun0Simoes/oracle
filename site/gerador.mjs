export const chave=j=>j.join('-')
export function gerar(d,quantidade,historico=[],rng=Math.random){
  if(!Number.isInteger(quantidade)||quantidade<1||quantidade>1000) throw Error('Use de 1 a 1.000 jogos inteiros.')
  const a=d.analise, n=a.riscos.length, k=d.jogos[0].length
  const permitidas=Array.from({length:n},(_,i)=>i+1).filter(x=>!a.vetos.includes(x))
  const vistos=new Set(), freq=Array(n+1).fill(0), jogos=[], passos=[]
  for(const lote of historico) for(const j of lote.jogos) vistos.add(chave(j))
  const carga=Array(n+1).fill(0)
  for(const lote of historico.slice(-15)) for(const j of lote.jogos) for(const x of j) carga[x]++
  const normal=Math.max(...carga,1)
  let repetidos=0, tentativas=0, referencia=0
  const mascara=j=>j.reduce((m,x)=>{m[x>30?1:0]|=1<<((x-1)%30);return m},[0,0])
  const contar=x=>{x-=(x>>>1)&0x55555555;x=(x&0x33333333)+((x>>>2)&0x33333333);return (((x+(x>>>4))&0x0f0f0f0f)*0x01010101)>>>24}
  const mascaras=[]
  function avaliar(j,origem){
    tentativas++
    if(vistos.has(chave(j))){repetidos++;return null}
    const [u,v]=mascara(j)
    let max=0
    for(const [i,l] of mascaras) max=Math.max(max,contar(u&i)+contar(v&l))
    const custo=j.reduce((s,x)=>s+freq[x]+.5*carga[x]/normal-2*a.riscos[x-1],0)/k+2*max
    return {j,max,custo,origem}
  }
  function incluir(r){
    jogos.push(r.j);mascaras.push(mascara(r.j));vistos.add(chave(r.j))
    passos.push({origem:r.origem,max:r.max,custo:+r.custo.toFixed(4)})
    for(const x of r.j)freq[x]++
  }
  for(const j of d.jogos){
    if(jogos.length===quantidade)break
    const r=avaliar(j,'Modelo 3.2')
    if(r){incluir(r);referencia++}
  }
  while(jogos.length<quantidade){
    let melhor=null
    for(let t=0;t<24||(!melhor&&t<1500);t++){
      const op=permitidas.slice()
      for(let i=0;i<k;i++){
        const z=i+Math.floor(rng()*(op.length-i))
        ;[op[i],op[z]]=[op[z],op[i]]
      }
      const j=op.slice(0,k).sort((a,b)=>a-b)
      const r=avaliar(j,'Distribuição adaptativa')
      if(r&&(!melhor||r.custo<melhor.custo)) melhor=r
    }
    if(!melhor)throw Error('Faltam combinações inéditas para esse conjunto. Reduza o lote.')
    incluir(melhor)
  }
  return {jogos,passos,repetidos,tentativas,referencia,corte:d.corte,modalidade:d.modalidade,
    data:d.data,instante:new Date().toISOString(),analise:a,confirmacao:d.confirmacao}
}
