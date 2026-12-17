"""Estratégias clássicas da Lotofácil. Recebem apenas concursos passados."""
import random
from collections import Counter, deque
from itertools import combinations
from functools import lru_cache

TODAS = tuple(range(1, 26))
GRUPOS = {
    "Pares": set(range(2, 26, 2)),
    "Moldura": {d for d in TODAS if d <= 5 or d >= 21 or d % 5 in (0, 1)},
    "Primos": {2, 3, 5, 7, 11, 13, 17, 19, 23},
    "Fibonacci": {1, 2, 3, 5, 8, 13, 21},
}
MODOS = ("Histórico e 30", "Frequência e atraso", "Amostra fixa")


def mascara(jogo):
    return sum(1 << d for d in jogo)


def dezenas(bits):
    return tuple(d for d in TODAS if bits & (1 << d))


class Historico:
    def __init__(self):
        self.n = 0
        self.freq, self.recentes, self.ultima = Counter(), Counter(), Counter()
        self.fila = deque()

    def incluir(self, concurso, jogo):
        if concurso != self.n + 1:
            raise ValueError("Concurso fora de ordem")
        self.n = concurso
        self.freq.update(jogo)
        self.recentes.update(jogo)
        for d in jogo:
            self.ultima[d] = concurso
        self.fila.append(jogo)
        if len(self.fila) > 30:
            self.recentes.subtract(self.fila.popleft())

    def classes(self, geral=False):
        freq = self.freq if geral else self.recentes
        ordem = sorted(TODAS, key=lambda d: (-freq[d], -self.ultima[d], d))
        return ordem[:8], ordem[8:17], ordem[17:]

    def media(self, grupo, geral=False):
        freq = self.freq if geral else self.recentes
        return sum(freq[d] for d in grupo) / (self.n if geral else 30)

    def gerar(self, modo):
        if self.n < 30:
            raise ValueError("São necessários pelo menos 30 concursos anteriores")
        rng = random.Random(2026 + self.n * 10 + modo)
        if modo == 2:
            jogos = []
            while len(jogos) < 10:
                j = mascara(rng.sample(TODAS, 15))
                if j not in jogos:
                    jogos.append(j)
            return jogos
        q, n, f = self.classes()
        atrasadas = {d for d in TODAS if self.n - self.ultima[d] >= 2}
        if modo == 0:
            grupos = [*GRUPOS.values(), q, f]
            metas = [(self.media(g) + self.media(g, True)) / 2 for g in grupos]
        else:
            grupos = [GRUPOS["Pares"], GRUPOS["Moldura"], atrasadas]
            metas = [self.media(g) for g in grupos[:2]] + [0.6 * len(atrasadas)]
        pesos = [(mascara(g), [(x - meta) ** 2 for x in range(16)]) for g, meta in zip(grupos, metas)]

        def propor(tipo):
            if tipo == 1:
                jogo = rng.sample(q, 7) + rng.sample(n, 5) + rng.sample(f, 3)
            else:
                jogo = rng.sample(TODAS, 15)
            return mascara(jogo)

        jogos = []
        # Amostras independentes do resultado. Penaliza superposição a partir de 10 dezenas.
        for tipo in ([0] if modo == 0 else [1, 2]):
            candidatos = {}
            while len(candidatos) < 160:
                j = propor(tipo)
                if tipo == 2 and (j & mascara(q)).bit_count() == 7 and (j & mascara(n)).bit_count() == 5:
                    continue
                candidatos[j] = sum(p[(j & bits).bit_count()] for bits, p in pesos)
            for anterior in jogos:
                for j in candidatos:
                    candidatos[j] += max(0, (j & anterior).bit_count() - 9) ** 2
            for _ in range(10 if modo == 0 else 5):
                escolhido = min(candidatos, key=candidatos.get)
                jogos.append(escolhido)
                del candidatos[escolhido]
                for j in candidatos:
                    candidatos[j] += max(0, (j & escolhido).bit_count() - 9) ** 2
        return jogos


UNIVERSO = mascara(TODAS)
NOVOS = ("Rodízio histórico", "Rodízio 7/5/3", "Grade 25", "Duplas 25",
         "Base 23", "Base 20", "Base 18")
METODOS = (*MODOS, *NOVOS)
PARES = tuple(combinations(range(10), 2))


def validar(jogos):
    if len(jogos) != 10 or len(set(jogos)) != 10 or any(
            j & ~UNIVERSO or j.bit_count() != 15 for j in jogos):
        raise ValueError("A cartela deve ter dez jogos distintos de 15 dezenas entre 01 e 25")


