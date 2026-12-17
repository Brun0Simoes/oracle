import argparse
import datetime as dt
import json
import os
from pathlib import Path
from . import RAIZ
from .dados import carregar, atualizar, validar
from .execucao import rodar


def sincronizar(destino, nome, online=True, forcar=False):
    mega=nome=="mega"
    arq=destino/(nome+".json")
    antigo=json.loads(arq.read_text(encoding="utf8")) if arq.exists() else None
    dados=antigo["concursos"] if antigo else carregar(mega)
    validar(dados,mega)
    status="local"
    if online:
        try:
            dados=atualizar(dados,mega)
            status="confirmado"
        except Exception as exc:
            print(nome,"última base preservada",type(exc).__name__,exc,flush=True)
            status="falha"
    if forcar or not antigo or len(dados)!=antigo["corte"]:
        resultado=rodar(dados,mega)
    else:
        resultado=antigo
    agora=dt.datetime.now(dt.timezone.utc).isoformat()
    if status=="confirmado":
        resultado["confirmacao"]=agora
    resultado.update(status=status,consulta=agora)
    temp=arq.with_suffix(".tmp")
    temp.write_text(json.dumps(resultado,ensure_ascii=False,separators=(",",":"),allow_nan=False),encoding="utf8")
    os.replace(temp,arq)
    print(nome,len(dados),status,flush=True)
    return status


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--offline",action="store_true")
    p.add_argument("--recalcular",action="store_true")
    p.add_argument("--destino",type=Path,default=RAIZ/"site")
    p.add_argument("--modalidade",choices=["mega","lotofacil"])
    args=p.parse_args()
    args.destino.mkdir(exist_ok=True,parents=True)
    for nome in ([args.modalidade] if args.modalidade else ["mega","lotofacil"]):
        sincronizar(args.destino,nome,not args.offline,args.recalcular)
