from math import comb
import numpy as np
from scipy.stats import hypergeom
from . import SEMENTE

def referencia(mega, concursos, minimo, repeticoes=100000):
    """Distribuição de totais em séries de cartelas aleatórias, sem duplicar jogos."""
    n, k, q = (60, 6, 8) if mega else (25, 15, 10)
    total = comb(n, k)
    cobertos = sum(comb(k, j)*comb(n-k, k-j) for j in range(minimo, k+1))
    # Com o sorteio fixo, há 'cobertos' bilhetes vencedores no conjunto de todos
    # os jogos. Tabular por quantidade de prêmios evita materializar bilhões de jogos.
    pmf = hypergeom.pmf(np.arange(q+1), total, cobertos, q)
    pmf /= pmf.sum()
    rng = np.random.default_rng(SEMENTE + concursos*100 + minimo)
    series = rng.multinomial(concursos, pmf, size=repeticoes)
    cont = concursos - series[:, 0]
    bilhetes = series @ np.arange(q+1)
    return dict(esperado=concursos*q*cobertos/total, concursos=cont, bilhetes=bilhetes,
                esperado_concursos=concursos*(1-pmf[0]))
