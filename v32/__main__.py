import argparse
import datetime as dt
import json
import os
from pathlib import Path
from . import RAIZ
from .dados import carregar, atualizar, validar, espelho
from .execucao import rodar,metodos


def sincronizar(destino, nome, online=True, forcar=False):
    mega=nome=="mega"
    arq=destino/(nome+".json")
    fontes={arq,RAIZ/"site"/(nome+".json")}
    opcoes=[json.loads(f.read_text(encoding="utf8")) for f in fontes if f.exists()]
    antigo=max(opcoes,key=lambda x:(x["corte"],x.get("confirmacao",""),x.get("consulta","")),default=None)
    dados=antigo["concursos"] if antigo else carregar(mega)
    validar(dados,mega)
    status="local"
    if online:
        try:
            dados=atualizar(dados,mega)
            status="confirmado"
        except Exception as exc:
            print(nome,"CAIXA indisponível",type(exc).__name__,exc,flush=True)
            try:
                dados=espelho(dados,mega)
                status="espelho"
            except Exception as outro:
                print(nome,"última base preservada",type(outro).__name__,outro,flush=True)
                status="falha"
    if forcar or not antigo or antigo.get("versao")!="3.4" or tuple(antigo.get("metodos",()))!=metodos(mega) or len(dados)!=antigo["corte"]:
        resultado=rodar(dados,mega)
    else:
        resultado=antigo
    agora=dt.datetime.now(dt.timezone.utc).isoformat()
    if status in ("confirmado","espelho"):
        resultado["confirmacao"]=agora
        resultado["fonte"]="CAIXA" if status=="confirmado" else "Loterias Caixa API (espelho)"
    elif antigo and antigo.get("confirmacao"):
        resultado["confirmacao"]=antigo["confirmacao"]
        resultado["fonte"]=antigo.get("fonte","CAIXA")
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
