"""Desenhos para lotes ampliados, sem consultar os resultados dos sorteios."""
from functools import lru_cache
from itertools import combinations
import random


def mega():
    # 40 trios e 20 pares de bilhetes. Cada par compartilha exatamente cinco posições.
    corte={tuple(sorted((i,(i+1)%8,(i+j)%8))) for i in range(8) for j in (3,4)}
    grupos=[t for t in combinations(range(8),3) if t not in corte]
    for a,b in combinations(range(8),2):
        grupos.extend([(a,b)]*(5-sum(a in t and b in t for t in grupos)))
    jogos=[[i for i,t in enumerate(grupos) if b in t] for b in range(8)]
    assert len(grupos)==60 and all(len(j)==20 for j in jogos)
    # Emparelhamento de 48 vagas com posições distintas, em rodadas de oito.
    dono={}
    def alocar(v,usados):
        for i in jogos[v%8]:
            if i not in usados:
                usados.add(i)
                if i not in dono or alocar(dono[i],usados):
                    dono[i]=v
                    return True
        return False
    for v in range(48):
        if not alocar(v,set()):
            raise ValueError("Falha no emparelhamento das dezenas")
    for i in range(60):
        if i not in dono:
            dono[i]=len(dono)
    ordem=[sorted((dono[i] for i in j),key=lambda x:(x%8!=b or x>=48,x)) for b,j in enumerate(jogos)]
    return {k:[j[:k] for j in ordem] for k in range(6,21)}


def loto():
    # Complementos de seis posições. Os trios cíclicos usam distâncias 1, 2 e 3.
    grupos=[(i,(i+1)%10,(i+3)%10) for i in range(10)]
    grupos += [(i,(i+4)%10) for i in range(10)]+[(i,i+5) for i in range(5)]
    fora=[{i for i,g in enumerate(grupos) if b in g} for b in range(10)]
    todas=set(range(25))
    def dentro(f):
        return [sorted(todas-j) for j in f]
    # Complementos de cinco posições. Linhas e colunas de um quadrado de ordem cinco.
    # As vagas preferem posições que já estejam fora dos dois bilhetes de 19.
    linhas=[0,2,4,6,8]
    colunas=[1,3,5,7,9]
    pares=[(a,b) for a in linhas for b in colunas]
    livres=todas.copy()
    grade=[set() for _ in range(10)]
    for a,b in pares:
        i=max(sorted(livres),key=lambda i:(int(i in fora[a])+int(i in fora[b]),len(grupos[i])))
        livres.remove(i)
        grade[a].add(i)
        grade[b].add(i)
    saida={20:dentro(grade),19:dentro(fora)}
    rng=random.Random(332)
    # Construir 18 a 15 dezenas mantendo cada par de bilhetes a pelo menos 4 trocas.
    # A cartela simples também precisa estar contida na grade de 20.
    for _ in range(2000):
        f=[j.copy() for j in fora]
        for k in range(18,14,-1):
            ids=list(range(10))
            rng.shuffle(ids)
            for i in ids:
                faltam=grade[i]-f[i]
                escolhas=faltam or (todas-f[i])
                def custo(d):
                    usos=sum(d in j for j in f)
                    pico=max(len((f[i]|{d})&j) for x,j in enumerate(f) if x!=i)
                    return (pico>21-k,pico+usos/3,rng.random())
                f[i].add(min(sorted(escolhas),key=custo))
            saida[k]=dentro(f)
            if any(len(set(a)&set(b))>k-4 for a,b in combinations(saida[k],2)):
                break
        else:
            if all(set(a)<=set(b) for a,b in zip(saida[15],saida[20])):
                return saida
    raise ValueError("Grade incompleta")


@lru_cache(maxsize=2)
def desenho(eh_mega):
    return mega() if eh_mega else loto()
