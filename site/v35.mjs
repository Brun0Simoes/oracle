// Reconstrução independente da cartela, com as ordens do dia e os dois moldes.
export function reconstruir35(d,i){
  const [n,origem,troca,bilhete,metodo,janela,linha,confirma]=d.trilha35[i]
  const [concurso,corte,,ordem]=d.trilha[i]
  if(n!==concurso)throw Error('Históricos desalinhados')
  const mapear=(molde,ord)=>molde.map(linha=>linha.map(x=>ord[x]).sort((a,b)=>a-b))
  const base=mapear(d.molde35,origem),v34=mapear(d.molde34,ordem)
  const [sai,entra]=troca,[a,b]=bilhete
  const dezena=base.map(j=>j.map(x=>x===sai?entra:x).sort((x,y)=>x-y))
  const parcial=base.map((j,p)=>p+1===a?v34[b-1]:j)
  const ajuste=base.map((j,p)=>p+1===linha?dezena[p]:j)
  const opcoes={[d.seletor35.base]:base,'V3.4':v34,'Dezena 3.5':dezena,'Bilhete 3.5':parcial}
  const resultado=d.concursos[n-1]
  const pontos=js=>js.map(j=>j.filter(x=>resultado.jogo.includes(x)).length)
  const jogos=opcoes[metodo]
  const acertos=pontos(jogos)
  const alvo=d.modalidade==='mega'?4:13
  const max=js=>Math.max(...pontos(js))
  const saldo=Number(Math.max(...acertos)>=alvo)-Number(max(base)>=alvo)
  return {n,corte,resultado,metodo,janela,troca,bilhete,jogos,acertos,saldo,linha,confirma,
    maximos:[max(base),max(v34),max(dezena),max(parcial),max(opcoes[janela]),max(ajuste),max(confirma?parcial:base)]}
}

export function historico35(d){
  const lista=js=>js.map(j=>j.map(x=>String(x).padStart(2,'0')).join(' ')).join(' / ')
  return [['Concurso','Base até','Data','Grupo','Referência','Escolha 3.5','Escolha Janela',
    'Proposta de dezena (sai, entra)','Proposta de bilhete (sai, entra da V3.4)',
    'Melhor referência','Melhor V3.4','Melhor Dezena','Melhor Bilhete','Melhor Janela',
    'Melhor Ajuste','Melhor Confirmação','Bilhete ajustado','Confirmada pela V3.3','Jogos V3.5','Acertos V3.5','Saldo na meta','Sorteadas'],
    ...d.trilha35.map((_,i)=>{
      const r=reconstruir35(d,i)
      return [r.n,r.corte,r.resultado.data,r.resultado.grupo,d.seletor35.base,r.metodo,r.janela,
              r.troca,r.bilhete,...r.maximos,r.linha,r.confirma,lista(r.jogos),r.acertos,r.saldo,r.resultado.jogo]
    })]
}
