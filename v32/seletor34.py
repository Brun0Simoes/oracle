"""Seleção temporal por modalidade. Decidir não recebe o resultado futuro."""
import numpy as np
from v3.cartelas import mapear
from .blocos import desenho

CONTROLES = {"Acaso V3", "Uniforme", "Amostra fixa"}
NOVOS = ("V3.4", "Líder 3.4", "Sem correção 3.4")


class Seletor34:
    def __init__(self, mega, nomes):
        self.n,self.k,self.alvo = (60,6,4) if mega else (25,15,13)
        self.nomes = tuple(m for m in nomes if m not in CONTROLES and m not in NOVOS)
        self.grades = desenho(mega)
        self.memoria = np.zeros((2,len(self.nomes)))
        self.tamanho = np.zeros(2)
        self.decaimento = np.exp2(-1/np.array([100.,500.]))
        self.omissoes = np.zeros(self.n)
        self.erros = np.zeros(self.n)
        self.total = 0

    def decidir(self, jogos, ordem_base):
        curto,longo = self.memoria/(self.tamanho[:,None]+100)
        notas = .4*curto+.6*longo
        ids = sorted(range(len(notas)), key=lambda i:-notas[i])
        # Não multiplicar a influência de políticas que hoje têm os mesmos jogos.
        escolhidos, vistos = [], set()
        for i in ids:
            assinatura = frozenset(map(frozenset,jogos[self.nomes[i]]))
            if assinatura in vistos:
                continue
            vistos.add(assinatura)
            escolhidos.append(i)
            if len(escolhidos)==4:
                break
        pesos = np.array([4,3,2,1][:len(escolhidos)],float)
        pesos /= pesos.sum()
        suporte = np.zeros(self.n)
        base = np.empty(self.n)
        base[ordem_base] = np.linspace(1,-1,self.n)
        for i,peso in zip(escolhidos,pesos):
            x = np.array(jogos[self.nomes[i]])-1
            # A presença favorece a dezena. Com frequência igual, avaliar os parceiros.
            freq = np.bincount(x.ravel(),minlength=self.n)
            parceiros = np.bincount(x.ravel(),weights=(base[x].sum(1)[:,None]-base[x]).ravel(),
                                     minlength=self.n)/((self.k-1)*np.maximum(1,freq))
            sinal = freq-freq.mean()+.5*parceiros
            suporte += peso*sinal/max(1,float(abs(sinal).max()))
        bruto = .8*suporte+.2*base
        def ordenar(notas):
            return np.lexsort((np.arange(self.n),-base,-notas)).tolist()
        antes = ordenar(bruto)
        # Memória dos erros nas posições baixas, observados mesmo com a correção ativa.
        corte = self.n//5
        baixas = antes[-corte:]
        ajuste = np.zeros(self.n)
        ajuste[baixas] = np.clip(2*self.erros[baixas]/(self.omissoes[baixas]+50),0,.15)
        ordem = ordenar(bruto+ajuste)
        nomes = [self.nomes[i] for i in escolhidos]
        voltam = sorted({d+1 for d in baixas}-set(d+1 for d in ordem[-corte:]))
        self.ordem = ordem
        self.baixas = baixas
        self.relatorio = dict(total=self.total, selecionados=nomes, pesos=pesos.tolist(),
                              ranking=[[self.nomes[i],float(notas[i]),float(curto[i]),float(longo[i])] for i in ids],
                              antes=[d+1 for d in antes], ordem=[d+1 for d in ordem], voltam=voltam,
                              revisao=[[d+1,float(self.omissoes[d]),float(self.erros[d]),float(ajuste[d])]
                                       for d in baixas])
        return {"V3.4":mapear(self.grades[self.k],ordem),
                "Líder 3.4":jogos[nomes[0]],
                "Sem correção 3.4":mapear(self.grades[self.k],antes)}

    def observar(self,maximos,y):
        # O placar compara cada previsão ao conjunto dos concorrentes no mesmo concurso.
        pontos = np.asarray([maximos[m] for m in self.nomes])
        recompensa = (5*(pontos>=self.alvo) + (pontos>=self.alvo-1)
                      + 2*(pontos>=self.alvo+1))
        self.memoria *= self.decaimento[:,None]
        self.memoria += recompensa-recompensa.mean()
        self.tamanho = self.decaimento*self.tamanho+1
        self.omissoes *= self.decaimento[1]
        self.erros *= self.decaimento[1]
        self.omissoes[self.baixas] += 1
        self.erros[self.baixas] += y[self.baixas]-self.k/self.n
        self.total += 1
