import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gerar,chave} from '../site/gerador.mjs'
for(const mod of ['mega','lotofacil']){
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
      assert(!j.some(x=>d.analise.vetos.includes(x)))
      vistos.add(chave(j))
    }
    lotes.push(l)
  }
  for(const n of [0,-1,1.5,1001,NaN])assert.throws(()=>gerar(d,n))
 })
}
