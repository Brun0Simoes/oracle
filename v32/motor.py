"""Escolhas causais, acompanhadas de sua justificativa numérica."""
from collections import defaultdict, deque
from . import SEMENTE
from v31.aprendiz import Aprendiz, CAMINHOS
from v3.cartelas import mapear, validar
import numpy as np


def simular_trocas(a, plano, corte):
    """Lucro/perda de cobertura em cenários comuns. Calcula todas as trocas em paralelo."""
    vetos, ordem = plano["vetos"]["Local"], plano["pos"]["Local"]
    chaves = np.random.default_rng(SEMENTE+32000+corte).exponential(size=(256,a.n))
    chaves[128:, vetos] /= 1.7
    ids = np.argpartition(chaves, a.k-1, axis=1)[:, :a.k]
    y = np.zeros_like(chaves, dtype=np.int16)
    y[np.arange(len(y))[:,None], ids] = 1
    inc = np.array([[int(i in j) for j in a.molde] for i in range(a.tam)], dtype=np.int16)
    pontos = y[:,ordem] @ inc
    melhor = pontos.max(1)
    alvo = a.alvo-1
    # Cada bilhete afetado varia em no máximo 1. Ganho exige um quase
    # acerto afetado. Perda exige que todos os que atingiram o limiar caiam.
    borda = (pontos == alvo-1) @ inc.T > 0
    ganharia = (melhor[:,None] == alvo-1) & borda & (y[:,ordem]==0)
    vencedores = pontos == alvo
    perderia = ((melhor[:,None] == alvo) & (y[:,ordem]==1)
                & ((vencedores @ inc.T) == vencedores.sum(1)[:,None]))
    ganhos = y[:,vetos].T @ ganharia.astype(np.int16)
    perdas = (1-y[:,vetos]).T @ perderia.astype(np.int16)
    return int((melhor>=alvo).sum()), ganhos, perdas


class Motor:
    def __init__(self, mega):
        self.a = Aprendiz(mega)
        self.sombra = defaultdict(lambda: deque(maxlen=200))
        self.erro = np.zeros((4, 64, 2))

    def decidir(self, pred, popularidade, corte):
        a = self.a
        p = a.decidir(pred, popularidade, corte)
        vetos, ordem = p["vetos"]["Local"], p["pos"]["Local"]
        ult = a.memoria.historico[-1] if a.memoria.historico else np.zeros(a.n)
        ranks = np.argsort(np.argsort(pred[1:7], axis=1), axis=1)
        votos = (ranks<a.q).sum(0)
        grupos = np.array([ranks[4]*5//a.n, votos, ult, np.arange(a.n)], dtype=int)
        cont = self.erro[np.arange(4)[:,None], grupos]
        risco = ((cont[:,:,1]+40*a.k/a.n)/(cont[:,:,0]+40)).mean(0)
        risco = .7*risco+.3*p["risco"]
        p["grupos"] = grupos
        antes, ganhos, perdas = simular_trocas(a, p, corte)
        dif = risco[vetos,None] - risco[ordem]
        saldos = ganhos-perdas
        potenciais = np.where((dif > .02) & (saldos > 0), dif+saldos/256, -np.inf)
        linha, coluna = np.unravel_index(potenciais.argmax(), potenciais.shape)
        troca = bool(np.isfinite(potenciais[linha,coluna]))
        rev = ordem.copy()
        if troca:
            rev[coluna] = vetos[linha]
        jogos = p["jogos"]
        jogos["Revisão"] = mapear(a.molde,rev)
        placar, qualificadas = [], []
        for m in CAMINHOS:
            hist = self.sombra[m]
            n = len(hist)
            pts = np.array([v[0] for v in hist])
            saldo = sum(v[1] for v in hist)
            z = float(pts.sum()/max(1,np.sqrt(n)*pts.std(ddof=1))) if n>1 else 0.
            elegivel = m in p["suspensos"] and n>=25 and z>1.25 and saldo>=0
            if elegivel:
                qualificadas.append((z,m))
            placar.append(dict(nome=m,n=n,saldo=saldo,z=round(z,3),suspenso=m in p["suspensos"],apto=elegivel))
        rec = max(qualificadas)[1] if qualificadas else None
        jogos["Recuperação"] = jogos[rec or "V3.1"]
        metodo = rec or "Revisão"
        jogos["V3.2"] = jogos[metodo]
        validar(jogos["V3.2"], a.mega)
        filtro = p["vetos"].get(metodo,[]) if rec else sorted((set(vetos)-set(rev)) | (set(ordem)-set(rev)))
        p["analise"] = dict(metodo=metodo, anterior=p["escolhas"]["V3.1"], saldos=p["saldos"],
            recuperado=rec, caminhos=placar, iniciais=[d+1 for d in vetos], vetos=[d+1 for d in filtro],
            riscos=risco.round(6).tolist(), votos=votos.tolist(), posicoes=(ranks[4]+1).tolist(),
            revisao=[int(vetos[linha])+1,int(ordem[coluna])+1] if troca else [],
            simulados=antes, total=int(dif.size), trocas=[
                [int(d)+1,int(f)+1,int(ganhos[i,j]),int(perdas[i,j]),round(float(dif[i,j]),6)]
                for i,d in enumerate(vetos) for j,f in enumerate(ordem)])
        return p

    def observar(self, p, y, mx):
        a = self.a
        for m in p["suspensos"]:
            def valor(v):
                return 5*int(v>=a.alvo)+int(v>=a.alvo-1)
            atual = mx["V3.1"]
            self.sombra[m].append((valor(mx[m])-valor(atual), int(mx[m]>=a.alvo)-int(atual>=a.alvo)))
        self.erro *= .995
        veto = p["vetos"]["Local"]
        idx = np.arange(4)[:,None], p["grupos"][:,veto]
        np.add.at(self.erro[:,:,0], idx, 1)
        np.add.at(self.erro[:,:,1], idx, y[veto])
        a.observar(p,y,mx)
