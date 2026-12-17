"""Distribuições e desdobramentos de oito apostas simples da Mega-Sena."""
import random
from collections import Counter
from itertools import combinations


def conferir(jogos, n, k):
    jogos = tuple(tuple(sorted(j)) for j in jogos)
    if len(jogos) != 8 or len(set(jogos)) != 8:
        raise ValueError("São necessários oito jogos distintos")
    if any(len(j) != k or len(set(j)) != k or not 1 <= j[0] <= j[-1] <= n for j in jogos):
        raise ValueError("Dezenas inválidas")
    return jogos


class Historico:
    def __init__(self, n, k):
        self.n, self.k = n, k
        self.freq = [0] * (n + 1)
        self.duplas = [[0] * (n + 1) for _ in range(n + 1)]
        self.ultimo = 0

    def incluir(self, concurso, dezenas):
        if concurso != self.ultimo + 1:
            raise ValueError("Histórico fora de ordem")
        for a in dezenas:
            self.freq[a] += 1
        for a, b in combinations(dezenas, 2):
            self.duplas[a][b] += 1
            self.duplas[b][a] += 1
        self.ultimo = concurso

    def ranking(self):
        return sorted(range(1, self.n + 1), key=lambda d: (-self.freq[d], d))

    def por_duplas(self, ordem):
        """Em cada rodada, uma vaga por jogo, preenchida pelo maior vínculo médio."""
        jogos = [[d] for d in ordem[:8]]
        for i in range(8, 8 * self.k, 8):
            vagas = set(range(8))
            for d in ordem[i:i + 8]:
                linha = self.duplas[d]
                pos = max(sorted(vagas), key=lambda j: sum(linha[x] for x in jogos[j]))
                jogos[pos].append(d)
                vagas.remove(pos)
        return jogos


def rodadas():
    """Emparelhamentos de oito posições. Cada par de jogos se encontra uma única vez."""
    for i in range(7):
        yield 7, i
        for j in range(1, 4):
            yield (i - j) % 7, (i + j) % 7


def distribuir(repetidas, unicas, k):
    """Cada repetida liga dois bilhetes. Assim nenhum par de dezenas se repete."""
    jogos = [[] for _ in range(8)]
    for d, (a, b) in zip(repetidas, rodadas()):
        jogos[a].append(d)
        jogos[b].append(d)
    for d in sorted(unicas, reverse=True):
        menor = min(jogos, key=lambda j: (len(j), sum(j)))
        menor.append(d)
    if any(len(j) != k for j in jogos):
        raise ValueError("Distribuição incompatível com o tamanho dos jogos")
    return jogos


def nucleo(ordem, k):
    """Escolhe uma dezena por par segundo os sete vetores binários não nulos de três bits."""
    return [[ordem[2 * i + ((s & (i + 1)).bit_count() % 2)] for i in range(k)] for s in range(8)]


def estrategias(h, concurso, referencia=None):
    """A referência da Mega vem da simulação temporal."""
    if h.ultimo >= concurso:
        raise ValueError("O histórico contém o sorteio de teste")
    n, k = h.n, h.k
    ordem = h.ranking()
    saida = {}
    if referencia is not None:
        saida["Duas bases"] = referencia
        cont = Counter(d for j in referencia for d in j)
        if max(cont.values()) > 2:
            raise ValueError("A referência deve ter dois grupos sem repetição interna")
        repetidas = [d for d in ordem if cont[d] == 2]
        unicas = [d for d in ordem if cont[d] == 1]
        saida["Rodízio"] = distribuir(repetidas, unicas, k)
        # Os desdobramentos partem das repetidas, depois das demais em ordem de frequência.
        ordem = repetidas + unicas + [d for d in ordem if not cont[d]]
    ampla = ordem[:8 * k]
    saida["Ampla"] = distribuir([], ampla, k)
    saida["Duplas"] = h.por_duplas(ampla)
    saida[f"Base {4 * k}"] = distribuir(ordem[:4 * k], [], k)
    saida[f"Base {2 * k}"] = nucleo(ordem, k)
    return {nome: conferir(jogos, n, k) for nome, jogos in saida.items()}
