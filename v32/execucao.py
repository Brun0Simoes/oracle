from collections import defaultdict,Counter
from .motor import Motor, CAMINHOS
from v3.previsao import estimar, popularidade, blocos
from v3.cenarios import referencia
from v3.cartelas import mapear, moldes, validar
from . import RAIZ
from .extensoes import Extensoes, MEGA, LOTO
from .seletor34 import Seletor34, NOVOS
from .seletor35 import Seletor35, NOVOS35, DEZENA, BILHETE, AJUSTE, DUPLA
import json
from scipy.stats import binom
from math import comb
import numpy as np

METODOS = ("V3.2","V3.1","Local","Revisão","Recuperação","V3","Cobertura",
           "Sem suspensão","Base","Corte V3","Acaso V3","Consenso","Memória","Resgate",
           "Livre","Sem memória","Bayes","Ridge residual","Rede neural","XGBoost","Athon",
           "Adaptativo","Poda por erro","Genético","Recozimento","Popularidade","Condicional")


def metodos(mega):
    return (*NOVOS35,*NOVOS,"V3.3","Calibração",*METODOS,"Equilibrada","Uniforme","V3 sem popularidade",
            *(MEGA if mega else LOTO))


def catalogo(p, mega):
    """Resolver os vetos da política realmente executada, sem transferi-los entre modelos."""
    efetivo = dict(p["escolhas"])
    efetivo.update(p["escolhas35"])
    efetivo["V3.2"] = p["analise"]["metodo"]
    efetivo["Recuperação"] = p["analise"]["recuperado"] or efetivo["V3.1"]
    lider=p["lider34"]
    efetivo["Líder 3.4"]=efetivo.get(lider,lider)
    revisao = {x+1 for x in p["vetos"]["Local"]}
    if p["analise"]["revisao"]:
        volta, sai = p["analise"]["revisao"]
        revisao.remove(volta)
        revisao.add(sai)
    saida = {}
    for nome in metodos(mega):
        metodo = efetivo.get(nome,nome)
        vetos = sorted(revisao if metodo=="Revisão" else [x+1 for x in p["vetos"].get(metodo,[])])
        jogos = p["jogos"][nome]
        validar(jogos,mega)
        if any(set(j).intersection(vetos) for j in jogos):
            raise ValueError(f"Veto incompatível em {nome}")
        saida[nome] = dict(metodo=metodo, vetos=vetos, jogos=jogos)
    return saida


def rodar(dados,mega):
    motor=Motor(mega)
    extra=Extensoes(mega)
    nomes=metodos(mega)
    auto=Seletor34(mega,[m for m in nomes if m not in NOVOS35])
    seletor35=Seletor35(mega)
    trilha35=[]
    trilha=[]
    a=motor.a
    pred,y,_=estimar(dados,a.n,a.k,200 if mega else 30)
    beta,_=popularidade(dados,y)
    ini,limite,div=(1140,3099,2120) if mega else (31,3855,2855)
    stats=defaultdict(lambda:defaultdict(Counter))
    auditoria=[]
    desenho = json.loads((RAIZ/"v32"/"grade.json").read_text(encoding="utf8"))
    grade = moldes(True)["Equilibrada"] if mega else desenho["grade"]
    for bloco in blocos(dados):
        i=bloco[0]
        if i+1<ini:
            for j in bloco:
                extra.h.incluir(j+1,dados[j]["jogo"])
            continue
        p=motor.decidir(pred[i],beta[i],i)
        # Mediana das posições de seis previsores. Nenhum resultado do dia entra aqui.
        posicoes=np.argsort(np.argsort(-pred[i,1:7],axis=1,kind="stable"),axis=1)
        ordem=np.lexsort((np.arange(a.n),posicoes.mean(0),np.median(posicoes,axis=0)))
        p["jogos"]["Cobertura"]=mapear(grade,ordem.tolist())
        p["jogos"].update(extra.prever(posicoes,grade,ordem.tolist()))
        p["jogos"].update(auto.decidir(p["jogos"],extra.ordem))
        decisao=auto.relatorio
        p["lider34"]=decisao["selecionados"][0]
        p["jogos"].update(seletor35.decidir(p["jogos"],decisao["ordem"],extra.ajuste["ordem"]))
        rel=seletor35.relatorio
        p["escolhas35"]=rel["escolhas"]
        origem=extra.ordem if mega else p["pos"]["Local"]
        if not mega:
            for nome in (DEZENA,BILHETE,AJUSTE,DUPLA):
                usadas=set().union(*p["jogos"][nome])
                p["vetos"][nome]=[x for x in p["vetos"]["Local"] if x+1 not in usadas]
                if nome==DEZENA and rel["troca"]:
                    p["vetos"][nome].append(rel["troca"][0]-1)
        if i==len(dados):
            break
        det=p["analise"]
        for j in bloco:
            r=dados[j]
            extra.h.incluir(j+1,r["jogo"])
            extra.aprender(y[j])
            if r["grupo"]=="Especial":
                continue
            if dados[i-1]["data"]>=r["data"]:
                raise ValueError("Data de corte inválida")
            s=set(r["jogo"])
            pontos={m:[len(s.intersection(x)) for x in jogos] for m,jogos in p["jogos"].items()}
            mx={m:max(v) for m,v in pontos.items()}
            trilha35.append([j+1,[x+1 for x in origem],rel["troca"],rel["bilhete"],
                             rel["escolhas"]["V3.5"],rel["escolhas"]["Janela 3.5"],
                             rel["linha"],rel["confirma"]])
            seletor35.observar(mx)
            auto.observar(mx,y[j])
            trilha.append([j+1,i,[nomes.index(m) for m in decisao["selecionados"]],
                           decisao["ordem"],decisao["voltam"]])
            if j<limite:
                grupos=["Viradas"] if r["grupo"]=="Virada" else ["Completo","Inicial" if j+1<=div else "Final"]
                for g in grupos:
                    for m in nomes:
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
                                 *[mx[m] for m in nomes],pontos["V3.2"],p["jogos"]["V3.2"]])
            motor.observar(p,y[j],mx)
    for g,tab in stats.items():
        n=tab["V3.2"]["n"]
        ac=referencia(mega,n,a.alvo)
        prob=(8 if mega else 10)*sum(comb(a.k,h)*comb(a.n-a.k,a.k-h)
                                     for h in range(a.alvo,a.k+1))/comb(a.n,a.k)
        for metodo,c in tab.items():
            # A grade condicional concentra prêmios. Não aplicar o teto de cobertura a ela.
            if metodo in METODOS and metodo!="Condicional":
                c["cauda"]=float(binom.sf(c["meta"]-1,n,prob))
        tab["Acaso"]=dict(n=n,meta=ac["esperado_concursos"],faixa=np.quantile(ac["concursos"],[.025,.975]).tolist())
    return dict(analise=p["analise"], jogos=p["jogos"]["V3.5"], caminhos={m:p["jogos"][m] for m in CAMINHOS},
                seletor35=rel,trilha35=trilha35,molde35=auto.grades[a.k] if mega else a.molde,
                seletor=auto.relatorio, trilha=trilha, molde34=auto.grades[a.k],
                blocos34={k:mapear(g,auto.ordem) for k,g in auto.grades.items()},
                modelos=catalogo(p,mega), metodos=nomes, cobertura=None if mega else desenho,
                calibracao=extra.ajuste, ampliadas={k:mapear(g,extra.ordem) for k,g in extra.moldes.items()},
                historico=stats, auditoria=auditoria, concursos=dados, corte=len(dados),
                data=dados[-1]["data"], modalidade="mega" if mega else "lotofacil", versao="3.5")
