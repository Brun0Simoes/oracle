import {gerar} from './gerador.mjs'
export const $=s=>document.querySelector(s)
export const pad=x=>String(x).padStart(2,'0')
export const nums=x=>x.map(pad).join(' ')||'Nenhuma'
export const data=s=>new Date(s).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short',timeZone:'America/Sao_Paulo'})
export const tabela=(cab,linhas)=>'<div class="scroll"><table><thead><tr>'+cab.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+linhas.map(l=>'<tr>'+l.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const simbolos={
  table:'<rect x="2" y="3" width="20" height="18" rx="2"/><path d="M2 9h20M2 15h20M9 9v12"/>',
  grid:'<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
  clover:[0,90,180,270].map(a=>'<path transform="rotate('+a+' 12 12)" fill="currentColor" stroke="none" d="M11 11H5a4 4 0 0 1-1-7 4 4 0 0 1 7 1Z"/>').join(''),
  chart:'<path d="M4 20v-7M10 20V3M16 20V8M22 20v-5"/>',
  github:'<path fill="currentColor" stroke="none" d="M12 1a11 11 0 0 0-3.5 21.4c.55.1.75-.24.75-.54v-2c-3 .7-3.7-1.3-3.7-1.3-.5-1.2-1.2-1.5-1.2-1.5-1-.7.1-.7.1-.7 1.1.1 1.7 1.1 1.7 1.1 1 1.7 2.5 1.2 3.1.9.1-.7.4-1.2.7-1.5-2.4-.3-5-1.2-5-5.4 0-1.2.4-2.2 1.1-3-.1-.3-.5-1.4.2-3 0 0 .9-.3 3 1a11 11 0 0 1 5.5 0c2.1-1.3 3-1 3-1 .6 1.6.3 2.7.1 3 .7.8 1.2 1.8 1.2 3 0 4.3-2.6 5.1-5 5.4.4.4.8 1 .8 2v3c0 .3.2.6.7.5A11 11 0 0 0 12 1"/>',
  clock:'<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>',
  refresh:'<path d="M21 4v6h-6M3 20v-6h6M21 10A9 9 0 0 0 5 6M3 14a9 9 0 0 0 16 4"/>',
  copy:'<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M5 16H3V5a2 2 0 0 1 2-2h11v2"/>',
  download:'<path d="M3 15v5h18v-5M12 3v12m-5-5 5 5 5-5"/>',
  trend:'<path d="m3 16 6-8 6 6 6-9"/>'+[[3,16],[9,8],[15,14],[21,5]].map(([x,y])=>'<circle cx="'+x+'" cy="'+y+'" r="2" fill="white"/>').join('')
}
export const ico=(nome,t=19)=>'<svg aria-hidden="true" width="'+t+'" height="'+t+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+simbolos[nome]+'</svg>'
for(const x of document.querySelectorAll('[data-icon]'))x.insertAdjacentHTML('afterbegin',ico(x.dataset.icon,x.className==='git'?29:21))
$('#wave').innerHTML='<defs><linearGradient id="w"><stop stop-color="#9d33fc" stop-opacity="0"/><stop offset="0.48" stop-color="#df96ff"/><stop offset=".73" stop-color="#f0bcff"/><stop offset="1" stop-color="#9e34ff"/></linearGradient></defs>'+Array.from({length:38},(_,i)=>{
  let a=i/37
  return '<path d="M0 '+(170+a*80)+' C190 '+(-110+a*240)+' 205 '+(330-a*50)+' 370 '+(170-a*80)+' S500 '+(-120+450*a)+' 780 '+(195-220*a)+'" fill="none" stroke="url(#w)" stroke-width="1.15" opacity=".78"/>'
}).join('')

export function lotes(d,quantidade=0,modelo='V3.2',k=d.jogos[0].length){
  return new Promise((resolve,reject)=>{
    const req=indexedDB.open('oracle-modelo',1)
    req.onupgradeneeded=()=>req.result.createObjectStore('lotes',{autoIncrement:true})
    req.onerror=()=>reject(Error('Armazenamento indisponível. Ative os dados locais.'))
    req.onsuccess=()=>{
      const db=req.result,tx=db.transaction('lotes','readwrite'),store=tx.objectStore('lotes'),r=store.getAll()
      let saida,err
      tx.onabort=()=>{db.close();reject(err||Error('Não foi possível salvar os jogos. Exporte seu histórico e verifique o armazenamento.'))}
      tx.oncomplete=()=>{db.close();resolve(saida)}
      r.onsuccess=()=>{
        try{
          saida=r.result.filter(x=>x.modalidade===d.modalidade)
          if(quantidade||!saida.length){
            const lote=gerar(d,quantidade||d.jogos.length,saida,Math.random,modelo,k)
            store.add(lote);saida.push(lote)
          }
        }catch(e){err=e;tx.abort()}
      }
    }
  })
}
export function csv(nome,linhas){
  const t=linhas.map(r=>r.map(x=>'"'+String(Array.isArray(x)?x.flat().join(' '):x).replaceAll('"','""')+'"').join(';')).join('\r\n')
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob(['\ufeff'+t],{type:'text/csv;charset=utf-8'}))
  a.download=nome+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
