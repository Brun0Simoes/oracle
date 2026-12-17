"""Modelos adicionais. Cada previsão é fechada antes de observar o bloco do dia."""
import numpy as np
from . import classicos_mega as mg, classicos_loto as lf
from .blocos import desenho
from v3.cartelas import mapear

# Índices (a partir de 1) da busca original nas 184.756 seleções de 10 entre 20.
MISTURAS = [
    ([2,3,4,5,6,7,8,9,10],[3]), ([2,3,4,5,6,7,8,9],[3,4]),
    ([2,3,4,5,6,7,8],[4,7,8]), ([3,4,5,6,7,8],[1,2,4,8]),
    ([3,4,5,7,8],[1,5,6,9,10]), ([3,4,5,7],[1,3,5,6,9,10]),
    ([3,4,5],[1,2,3,5,6,9,10]), ([3,4],[1,2,3,5,6,7,9,10]),
    ([3],[1,2,3,5,6,7,8,9,10])]
MIX = {f"Grade {len(a)} + Base {len(b)}":(a,b) for a,b in MISTURAS}
MEGA = ("Duas bases","Rodízio","Ampla","Duplas","Base 24","Base 12")
LOTO = (*lf.METODOS,*MIX)


class Extensoes:
    def __init__(self,mega):
        self.mega=mega
        self.h=mg.Historico(60,6) if mega else lf.Estado()
        self.n,self.k=(60,6) if mega else (25,15)
        self.amostras=np.zeros((6,5))
        self.desvios=np.zeros((6,5))
        self.linhas=np.arange(6)[:,None]
        self.moldes=desenho(mega)

    def prever(self,posicoes,grade,ordem):
        # Estimar acertos acima/abaixo do uniforme por modelo e por quintil de posição.
        # O equivalente a cem concursos uniformes reduz o efeito de poucas observações.
        self.faixas=posicoes*5//self.n
        delta=self.desvios/(self.amostras+100*self.n/5)
        notas=delta[self.linhas,self.faixas].mean(0)
        consenso=1-2*posicoes.mean(0)/(self.n-1)
        combinado=.8*notas+.2*consenso*np.std(notas)
        ranking=np.lexsort((np.arange(self.n),-consenso,-combinado)).tolist()
        self.ordem=ranking
        self.ajuste=dict(ordem=[x+1 for x in ranking],notas=combinado.tolist(),desvios=delta.tolist())
        saida={"V3.3":mapear(self.moldes[self.k],ranking),
               "Calibração":mapear(grade,ranking)}
        if self.mega:
            # Duas metades de quatro jogos, cada metade sem repetição interna.
            # A segunda usa uma transposição para evitar bilhetes iguais aos da primeira.
            freq=self.h.ranking()[:24]
            base=[tuple(sorted(freq[i::4])) for i in range(4)]
            alternativas=[[d+1 for d in ordem[i:24:4]] for i in range(4)]
            for i in range(4):
                if tuple(sorted(alternativas[i])) in base:
                    j=(i+1)%4
                    alternativas[i][0],alternativas[j][0]=alternativas[j][0],alternativas[i][0]
            saida.update(mg.estrategias(self.h,self.h.ultimo+1,base+alternativas))
        else:
            jogos=self.h.alternativas()
            for nome,(a,b) in MIX.items():
                jogos[nome]=[jogos["Grade 25"][i-1] for i in a]+[jogos["Base 18"][i-1] for i in b]
            saida.update({m:[lf.dezenas(j) for j in js] for m,js in jogos.items()})
        return saida

    def aprender(self,y):
        self.amostras*=.995
        self.desvios*=.995
        np.add.at(self.amostras,(self.linhas,self.faixas),1)
        np.add.at(self.desvios,(self.linhas,self.faixas),y-self.k/self.n)
