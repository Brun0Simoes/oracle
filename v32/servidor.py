"""Serviço Docker. Somente arquivos públicos, com atualização serializada."""
import os
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from threading import Lock,Thread
from time import monotonic,sleep
from urllib.parse import urlsplit
from shutil import copyfile
from . import RAIZ
from .__main__ import sincronizar

SITE=RAIZ/"site"
STATE=Path(os.getenv("ORACLE_STATE","/state"))
NOMES=("mega","lotofacil")
locks={m:Lock() for m in NOMES}
ultima={m:0. for m in NOMES}


def atualizar(m):
    with locks[m]:
        if ultima[m] and monotonic()-ultima[m]<120:
            return
        try:
            sincronizar(STATE,m)
        except Exception as erro:
            print("Mantendo última base válida",m,erro,flush=True)
        finally:
            ultima[m]=monotonic()


def agenda():
    while True:
        for m in NOMES:
            atualizar(m)
        sleep(3600)


class Site(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(SITE),**kwargs)

    def end_headers(self):
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        super().end_headers()

    def do_GET(self):
        path=urlsplit(self.path).path
        if path in ("/mega.json","/lotofacil.json"):
            m=path[1:-5]
            atualizar(m)
            body=(STATE/(m+".json")).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            super().do_GET()


if __name__=="__main__":
    STATE.mkdir(exist_ok=True,parents=True)
    for m in NOMES:
        if not (STATE/(m+".json")).exists():
            copyfile(SITE/(m+".json"),STATE/(m+".json"))
    Thread(target=agenda,daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",8080),Site).serve_forever()
