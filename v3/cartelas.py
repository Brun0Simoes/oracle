"""Moldes de posições congelados da versão 3.0 para comparação."""
from functools import lru_cache
import json
import numpy as np
from . import SEMENTE, RAIZ
from .previsao import NOMES

@lru_cache(maxsize=2)
def moldes(mega):
    return json.loads((RAIZ/'v3/moldes.json').read_text(encoding='utf8'))['mega' if mega else 'lotofacil']


def validar(jogos, mega):
    n, k, q = (60, 6, 8) if mega else (25, 15, 10)
    if len(jogos) != q or len(set(map(frozenset, jogos))) != q or any(
            len(set(j)) != k or len(j) != k or min(j) < 1 or max(j) > n for j in jogos):
        raise ValueError("Cartela inválida")


def ordenar(p, desempate):
    return np.lexsort((desempate, -p)).tolist()


def mapear(molde, ordem):
    return [tuple(sorted(ordem[i]+1 for i in j)) for j in molde]


def cartelas(mega, p, beta, corte):
    """Só recebe informações conhecidas antes da data a prever."""
    n = p.shape[-1]
    rng = np.random.default_rng(SEMENTE + corte)
    empate = rng.random(n)
    m = moldes(mega)
    ordens = {nome: ordenar(v, empate) for nome, v in zip(NOMES, p)}
    saida = {nome: mapear(m["Padrao"], ordem) for nome, ordem in ordens.items()}
    ordem = ordens["Adaptativo"]
    for nome in ("Genético", "Recozimento", "Condicional", "Equilibrada"):
        saida[nome] = mapear(m[nome], ordem)
    saida["Popularidade"] = mapear(m["Padrao"], ordenar(-beta, empate))
    # Estudo pareado: mesma ordem adaptativa. Excluir segue o ranking do corretor
    # de erros em vez da ordem usada na composição da cartela.
    qtd = 6 if mega else 2
    excluir = ordens["Athon"][-qtd:]
    controle = rng.choice(n, qtd, replace=False).tolist()
    for nome, banidas in (("Corte por erro", excluir), ("Corte aleatório", controle)):
        elegiveis = [d for d in ordem if d not in banidas]
        saida[nome] = mapear(m["Equilibrada" if mega else "Padrao"], elegiveis)
    # Política fixa da edição: manter a cobertura máxima 4+ / 13+, em seguida
    # priorizar compartilhamento estimado na Mega e dispersão na Lotofácil.
    risco = p[7] - (p[7].mean())
    # O sinal só recebe peso na medida em que se afasta da uniforme.
    ajuste = (.10 if mega else .015) * beta
    escore = risco - ajuste
    saida["V3"] = mapear(m["Equilibrada"], ordenar(escore, empate))
    saida["V3 sem popularidade"] = mapear(m["Equilibrada"], ordens["Poda por erro"])
    saida["V3 sem suspensão"] = mapear(m["Equilibrada"], ordenar(p[6]-p[6].mean()-ajuste, empate))
    for jogos in saida.values():
        validar(jogos, mega)
    return saida, excluir, controle, ordem
