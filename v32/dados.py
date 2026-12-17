"""Importação incremental. O histórico original no repositório é imutável."""
import csv
import datetime as dt
import json
import os
import time
from urllib.request import Request,urlopen
from . import RAIZ

API = "https://servicebus2.caixa.gov.br/portaldeloterias/api/"


def validar(linhas, mega):
    k,n = (6,60) if mega else (15,25)
    data = ""
    for i,r in enumerate(linhas,1):
        dt.date.fromisoformat(r["data"])
        if r["n"] != i or r["data"] < data or len(r["jogo"]) != k or len(set(r["jogo"]))!=k or not all(
                isinstance(d,int) and 1<=d<=n for d in r["jogo"]):
            raise ValueError(f"Dados inconsistentes no concurso {i}")
        data = r["data"]


def carregar(mega):
    def ler(nome):
        with (RAIZ/"dados"/(nome+".csv")).open(encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    linhas = ler("megasena" if mega else "lotofacil")
    if not mega:
        for r,v in zip(linhas, ler("lotofacil_rateio"),strict=True):
            if r["concurso"]!=v["concurso"]:
                raise ValueError("Rateio fora de ordem")
            r.update(v)
    dados = [dict(n=int(r["concurso"]), data=r["data"], arrec=float(r["arrecadacao"]),
                  g=int(r["ganhadores_4" if mega else "ganhadores_13"]),
                  jogo=[int(r[f"d{i+1}"]) for i in range(6 if mega else 15)],
                  grupo="Virada" if r.get("virada")=="1" else ("Especial" if mega and r["concurso"]=="3010" else "Regular"))
             for r in linhas]
    validar(dados,mega)
    return dados


def buscar(url):
    with urlopen(Request(url,headers={"Accept":"application/json","User-Agent":"Mozilla/5.0 OracleStats/3.2"}),timeout=12) as r:
        return json.load(r)


def importar(r,mega):
    data=dt.datetime.strptime(r["dataApuracao"],"%d/%m/%Y").date()
    virada = mega and (data.month==12 and data.day==31 or
        r.get("indicadorConcursoEspecial")==2 and (data.month==12 and data.day>=25 or data.month==1 and data.day<=2))
    return dict(n=int(r["numero"]), data=data.isoformat(), arrec=float(r["valorArrecadado"] or 0),
                g=int(next(v["numeroDeGanhadores"] for v in r["listaRateioPremio"] if v["faixa"]==3)),
                jogo=sorted(map(int,r["listaDezenas"])), grupo="Virada" if virada else "Regular")


def atualizar(dados,mega,fonte=buscar):
    url=API+("megasena" if mega else "lotofacil")
    novo=importar(fonte(url),mega)
    if novo["n"]<len(dados):
        raise ValueError("Resposta anterior ao histórico")
    if novo["n"]==len(dados):
        if novo["jogo"]!=dados[-1]["jogo"] or novo["data"]!=dados[-1]["data"]:
            raise ValueError("Divergência com a fonte")
        return dados
    saida=list(dados)
    for n in range(len(dados)+1,novo["n"]):
        time.sleep(.65)
        saida.append(importar(fonte(f"{url}/{n}"),mega))
    saida.append(novo)
    validar(saida,mega)
    return saida


def espelho(dados,mega,fonte=buscar):
    """Validar a região de sobreposição antes de aceitar a extensão."""
    mod="megasena" if mega else "lotofacil"
    bruto=fonte("https://loteriascaixa-api.herokuapp.com/api/"+mod)
    por_numero={int(r["concurso"]):r for r in bruto}
    if len(por_numero)!=len(bruto) or not bruto:
        raise ValueError("Histórico alternativo incompleto")
    ultimo=max(por_numero)
    if ultimo<len(dados):
        raise ValueError(f"Espelho em atraso no concurso {ultimo}")
    saida=list(dados)
    for i in range(max(1,len(dados)-9),ultimo+1):
        r=por_numero[i]
        if r["loteria"]!=mod:
            raise ValueError("Modalidade incorreta")
        linha=importar(dict(numero=i, dataApuracao=r["data"],listaDezenas=r["dezenas"],
                            indicadorConcursoEspecial=2 if r.get("concursoEspecial") else 0,
                            valorArrecadado=r["valorArrecadado"],
                            listaRateioPremio=[dict(faixa=p["faixa"],numeroDeGanhadores=p["ganhadores"])
                                               for p in r["premiacoes"]]),mega)
        if i<=len(dados):
            if any(linha[k]!=dados[i-1][k] for k in ("data","jogo")):
                raise ValueError(f"Divergência no concurso {i}")
        else:
            saida.append(linha)
    validar(saida,mega)
    return saida
