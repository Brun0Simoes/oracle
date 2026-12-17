"""Decisões pré-sorteio. Os resultados entram exclusivamente em observar()."""
from collections import deque
import numpy as np
from . import SEMENTE
from v3.cartelas import cartelas, moldes, mapear, validar

CAMINHOS = ("V3", "Sem suspensão", "Base", "Local", "Consenso", "Memória", "Resgate")
CORTES = CAMINHOS[3:]
POLITICAS = ("Livre", "Sem memória", "V3.1")


def local(ordem, tamanho, vetos):
    """Mesma lista de elegíveis do corte clássico, sem deslocar os demais."""
    fora = set(vetos)
    suplentes = iter(d for d in ordem[tamanho:] if d not in fora)
    return [next(suplentes) if d in fora else d for d in ordem[:tamanho]]


class Memoria:
    def __init__(self, n, k):
        self.n, self.k = n, k
        self.historico = deque(maxlen=30)
        self.falhas = np.zeros((11, 64))
        self.exposicao = np.zeros_like(self.falhas)

    def prever(self, p, empate, q):
        # Ordenar do menor para o maior risco de ter eliminado uma sorteada.
        ranks = np.array([np.argsort(np.lexsort((empate, -v))) for v in p[1:7]])
        votos = (ranks >= self.n-q).sum(0)
        consenso = np.lexsort((empate, -ranks.mean(0), -votos)).tolist()
        ultimo = self.historico[-1] if self.historico else np.zeros(self.n)
        recentes = np.sum(self.historico, axis=0) if self.historico else ultimo
        grupo = np.digitize(recentes-len(self.historico)*self.k/self.n, [-1.5, 1.5])
        # Cada posição é observada, inclusive nas regras que não foram escolhidas.
        chaves = np.vstack((ranks*10//self.n, votos, grupo, ultimo,
                            votos*6+grupo*2+ultimo, np.arange(self.n))).astype(int)
        ids = np.arange(len(chaves))[:, None], chaves
        total = self.exposicao[ids]+100
        media = (self.falhas[ids]+100*self.k/self.n)/total
        incerteza = np.sqrt(media*(1-media)/(total+1))
        risco = (media + .5*incerteza).mean(0)
        ordem = np.lexsort((empate, risco)).tolist()
        return consenso, ordem, risco, ids

    def observar(self, ids, y):
        self.historico.append(y)
        self.falhas *= .99
        self.exposicao *= .99
        np.add.at(self.exposicao, ids, 1)
        np.add.at(self.falhas, ids, np.broadcast_to(y, ids[1].shape))


class Seletor:
    def __init__(self, media):
        self.media = media
        self.janela = deque(maxlen=200)

    def decidir(self):
        if len(self.janela) < 200:
            return dict.fromkeys(POLITICAS, "V3"), [], [], "Aquecimento"
        valores = np.asarray(self.janela)
        metas, perto, vetadas = valores.transpose(2, 0, 1)
        pontos = 5*metas + perto
        dif = pontos - pontos[:, :1]
        total = dif.sum(0)
        blocos = dif.reshape(4, 50, -1).sum(1)
        suspender = ((blocos < 0).sum(0) >= 3) & (total < 0)
        ok = (((blocos > 0).sum(0) >= 3) &
              (total > dif.std(axis=0, ddof=1)*np.sqrt(200)) &
              (metas.sum(0) >= metas[:, 0].sum()) &
              (vetadas.sum(0) <= 200*self.media))
        ok[0] = True
        sem = ok.copy()
        sem[-2:] = False
        def melhor(filtro):
            return CAMINHOS[np.argmax(np.where(filtro, total, -np.inf))]
        escolhas = {"Livre": CAMINHOS[np.argmax(total)], "V3.1": melhor(ok), "Sem memória": melhor(sem)}
        suspensos = [m for i, m in enumerate(CAMINHOS) if suspender[i]]
        aptos = [m for i, m in enumerate(CAMINHOS) if ok[i]]
        return escolhas, suspensos, aptos, " | ".join(f"{m} {s/5:+.1f}" for m, s in zip(CAMINHOS, total))

    def observar(self, maximos, vetadas, alvo):
        self.janela.append([(int(maximos[m] >= alvo), int(maximos[m] >= alvo-1), vetadas.get(m, 0))
                            for m in CAMINHOS])


class Aprendiz:
    def __init__(self, mega):
        self.mega = mega
        self.n, self.k, self.q, self.tam, self.alvo = (60, 6, 6, 48, 4) if mega else (25, 15, 2, 23, 13)
        self.memoria = Memoria(self.n, self.k)
        self.seletor = Seletor(self.q*self.k/self.n)
        self.molde = moldes(mega)["Equilibrada" if mega else "Padrao"]

    def decidir(self, pred, popularidade, corte):
        ant, excl, acaso, ordem = cartelas(self.mega, pred, popularidade, corte)
        rng = np.random.default_rng(SEMENTE+corte)
        consenso, risco, valores, ids = self.memoria.prever(pred, rng.random(self.n), self.q)
        vetos = {"Corte V3": excl, "Acaso V3": acaso, "Local": excl,
                 "Consenso": consenso[:self.q], "Memória": risco[:self.q]}
        pos = {m: local(ordem, self.tam, vetos[m]) for m in CORTES[:-1]}
        # Recolocar metade do grupo vetado. Cada dezena ocupa exatamente a
        # posição de quem saiu, preservando o restante de todos os bilhetes.
        volta = [d for d in reversed(risco) if d in excl][:self.q//2]
        sai = [d for d in risco if d in pos["Local"]][:self.q//2]
        troca = dict(zip(sai, volta))
        pos["Resgate"] = [troca.get(d, d) for d in pos["Local"]]
        vetos["Resgate"] = sorted((set(excl)-set(volta)) | set(sai))
        jogos = {"V3": ant["V3"], "Sem suspensão": ant["V3 sem suspensão"],
                 "Base": ant["Equilibrada" if self.mega else "Adaptativo"],
                 "Corte V3": ant["Corte por erro"], "Acaso V3": ant["Corte aleatório"]}
        jogos.update({m: mapear(self.molde, lista) for m, lista in pos.items()})
        # Expor os previsores individuais e outros desenhos sem alterar a seleção 3.1.
        for m in ("Uniforme", "Equilibrada", "V3 sem popularidade",
                  "Bayes", "Ridge residual", "Rede neural", "XGBoost", "Athon", "Adaptativo",
                  "Poda por erro", "Genético", "Recozimento", "Popularidade", "Condicional"):
            jogos[m] = ant[m]
        escolhas, suspensos, aptos, saldos = self.seletor.decidir()
        for nome in POLITICAS:
            jogos[nome] = jogos[escolhas[nome]]
        for m, js in jogos.items():
            validar(js, self.mega)
            if m in vetos and any(d-1 in vetos[m] for j in js for d in j):
                raise ValueError("Veto desrespeitado")
        return dict(jogos=jogos, vetos=vetos, pos=pos, risco=valores, ids=ids, volta=volta, sai=sai,
                    escolhas=escolhas, suspensos=suspensos, aptos=aptos, saldos=saldos)

    def observar(self, plano, y, maximos):
        self.memoria.observar(plano["ids"], y)
        self.seletor.observar(maximos, {m: int(y[v].sum()) for m, v in plano["vetos"].items()}, self.alvo)
