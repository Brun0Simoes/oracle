"""Previsões marginais antes de cada data e corretores de resíduos fora da amostra."""
from itertools import groupby
import numpy as np
import xgboost as xgb
from . import SEMENTE

NOMES = ("Uniforme", "Bayes", "Ridge residual", "Rede neural", "XGBoost",
         "Athon", "Adaptativo", "Poda por erro")


def blocos(dados):
    for _, grupo in groupby(range(len(dados)), key=lambda i: dados[i]["data"]):
        yield list(grupo)
    yield [len(dados)]


def variaveis(dados, n, k):
    t = len(dados)
    p = k/n
    y = np.zeros((t, n))
    for i, r in enumerate(dados):
        y[i, np.array(r["jogo"])-1] = 1
    x = np.empty((t+1, n, 10))
    base = np.empty((t+1, n))
    soma = np.vstack((np.zeros(n), y.cumsum(0)))
    ultima = np.full(n, -1)
    pares = np.zeros((n, n))
    for bloco in blocos(dados):
        i = bloco[0]
        hist = soma[i]
        ant = y[i-1] if i else np.zeros(n)
        sinais = []
        for w in (10, 30, 100, 300, i):
            tamanho = min(i, w)
            sinais.append((hist-soma[i-tamanho]-tamanho*p)/np.sqrt(max(1, tamanho*p*(1-p))))
        excesso = pares @ ant - hist * (hist @ ant) / max(i, 1)
        sinais += [ant, np.minimum(i-1-ultima, 50)*p, excesso/np.sqrt(i+1),
                   np.full(n, 1.), np.arange(n)/n]
        x[bloco] = np.clip(np.stack(sinais, axis=1), -5, 5)
        base[bloco] = (hist + 200*p)/(i + 200)
        for j in bloco:
            if j < t:
                ultima[y[j] == 1] = j
                pares += np.outer(y[j], y[j])
    return x, y, base


def rede(x, alvo, teste, rng):
    """MLP com 16 neurônios tanh. Treina as duas camadas por gradiente em minilotes."""
    w = rng.normal(0, 0.2, (x.shape[1], 16))
    v = np.zeros(16)
    for _ in range(180):
        idx = rng.integers(len(x), size=256)
        z = x[idx]
        h = np.tanh(z @ w)
        erro = (h @ v - alvo[idx]) / len(idx)
        w -= 0.04 * (z.T @ ((erro[:, None] * v) * (1-h*h)) + .001*w)
        v -= 0.04 * (h.T @ erro + .01*v)
    return np.tanh(teste @ w) @ v


def corrigir(x, y, base, inicio, fim):
    """Ajusta só com resíduos de previsões produzidas antes dos respectivos resultados."""
    a = max(1, inicio - 1200)
    treino = x[a:inicio].reshape(-1, x.shape[-1])
    alvo = (y[a:inicio] - base[a:inicio]).ravel()
    teste = x[inicio:fim].reshape(-1, x.shape[-1])
    coef = np.linalg.solve(treino.T @ treino + 200*np.eye(treino.shape[1]), treino.T @ alvo)
    rede_prev = rede(treino, alvo, teste, np.random.default_rng(SEMENTE+inicio))
    params = dict(objective="reg:squarederror", tree_method="hist", max_depth=3,
                  eta=.06, min_child_weight=60, reg_lambda=40, nthread=1, seed=SEMENTE)
    arvore = xgb.train(params, xgb.DMatrix(treino, label=alvo, nthread=1), num_boost_round=24)
    correcoes = np.stack((teste @ coef, rede_prev, arvore.inplace_predict(teste)))
    return correcoes.reshape(3, fim-inicio, y.shape[1])


def normalizar(p, k):
    """Preserva soma k e reduz a amplitude se alguma marginal sair de [0,1]."""
    centro = k / p.shape[-1]
    delta = p - p.mean(axis=-1, keepdims=True)
    fator = np.maximum(1., np.maximum(delta/(1-centro), -delta/centro).max(axis=-1, keepdims=True))
    return centro + delta/fator


def estimar(dados, n, k, inicio):
    x, y, base = variaveis(dados, n, k)
    t = len(dados)
    pred = np.full((t+1, len(NOMES), n), k/n)
    pred[:, 1] = base
    treino = np.zeros(t+1, dtype=int)
    setores = np.zeros((3, 3))
    perdas = np.zeros(6)
    erros_bloco = []
    diario = {}
    fim = inicio
    for bloco in blocos(dados):
        i = bloco[0]
        if i < inicio:
            continue
        if i >= fim:
            fim = min(t+1, i+100)
            while fim < t and dados[fim]["data"] == dados[fim-1]["data"]:
                fim += 1
            cor = corrigir(x, y, base, i, fim)
            pred[i:fim, 2:5] = normalizar(base[i:fim, None, :] + cor.transpose(1, 0, 2), k)
            treino[i:fim] = i
        # Classes por frequência nos últimos 30 sorteios, com encolhimento para pesos iguais.
        grupo = np.digitize(x[i, :, 1], [-.6, .6])
        w = np.exp(-np.clip(6*setores, -20, 20))
        w = .5*w/w.sum(1, keepdims=True) + .5/3
        pred[bloco, 5] = normalizar((pred[i, 2:5].T * w[grupo]).sum(1), k)
        pesos = np.exp(-np.clip(3*perdas, -20, 20))
        pesos = .9*pesos/pesos.sum()+.1/6
        pred[bloco, 6] = pesos @ pred[i, :6]
        # Uma estratégia só é suspensa se perdeu para a uniforme em ao menos
        # três dos quatro últimos blocos completos e acumulou perda no conjunto.
        ultimos = np.asarray(erros_bloco[-100:])
        manter = np.ones(6, dtype=bool)
        if len(ultimos) == 100:
            dif = ultimos.reshape(4, 25, 6).sum(1)
            manter = ~(((dif > 0).sum(0) >= 3) & (dif.sum(0) > 0))
            manter[0] = True
        ativos = pesos * manter
        pred[bloco, 7] = (ativos/ativos.sum()) @ pred[i, :6]
        diario[i] = (int(treino[i]), pesos, manter, w)
        for j in bloco:
            if j == t:
                continue
            e = (pred[j, :6] - y[j])**2
            dif = e - e[:1]
            perdas = .99*perdas + dif.sum(1)
            erros_bloco.append(dif.sum(1))
            setores *= .99
            for g in range(3):
                setores[g] += dif[2:5, grupo == g].sum(1)
    return pred, y, diario


def popularidade(dados, y):
    """Ajusta o desvio no log de ganhadores por real em relação ao nível recente."""
    t, n = y.shape
    coef = np.zeros((t+1, n))
    alvos = np.full(t, np.nan)
    niveis, indices = [], []
    for bloco in blocos(dados):
        if len(indices) >= 50:
            sel = indices[-1000:]
            z = y[sel] - y[sel].mean(1, keepdims=True)
            peso = np.exp2(-np.arange(len(sel)-1, -1, -1)/400)
            coef[bloco] = np.linalg.solve((z.T*peso) @ z + 5*np.eye(n),
                                         (z.T*peso) @ np.clip(alvos[sel], -1, 1))
        nivel = np.median(niveis[-30:]) if len(niveis) >= 10 else None
        for i in bloco:
            if i >= t:
                continue
            r = dados[i]
            if r["arrec"] > 0 and r["g"] > 0 and r["grupo"] not in ("Virada", "Especial"):
                log = np.log(r["g"]/r["arrec"])
                if nivel is not None:
                    alvos[i] = log-nivel
                    indices.append(i)
                niveis.append(log)
    return coef, alvos
