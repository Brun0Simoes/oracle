import json
import unittest
from pathlib import Path
from itertools import combinations
from v32.seletor34 import Seletor34, CONTROLES, NOVOS
from v32.seletor35 import NOVOS35
from v32.execucao import metodos
from v3.cartelas import mapear
import numpy as np

SITE = Path(__file__).resolve().parents[1]/"site"


class Selecao(unittest.TestCase):
    def test_lider_reconstruida_so_com_resultados_anteriores(self):
        # Recalcular a primeira colocada a partir dos máximos arquivados.
        # Adiar a atualização até o fim do dia, mesmo se houver mais de um concurso.
        from itertools import groupby
        for mod,alvo in [("mega",4),("lotofacil",13)]:
            d=json.loads((SITE/(mod+".json")).read_text(encoding="utf8"))
            ids=[i for i,m in enumerate(d["metodos"]) if m not in CONTROLES and m not in NOVOS+NOVOS35]
            lider={r[0]:r[2][0] for r in d["trilha"]}
            acc=np.zeros((2,len(ids)))
            pesos=np.zeros(2)
            for _,dia in groupby(d["auditoria"],key=lambda r:r[2]):
                linhas=list(dia)
                notas=.4*acc[0]/(100+pesos[0])+.6*acc[1]/(100+pesos[1])
                for r in linhas:
                    self.assertAlmostEqual(notas[ids.index(lider[r[0]])],max(notas),places=10)
                for r in linhas:
                    ganho=np.array([sum(p for a,p in [(alvo-1,1),(alvo,5),(alvo+1,2)]
                                        if r[10+i]>=a) for i in ids])
                    for j,janela in enumerate([100,500]):
                        fator=.5**(1/janela)
                        acc[j]=acc[j]*fator+ganho-ganho.mean()
                        pesos[j]=pesos[j]*fator+1

    def test_aprender_apos_decisao(self):
        for mega in (False, True):
            d=json.loads((SITE/("mega.json" if mega else "lotofacil.json")).read_text(encoding="utf8"))
            s=Seletor34(mega,[m for m in metodos(mega) if m not in NOVOS35])
            ordem=list(range(s.n))
            jogos={m:c["jogos"] for m,c in d["modelos"].items()}
            jogos["Calibração"]=jogos["V3.3"]
            inicial=s.decidir(jogos,ordem)
            nomes=s.relatorio["selecionados"]
            self.assertNotIn("Calibração",nomes)
            self.assertEqual(s.total,0)
            self.assertEqual(s.decidir(jogos,ordem),inicial)
            # O modelo com melhor retorno passa a liderar somente após a observação.
            placar={m:0 for m in s.nomes}
            placar["Bayes"]=s.alvo
            y=np.zeros(s.n)
            y[s.baixas]=1
            s.observar(placar,y)
            self.assertEqual(s.relatorio["selecionados"],nomes)
            proxima=s.decidir(jogos,ordem)
            self.assertEqual(s.relatorio["selecionados"][0],"Bayes")
            self.assertEqual(proxima["Líder 3.4"],jogos["Bayes"])
            self.assertTrue(any(r[-1]>0 for r in s.relatorio["revisao"]))

    def test_auditoria_completa(self):
        for mod in ("mega","lotofacil"):
            d=json.loads((SITE/(mod+".json")).read_text(encoding="utf8"))
            self.assertEqual(d["versao"],"3.5")
            self.assertEqual(len(d["trilha"]),d["seletor"]["total"])
            nomes=d["metodos"]
            mega=mod=="mega"
            dias={}
            trilha={r[0]:r for r in d["trilha"]}
            for row in d["auditoria"]:
                n,base,ids,ordem,voltas=trilha[row[0]]
                self.assertEqual(base,row[1])
                self.assertEqual(len(set(ids)),4)
                self.assertFalse({nomes[i] for i in ids}&(CONTROLES|set(NOVOS)))
                self.assertEqual(sorted(ordem),list(range(1,61 if mega else 26)))
                self.assertEqual(dias.setdefault(row[2],(ids,ordem,voltas)),(ids,ordem,voltas))
                escolhidos=mapear(d["molde34"],[x-1 for x in ordem])
                self.assertTrue(all(len(set(x)&set(y))<(2 if mega else 11) for x,y in combinations(escolhidos,2)))
                sorteio=set(d["concursos"][n-1]["jogo"])
                self.assertEqual(max(len(sorteio.intersection(x)) for x in escolhidos),row[10+nomes.index("V3.4")])
                self.assertEqual(row[10+ids[0]],row[10+nomes.index("Líder 3.4")])
            self.assertEqual(d["seletor"]["pesos"],[.4,.3,.2,.1])
            self.assertEqual(d["seletor"]["selecionados"][0],d["seletor"]["ranking"][0][0])
