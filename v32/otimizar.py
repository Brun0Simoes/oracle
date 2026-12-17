"""Busca reproduzível de grades sem consultar nenhum concurso histórico."""
import json
import random
import numpy as np
from . import RAIZ
from v3.cartelas import moldes


def candidatas(n=64):
    rng = random.Random(3217)
    jogos = [set(j) for j in moldes(False)["Equilibrada"]]
    yield [sorted(j) for j in jogos]
    passos = 0
    for _ in range(500000):
        a,b = rng.sample(range(10),2)
        x,y = jogos[a], jogos[b]
        u,v = rng.choice(sorted(x-y)), rng.choice(sorted(y-x))
        p,q = x ^ {u,v}, y ^ {u,v}
        if all(8 <= len(j & p) <= 9 and 8 <= len(j & q) <= 9
               for i,j in enumerate(jogos) if i not in (a,b)):
            jogos[a],jogos[b] = p,q
            passos += 1
            if passos % 25 == 0:
                yield [sorted(j) for j in jogos]
                if passos == n*25:
                    return


def universo():
    blocos=[]
    for i in range(0,1<<25,1<<20):
        x=np.arange(i,i+(1<<20),dtype=np.uint32)
        blocos.append(x[np.bitwise_count(x)==15])
    return np.concatenate(blocos)


def medir(jogos,resultados):
    maximos=np.zeros(len(resultados),dtype=np.uint8)
    for j in jogos:
        mask=sum(1<<i for i in j)
        np.maximum(maximos,np.bitwise_count(resultados & mask),out=maximos)
    return [int(np.count_nonzero(maximos>=k)) for k in (11,12,13)]


if __name__=="__main__":
    sorteios=universo()
    for i,grade in enumerate(candidatas()):
        pontos=medir(grade,sorteios)
        if not i:
            anterior=melhor=pontos
            escolha=grade
        if pontos[1]>=anterior[1] and pontos[2]==anterior[2] and pontos[0]>melhor[0]:
            escolha,melhor=grade,pontos
    print(i+1,anterior,melhor)
    arquivo=RAIZ/"v32"/"grade.json"
    arquivo.write_text(json.dumps(dict(avaliadas=i+1,anterior=anterior,melhor=melhor,grade=escolha))+"\n",encoding="utf8")
