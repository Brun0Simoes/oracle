import json
import unittest
from collections import deque
from itertools import groupby
from v32 import RAIZ
from v32.seletor35 import Seletor35, ALTERNATIVAS, BILHETE, JANELA


class Auditoria35(unittest.TestCase):
    def test_espera_antes_da_promocao_e_retorno(self):
        s=Seletor35(True)
        cartelas={"V3.3":[tuple(range(x,x+6)) for x in range(1,49,6)],
                  "V3.4":[tuple(range(x,x+6)) for x in range(13,61,6)]}
        def caminho():
            s.decidir(cartelas,list(range(60,0,-1)),list(range(1,61)))
            return s.relatorio["escolhas"]["V3.5"]
        pontos=dict.fromkeys((*ALTERNATIVAS,"V3.3"),0)
        self.assertEqual(caminho(),"V3.3")
        for i in range(99):
            s.observar({**pontos,BILHETE:4})
        self.assertEqual(caminho(),"V3.3")
        s.observar(pontos)
        self.assertEqual(caminho(),BILHETE)
        for i in range(250):
            s.observar(pontos)
        self.assertEqual(caminho(),"V3.3")

    def test_decisoes_por_data(self):
        for m,base,k in [("mega","V3.3",4),("lotofacil","Local",13)]:
            d=json.loads((RAIZ/"site"/(m+".json")).read_text(encoding="utf8"))
            trilha={r[0]:r for r in d["trilha35"]}
            self.assertEqual(len(trilha),len(d["trilha"]))
            indices={nome:10+i for i,nome in enumerate(d["metodos"])}
            recentes={m:deque(maxlen=250) for m in ALTERNATIVAS}
            soma=dict.fromkeys(ALTERNATIVAS,0)
            n=0
            for dia,grupo in groupby(d["auditoria"],key=lambda r:r[2]):
                linhas=list(grupo)
                candidatas=[m for m in ALTERNATIVAS if n>=100 and sum(recentes[m])>0]
                curta=max(candidatas,key=lambda m:(sum(recentes[m]),soma[m]),default=base)
                longa=max([m for m in candidatas if soma[m]>=2],
                          key=lambda m:(soma[m],sum(recentes[m])),default=base)
                for r in linhas:
                    t=trilha[r[0]]
                    self.assertEqual(t[1:],trilha[linhas[0][0]][1:])
                    self.assertEqual(t[4:6],[longa,curta])
                    self.assertEqual(r[indices["V3.5"]],r[indices[longa]])
                    self.assertEqual(r[indices[JANELA]],r[indices[curta]])
                    for alt in ALTERNATIVAS:
                        dif=int(r[indices[alt]]>=k)-int(r[indices[base]]>=k)
                        recentes[alt].append(dif)
                        soma[alt]+=dif
                    n+=1
            v=d["modelos"]["V3.5"]
            self.assertEqual(v["jogos"],d["modelos"][v["metodo"]]["jogos"])
            self.assertEqual(v["vetos"],d["modelos"][v["metodo"]]["vetos"])
