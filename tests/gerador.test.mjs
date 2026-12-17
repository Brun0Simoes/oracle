import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gerar,chave,estimar,cobertura} from '../site/gerador.mjs'
import {reconstruir35} from '../site/v35.mjs'
test('União de três jogos ampliados com a mesma combinação central',()=>{
 const jogos=[7,8,9].map(x=>[1,2,3,4,5,6,x])
 assert.equal(cobertura(jogos,6),19)
 assert.equal(cobertura(Array(13).fill(jogos[0]),6),null)
})
for(const mod of ['mega','lotofacil']){
 test('Reconstrução da V3.5 e das alternativas em '+mod,()=>{
   const d=JSON.parse(readFileSync('site/'+mod+'.json'))
   const modelos=[d.seletor35.base,'V3.4','Dezena 3.5','Bilhete 3.5','Janela 3.5','Ajuste 3.5','Confirmação 3.5']
   const rows=new Map(d.auditoria.map(r=>[r[0],r]))
   for(let i=0;i<d.trilha35.length;i++){
     const r=reconstruir35(d,i),row=rows.get(r.n)
     if(!row)continue
     assert.equal(row[1],r.corte)
     assert.equal(Math.max(...r.acertos),row[10+d.metodos.indexOf('V3.5')])
     assert.deepEqual(r.maximos,modelos.map(m=>row[10+d.metodos.indexOf(m)]))
     for(const [j,x] of r.jogos.entries())for(const y of r.jogos.slice(j+1))
       assert(x.filter(a=>y.includes(a)).length<=(mod==='mega'?1:10))
   }
 })
 for(const modelo of ['V3.3','V3.4'])test(modelo+' e combinações simples únicas em '+mod,()=>{
   const d=JSON.parse(readFileSync('site/'+mod+'.json'))
   const base=mod==='mega'?6:15
   for(let k=base;k<=20;k++){
     const n=d.jogos.length
     const l=gerar(d,n,[],Math.random,modelo,k)
     assert.equal(l.distintas,mod==='lotofacil'&&k===20?154620:l.estimativa.total)
     if(mod==='mega')assert(l.passos.every(p=>p.max<=5))
     const prox=gerar(d,n,[l],Math.random,modelo,k)
     assert.equal(new Set([...l.jogos,...prox.jogos].map(chave)).size,2*n)
   }
 })
 test('Todos os modelos e tamanhos de '+mod,()=>{
  const d=JSON.parse(readFileSync('site/'+mod+'.json'))
  let seed=11
  const rng=()=>((seed=seed*16807%2147483647)/2147483647)
  const n=d.jogos.length,base=mod==='mega'?6:15
  for(const m of [...d.metodos,'Acaso']){
    const ref=d.modelos[m]
    for(let k=base;k<=20;k++){
      const lote=gerar(d,n,[],rng,m,k)
      assert.equal(lote.modelo,m)
      assert.equal(lote.jogos.length,n)
      assert.equal(new Set(lote.jogos.map(chave)).size,n)
      if(k===base&&ref)assert.deepEqual(lote.jogos,ref.jogos)
      for(const [i,j] of lote.jogos.entries()){
        assert.equal(j.length,k)
        assert.equal(new Set(j).size,k)
        assert(j.every(x=>x>=1&&x<=(mod==='mega'?60:25)))
        assert(!j.some(x=>lote.analise.vetos.includes(x)))
        if(ref)assert(ref.jogos[i].every(x=>j.includes(x)))
      }
    }
  }
  for(const k of [base-1,21,NaN,base+.5])assert.throws(()=>gerar(d,n,[],rng,'V3.2',k))
  assert.throws(()=>gerar(d,n,[],rng,'Inválido',base))
 })
 test('Histórico e 2.000 variações de '+mod,()=>{
  const d=JSON.parse(readFileSync('site/'+mod+'.json'))
  let seed=24
  const rng=()=>((seed=seed*16807%2147483647)/2147483647)
  const lotes=[],vistos=new Set()
  for(const n of [d.jogos.length,1,28,1000,1000]){
    const l=gerar(d,n,lotes,rng)
    if(!lotes.length)assert.deepEqual(l.jogos,d.jogos)
    assert.equal(l.jogos.length,n)
    for(const j of l.jogos){
      assert.equal(new Set(j).size,d.jogos[0].length)
      assert(!vistos.has(chave(j)))
      assert(!j.some(x=>l.analise.vetos.includes(x)))
      vistos.add(chave(j))
    }
    lotes.push(l)
  }
  for(const n of [0,-1,1.5,1001,NaN])assert.throws(()=>gerar(d,n))
 })
}
test('Custos e esgotamento de combinações com veto',()=>{
 assert.equal(estimar('mega',1,6).custo,6)
 assert.equal(estimar('mega',7,8).custo,1176)
 assert.equal(estimar('mega',1,20).custo,232560)
 assert.equal(estimar('lotofacil',1,15).custo,3.5)
 assert.equal(estimar('lotofacil',1,20).custo,54264)
 const d=JSON.parse(readFileSync('site/lotofacil.json'))
 let seed=42
 const rng=()=>((seed=seed*16807%2147483647)/2147483647)
 const primeiro=gerar(d,1000,[],rng,'Local',20)
 assert.throws(()=>gerar(d,772,[primeiro],rng,'Local',20),/771/)
 const segundo=gerar(d,771,[primeiro],rng,'Local',20)
 assert.equal(new Set([...primeiro.jogos,...segundo.jogos].map(chave)).size,1771)
})
