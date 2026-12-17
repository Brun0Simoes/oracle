"""Tabela pareada e contagem dos resultados posteriores ao estudo da 3.5."""
from collections import Counter
import json
from . import RAIZ
from .seletor35 import NOVOS35
from v3.cartelas import mapear


def comparar(d):
    alvo=4 if d["modalidade"]=="mega" else 13
    base=d["seletor35"]["base"]
    nomes=d["metodos"]
    indices={m:10+nomes.index(m) for m in nomes}
    regulares=[r for r in d["auditoria"] if r[3]!="Viradas"]
    for nome in (*NOVOS35,"V3.4","V3.3","V3.2","V3.1","V3","Local"):
        c=d["historico"]["Completo"][nome]
        dif=Counter(int(r[indices[nome]]>=alvo)-int(r[indices[base]]>=alvo) for r in regulares)
        assert dif[1]-dif[-1]==c["meta"]-d["historico"]["Completo"][base]["meta"]
        yield (nome,c["meta"],d["historico"]["Final"][nome]["meta"],dif[1],dif[-1],
               *(c.get(str(k),0) for k in range(alvo,alvo+3)))


def posteriores(d):
    # Limites da publicação original. Não usar os concursos novos para escolher regras.
    inicio=3099 if d["modalidade"]=="mega" else 3856
    for t,u in zip(d["trilha35"],d["trilha"],strict=True):
        n,ordem,troca,bilhete,escolha=t[:5]
        if n<=inicio:
            continue
        assert u[0]==n and u[1]<n
        base=mapear(d["molde35"],[x-1 for x in ordem])
        v34=mapear(d["molde34"],[x-1 for x in u[3]])
        jogos=list(base)
        if escolha=="V3.4":
            jogos=v34
        elif escolha=="Dezena 3.5" and troca:
            jogos=[[troca[1] if x==troca[0] else x for x in j] for j in base]
        elif escolha=="Bilhete 3.5" and bilhete:
            jogos[bilhete[0]-1]=v34[bilhete[1]-1]
        r=d["concursos"][n-1]
        s=set(r["jogo"])
        yield (n,r["grupo"],escolha,*(max(len(s.intersection(j)) for j in js) for js in (base,v34,jogos)))


if __name__=="__main__":
    for m in ("mega","lotofacil"):
        d=json.loads((RAIZ/"site"/(m+".json")).read_text(encoding="utf8"))
        print(m,"referência",d["seletor35"]["base"])
        print("Método | Meta | Final | Ganhos | Perdas | Bilhetes por faixa")
        for linha in comparar(d):
            print(*linha,sep=" | ")
        print("Média aleatória",d["historico"]["Completo"]["Acaso"])
        print("Após o corte da V3.5 | Grupo | Escolha | Referência | V3.4 | V3.5")
        for linha in posteriores(d):
            print(*linha,sep=" | ")