def redistribuir(jogos, rng, tentativas, classes=None):
    """Trocas entre dois bilhetes conservam as frequências das dezenas na cartela."""
    jogos = list(jogos)
    custo = [x*x + 100 * max(0, x - 10)**2 for x in range(16)]
    for _ in range(tentativas):
        i, k = rng.choice(PARES)
        a, b = jogos[i], jogos[k]
        x = rng.choice(dezenas(a & ~b))
        opcoes = b & ~a
        if classes is not None:
            opcoes &= classes[x]
            if not opcoes:
                continue
        y = rng.choice(dezenas(opcoes))
        troca = (1 << x) | (1 << y)
        novo_a, novo_b = a ^ troca, b ^ troca
        if novo_a in jogos or novo_b in jogos:
            continue
        # A interseção entre i e k permanece igual. Só as demais podem mudar.
        delta = 0
        for j in jogos:
            if j == a or j == b or (j & troca).bit_count() != 1:
                continue
            delta += (custo[(novo_a & j).bit_count()] + custo[(novo_b & j).bit_count()]
                      - custo[(a & j).bit_count()] - custo[(b & j).bit_count()])
        if delta <= 0:
            jogos[i], jogos[k] = novo_a, novo_b
    return jogos


@lru_cache(maxsize=None)
def molde(tamanho):
    """Molde independente dos resultados, com frequências por dezena diferindo no máximo em um."""
    iniciais = [mascara(1 + (15*i + d) % tamanho for d in range(15)) for i in range(10)]
    # Quando o passo 15 tem divisor em comum com o tamanho, o ciclo pode repetir jogos.
    # Embaralhe as vagas por trocas até eliminar as repetições iniciais.
    rng = random.Random(2026 + tamanho)
    for _ in range(200):
        i, k = rng.choice(PARES)
        a, b = iniciais[i], iniciais[k]
        if a != b:
            troca = (1 << rng.choice(dezenas(a & ~b))) | (1 << rng.choice(dezenas(b & ~a)))
            iniciais[i] ^= troca
            iniciais[k] ^= troca
    validar(iniciais)
    jogos = redistribuir(iniciais, rng, 5000)
    validar(jogos)
    return tuple(tuple(d-1 for d in dezenas(j)) for j in jogos)


def desdobrar(ordem, tamanho):
    return [mascara(ordem[i] for i in posicoes) for posicoes in molde(tamanho)]


def grade(ordem):
    """Volante virtual 5×5. Cinco trios de linhas e cinco trios de colunas."""
    return [mascara(d for pos, d in enumerate(ordem) if (coord(pos) - i) % 5 < 3)
            for coord in (lambda x: x // 5, lambda x: x % 5) for i in range(5)]


def ordem_das_dezenas(estado, originais):
    presencas = Counter(d for jogos in originais[:2] for j in jogos for d in dezenas(j))
    return sorted(TODAS, key=lambda d: (-presencas[d], -estado.recentes[d], -estado.freq[d], d))


class Estado(Historico):
    def __init__(self):
        super().__init__()
        self.pares = [[0] * 26 for _ in range(26)]

    def incluir(self, concurso, jogo):
        super().incluir(concurso, jogo)
        for a, b in combinations(jogo, 2):
            self.pares[a][b] += 1
            self.pares[b][a] += 1

    def alternativas(self):
        originais = [self.gerar(i) for i in range(3)]
        classes = {d: mascara(g) for g in self.classes() for d in g}
        # Ranking pela presença nas duas cartelas anteriores, depois pela frequência recente e geral.
        ordem = ordem_das_dezenas(self, originais)
        agrupadas = []
        restantes = ordem[:]
        while restantes:
            bloco = [restantes.pop(0)]
            while len(bloco) < 5:
                # Excesso em relação à frequência marginal da candidata.
                def afinidade(d):
                    return sum(self.n * self.pares[d][a] - self.freq[d] * self.freq[a] for a in bloco)
                proxima = max(restantes, key=afinidade)
                bloco.append(proxima)
                restantes.remove(proxima)
            agrupadas.extend(bloco)
        jogos = [*originais,
                 redistribuir(originais[0], random.Random(10*self.n + 3), 96),
                 redistribuir(originais[1], random.Random(10*self.n + 4), 96, classes),
                 grade(ordem), grade(agrupadas),
                 *[desdobrar(ordem, tamanho) for tamanho in (23, 20, 18)]]
        for cartela in jogos:
            validar(cartela)
        return dict(zip(METODOS, jogos, strict=True))
