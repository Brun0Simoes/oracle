"""V3.5. Comparação pareada das alterações com uma referência por modalidade."""
from collections import deque

DEZENA = "Dezena 3.5"
BILHETE = "Bilhete 3.5"
JANELA = "Janela 3.5"
AJUSTE = "Ajuste 3.5"
DUPLA = "Confirmação 3.5"
NOVOS35 = ("V3.5", DEZENA, BILHETE, JANELA, AJUSTE, DUPLA)
ALTERNATIVAS = (DEZENA, BILHETE, "V3.4")


class Seletor35:
    def __init__(self, mega):
        self.mega=mega
        self.base="V3.3" if mega else "Local"
        self.alvo=4 if mega else 13
        self.n=0
        self.ganhos=dict.fromkeys(ALTERNATIVAS,0)
        self.perdas=dict.fromkeys(ALTERNATIVAS,0)
        self.janela={m:deque(maxlen=250) for m in ALTERNATIVAS}

    def decidir(self, jogos, ordem34, ordem33):
        base=jogos[self.base]
        pos={x:i for i,x in enumerate(ordem34)}
        usadas=set().union(*base)
        entra=min(pos.keys()-usadas,key=pos.get)
        sai=max(usadas,key=pos.get)
        troca=pos[entra]<pos[sai]
        dezena=[tuple(sorted(entra if troca and x==sai else x for x in j)) for j in base]

        # Com interseção < k - 4, dois bilhetes não podem atingir k-2 juntos.
        # Priorizar a melhor soma de posições sem reduzir a cobertura de 4+ / 13+.
        limite=self.alvo-3
        custo=lambda j: sum(pos[x] for x in j)
        candidatos=[]
        for b,j in enumerate(jogos["V3.4"]):
            conflitos=[a for a,r in enumerate(base) if len(set(j).intersection(r))>limite]
            if len(conflitos)>1:
                continue
            for a in conflitos or range(len(base)):
                ganho=custo(base[a])-custo(j)
                if ganho>0:
                    candidatos.append((ganho,a,b))
        bilhete=list(base)
        substituicao=[]
        if candidatos:
            ganho,a,b=max(candidatos)
            bilhete[a]=jogos["V3.4"][b]
            substituicao=[a+1,b+1]

        # Controles exploratórios independentes da promoção automática.
        # Uma única ocorrência, preferindo a linha com maior queda de sobreposição.
        ajuste=list(base)
        linha=0
        if troca:
            def reducao(i):
                return sum(len(set(base[i])&set(j))**2-len(set(dezena[i])&set(j))**2
                           for p,j in enumerate(base) if p!=i)
            i=max((p for p,j in enumerate(base) if sai in j),key=reducao)
            ajuste[i]=dezena[i]
            linha=i+1
        # Confirmação exige também uma soma de posições menor pela ordem da V3.3.
        pos33={x:i for i,x in enumerate(ordem33)}
        confirma=bool(substituicao and sum(map(pos33.get,bilhete[a]))<sum(map(pos33.get,base[a])))

        # Todas as alternativas continuam em observação, inclusive as rejeitadas.
        placar=[]
        for m in ALTERNATIVAS:
            saldo=self.ganhos[m]-self.perdas[m]
            recente=sum(self.janela[m])
            placar.append(dict(nome=m,ganhos=self.ganhos[m],perdas=self.perdas[m],
                               saldo=saldo,recente=recente,
                               apto=self.n>=100 and saldo>=2 and recente>0))
        def escolher(estavel):
            aptos=[r for r in placar if (r["apto"] if estavel else self.n>=100 and r["recente"]>0)]
            if not aptos:
                return self.base
            criterio=("saldo","recente") if estavel else ("recente","saldo")
            return max(aptos,key=lambda r:tuple(r[c] for c in criterio))["nome"]
        escolhas={"V3.5":escolher(True),JANELA:escolher(False)}
        opcoes={DEZENA:dezena,BILHETE:bilhete,self.base:base,"V3.4":jogos["V3.4"]}
        self.relatorio=dict(base=self.base,n=self.n,placar=placar,escolhas=escolhas,
                            troca=[sai,entra] if troca else [],bilhete=substituicao,
                            linha=linha,confirma=confirma)
        return {DEZENA:dezena,BILHETE:bilhete,AJUSTE:ajuste,DUPLA:bilhete if confirma else base,
                **{m:opcoes[v] for m,v in escolhas.items()}}

    def observar(self,maximos):
        base=int(maximos[self.base]>=self.alvo)
        for m in ALTERNATIVAS:
            dif=int(maximos[m]>=self.alvo)-base
            self.ganhos[m]+=int(dif>0)
            self.perdas[m]+=int(dif<0)
            self.janela[m].append(dif)
        self.n+=1
