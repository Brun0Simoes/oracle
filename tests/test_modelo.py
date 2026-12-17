import json
import unittest
from itertools import combinations
from unittest.mock import patch
from v32.dados import carregar,atualizar,espelho
from v32.motor import Motor,simular_trocas
from v32 import RAIZ,SEMENTE
import numpy as np


class Modelo(unittest.TestCase):
    def test_calibracao(self):
        from v32.extensoes import Extensoes
        for mega in (False,True):
            e=Extensoes(mega)
            e.faixas=np.tile(np.arange(e.n)*5//e.n,(6,1))
            y=np.zeros(e.n)
            y[:e.k]=1
            e.aprender(y)
            self.assertTrue(np.allclose(e.desvios.sum(1),0))
            self.assertTrue(np.allclose(e.amostras,e.n/5))
            self.assertTrue((e.desvios[:,0]>0).all())
            self.assertTrue((e.desvios[:,-1]<0).all())
            d=json.loads((RAIZ/"site"/("mega.json" if mega else "lotofacil.json")).read_text(encoding="utf8"))
            for k,cartela in d["ampliadas"].items():
                for j,base in zip(cartela,d["modelos"]["V3.3"]["jogos"],strict=True):
                    self.assertEqual(len(set(j)),int(k))
                    self.assertTrue(set(base)<=set(j))
                self.assertTrue(all(len(set(a)&set(b))<=(5 if mega else 16 if int(k)==20 else 14)
                                    for a,b in combinations(cartela,2)))

    def test_tabela(self):
        for mod,k,q in [("mega",6,8),("lotofacil",15,10)]:
            d=json.loads((RAIZ/"site"/(mod+".json")).read_text(encoding="utf8"))
            from v32.execucao import metodos
            self.assertEqual(tuple(d["metodos"]),metodos(mod=="mega"))
            self.assertEqual(len(d["metodos"]),47 if mod=="mega" else 60)
            self.assertEqual(set(d["metodos"]),set(d["modelos"]))
            self.assertEqual(d["jogos"],d["modelos"]["V3.5"]["jogos"])
            for i,m in enumerate(d["metodos"],10):
                v=d["modelos"][m]
                self.assertEqual(len(set(map(tuple,v["jogos"]))),q)
                self.assertTrue(all(len(set(j))==k and not set(v["vetos"]).intersection(j) for j in v["jogos"]))
                for g,h in d["historico"].items():
                    rows=[r for r in d["auditoria"] if r[3]==g or (g=="Completo" and r[3]!="Viradas")]
                    self.assertEqual(sum(r[i]>=k-2 for r in rows),h[m]["meta"])
                    self.assertEqual(max(r[i] for r in rows),h[m]["melhor"])

    def test_grade(self):
        from v32.otimizar import universo,medir
        from v3.cartelas import moldes
        d=json.loads((RAIZ/"v32/grade.json").read_text(encoding="utf8"))
        todos=universo()
        self.assertEqual(len(todos),3268760)
        self.assertEqual(medir(d["grade"],todos),d["melhor"])
        self.assertEqual(medir(moldes(False)["Equilibrada"],todos),d["anterior"])
        self.assertEqual(d["melhor"][2],d["anterior"][2])
        self.assertGreater(d["melhor"][0],d["anterior"][0])

    def test_contingencia(self):
        for mega in (True, False):
            dados=carregar(mega)
            bruto=[dict(loteria="megasena" if mega else "lotofacil",concurso=r["n"],
                        data="/".join(reversed(r["data"].split("-"))),dezenas=r["jogo"],
                        valorArrecadado=r["arrec"],premiacoes=[dict(faixa=3,ganhadores=r["g"])])
                   for r in dados[-11:]]
            self.assertEqual(espelho(dados[:-1],mega,lambda _:bruto),dados)
            with self.assertRaises(ValueError):
                espelho(dados,mega,lambda _:bruto[:-1])
            bruto[-3]["dezenas"]=[1]*6
            with self.assertRaises(ValueError):
                espelho(dados,mega,lambda _:bruto)

    def test_incremental(self):
        dados=carregar(True)
        r=dados[-1]
        oficial=dict(numero=r["n"],dataApuracao="/".join(reversed(r["data"].split("-"))),listaDezenas=r["jogo"],
                     listaRateioPremio=[dict(faixa=3,numeroDeGanhadores=r["g"])],valorArrecadado=r["arrec"])
        self.assertEqual(atualizar(dados[:-1],True,lambda _:oficial),dados)
        with self.assertRaises(ValueError):
            atualizar(dados[:-1],True,lambda _:dict(oficial,listaDezenas=[1]*6))

    def test_cobertura_por_enumeracao(self):
        for mega in [True,False]:
            m=Motor(mega)
            a=m.a
            p=m.decidir(np.random.default_rng(2).random((8,a.n)),np.zeros(a.n),1700)
            antes,ganhos,perdas=simular_trocas(a,p,1700)
            x=np.random.default_rng(SEMENTE+32000+1700).exponential(size=(256,a.n))
            x[128:,p["vetos"]["Local"]]/=1.7
            sorteios=np.zeros_like(x)
            sorteios[np.arange(256)[:,None],np.argsort(x,axis=1)[:,:a.k]]=1
            def meta(js):
                return np.max([sorteios[:,np.array(j)-1].sum(1) for j in js],axis=0)>=a.alvo-1
            inicial=meta(p["jogos"]["Local"])
            self.assertEqual(antes,inicial.sum())
            for i,volta in enumerate(p["vetos"]["Local"]):
                for j,sai in enumerate(p["pos"]["Local"]):
                    alt=meta([[volta+1 if d==sai+1 else d for d in jogo] for jogo in p["jogos"]["Local"]])
                    self.assertEqual((alt&~inicial).sum(),ganhos[i,j])
                    self.assertEqual((~alt&inicial).sum(),perdas[i,j])

    def test_sombra(self):
        m=Motor(False)
        p=np.random.default_rng(7).random((8,25))
        with patch.object(m.a.seletor,"decidir",return_value=(dict.fromkeys(["V3.1","Sem memória","Livre"],"V3"),["Base"],[],"")):
            plano=m.decidir(p,np.zeros(25),300)
            self.assertIsNone(plano["analise"]["recuperado"])
            for _ in range(25):
                mx=dict.fromkeys(plano["jogos"],10)
                mx["Base"]=13
                m.observar(plano,np.array([1]*15+[0]*10),mx)
            self.assertIsNone(plano["analise"]["recuperado"])
            self.assertEqual(m.decidir(p,np.zeros(25),325)["analise"]["recuperado"],"Base")

    def test_historico_publicado(self):
        for mod,q,k,t,v31,local in [("mega",8,6,1942,9,6),("lotofacil",10,15,3825,59,75)]:
            d=json.loads((RAIZ/"site"/(mod+".json")).read_text(encoding="utf8"))
            h=d["historico"]["Completo"]
            self.assertEqual((h["V3.1"]["meta"],h["Local"]["meta"]),(v31,local))
            total=0
            dias={}
            for r in d["auditoria"]:
                num,cut,dia,g=r[:4]
                self.assertLess(d["concursos"][cut-1]["data"],dia)
                self.assertEqual(dias.setdefault(dia,r[-1]),r[-1])
                self.assertEqual(len({tuple(j) for j in r[-1]}),q)
                self.assertTrue(all(len(set(j))==k and not set(j).intersection(r[7]) for j in r[-1]))
                self.assertTrue(all(len(set(j)&set(l))<k-4 for j,l in combinations(r[-1],2)))
                s=set(d["concursos"][num-1]["jogo"])
                pts=[len(s.intersection(j)) for j in r[-1]]
                self.assertEqual(pts,r[-2])
                self.assertEqual(sorted(s.intersection(r[7])),r[8])
                if g!="Viradas":
                    total+=max(pts)>=k-2
            self.assertEqual(total,h["V3.2"]["meta"])
            self.assertEqual(h["V3.2"]["n"],t)
