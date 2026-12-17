// Diagnóstico sem sorteios históricos. Mantém as mesmas dezenas originais
// e compara extensões uniformes com a seleção dos candidatos do aplicativo.
import {readFileSync} from 'node:fs'
import {gerar,chave,combinacoes} from '../site/gerador.mjs'

function cobertura(jogos,k){
  // União exata de bilhetes mínimos usando inclusão-exclusão.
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
function ampliar(d,k,rng){
  const permitidas=d.analise.riscos.map((_,i)=>i+1).filter(x=>!d.analise.vetos.includes(x))
  const vistos=new Set()
  return d.modelos['V3.2'].jogos.map(origem=>{
    for(;;){
      const op=permitidas.filter(x=>!origem.includes(x)),j=origem.slice()
      while(j.length<k)j.push(...op.splice(Math.floor(rng()*op.length),1))
      j.sort((a,b)=>a-b)
      if(!vistos.has(chave(j))){vistos.add(chave(j));return j}
    }
  })
}

for(const mod of ['mega','lotofacil']){
  const d=JSON.parse(readFileSync('site/'+mod+'.json','utf8')),n=d.jogos.length
  for(const k of mod==='mega'?[8,12,20]:[16,18,20]){
    const base=d.jogos[0].length
    let referencia=0,otimizado=0,ganhou=0,perdeu=0
    for(let i=1;i<=200;i++){
      const rng=()=>{let seed=i+7027;return ()=>((seed=seed*16807%2147483647)/2147483647)}
      const a=cobertura(ampliar(d,k,rng()),base)
      const b=cobertura(gerar(d,n,[],rng(),'V3.2',k).jogos,base)
      referencia+=a;otimizado+=b;ganhou+=Number(b>a);perdeu+=Number(a>b)
    }
    const v33=gerar(d,n,[],Math.random,'V3.3',k).distintas
    console.log(mod,d.corte,n,k,n*combinacoes(k,base),referencia/200,otimizado/200,ganhou,perdeu,'V3.3',v33)
  }
}
