from collections import defaultdict,Counter
from .motor import Motor, CAMINHOS
from v3.previsao import estimar, popularidade, blocos
from v3.cenarios import referencia
from scipy.stats import binom
from math import comb
import numpy as np

METODOS = ("V3.2","V3.1","Local","Revisão","Recuperação","V3")


def rodar(dados,mega):
    motor=Motor(mega)
    a=motor.a
    pred,y,_=estimar(dados,a.n,a.k,200 if mega else 30)
    beta,_=popularidade(dados,y)
    ini,limite,div=(1140,3099,2120) if mega else (31,3855,2855)
    stats=defaultdict(lambda:defaultdict(Counter))
    auditoria=[]
    for bloco in blocos(dados):
        i=bloco[0]
        if i+1<ini:
            continue
        p=motor.decidir(pred[i],beta[i],i)
        if i==len(dados):
            break
        det=p["analise"]
        for j in bloco:
            r=dados[j]
            if r["grupo"]=="Especial":
                continue
            if dados[i-1]["data"]>=r["data"]:
                raise ValueError("Data de corte inválida")
            s=set(r["jogo"])
            pontos={m:[len(s.intersection(x)) for x in jogos] for m,jogos in p["jogos"].items()}
            mx={m:max(v) for m,v in pontos.items()}
            if j<limite:
                grupos=["Viradas"] if r["grupo"]=="Virada" else ["Completo","Inicial" if j+1<=div else "Final"]
                for g in grupos:
                    for m in METODOS:
                        c=stats[g][m]
                        c.update(pontos[m])
                        c["n"]+=1
                        c["meta"]+=mx[m]>=a.alvo
                        c["aux"]+=mx[m]>=(3 if mega else 11)
                        c["melhor"]=max(c["melhor"],mx[m])
                        for ref in ("V3.1","Local"):
                            c["ganhou"+ref]+=mx[m]>=a.alvo>mx[ref]
                            c["perdeu"+ref]+=mx[ref]>=a.alvo>mx[m]
                        c["revisoes"]+=bool(det["revisao"])
                        c["recuperacoes"]+=bool(det["recuperado"])
                        c["falsos"]+=len(s.intersection(det["vetos"] if m=="V3.2" else det["iniciais"])) if m in ("V3.2","Local") else 0
                        c["antes"]+=len(s.intersection(det["iniciais"]))
                        c["apos"]+=len(s.intersection(det["iniciais"])) + (
                            int(det["revisao"][1] in s)-int(det["revisao"][0] in s) if det["revisao"] else 0)
                        c["suspensas"]+=any(mx[b]>=a.alvo for b in p["suspensos"]) and mx[m]<a.alvo
                auditoria.append([j+1,i,r["data"],grupos[-1],det["metodo"],det["iniciais"],det["revisao"],
                                 det["vetos"],sorted(s.intersection(det["vetos"])),p["suspensos"],
                                 *[mx[m] for m in METODOS],pontos["V3.2"],p["jogos"]["V3.2"]])
            motor.observar(p,y[j],mx)
    for g,tab in stats.items():
        n=tab["V3.2"]["n"]
        ac=referencia(mega,n,a.alvo)
        prob=(8 if mega else 10)*sum(comb(a.k,h)*comb(a.n-a.k,a.k-h)
                                     for h in range(a.alvo,a.k+1))/comb(a.n,a.k)
        for c in tab.values():
            c["cauda"]=float(binom.sf(c["meta"]-1,n,prob))
        tab["Acaso"]=dict(n=n,meta=ac["esperado_concursos"],faixa=np.quantile(ac["concursos"],[.025,.975]).tolist())
    return dict(analise=p["analise"], jogos=p["jogos"]["V3.2"], caminhos={m:p["jogos"][m] for m in CAMINHOS},
                historico=stats, auditoria=auditoria, concursos=dados, corte=len(dados),
                data=dados[-1]["data"], modalidade="mega" if mega else "lotofacil", versao="3.2")
