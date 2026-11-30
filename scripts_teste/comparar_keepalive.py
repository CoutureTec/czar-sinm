"""Compara versões do czar-sinm na corrida do keep-alive da borda (timeout=3 s).

GETs não autenticados (respondem 401, nada é gravado) pela sessão do próprio SDK,
com intervalos sorteados em torno de 3 s. Conta os APIError(0) (conexão descartada)
e as novas tentativas registradas pelo SDK.
"""
import logging, random, sys, time
sys.path.insert(0, sys.argv[1])
from czarsinm.client import SINMClient
from czarsinm.exceptions import APIError

nome, n = sys.argv[2], int(sys.argv[3])
novas = []
logging.getLogger("czarsinm").addHandler(
    type("H", (logging.Handler,), {"emit": lambda s, r: novas.append(r.getMessage())})())
c = SINMClient(username="x", password="x", client_id="x", client_secret="x",
               base_url="https://www.zarcnm-h.cnptia.embrapa.br")
c._headers = lambda: {"Accept": "application/json"}  # sem token: a API responde 401

def chamar():
    try:
        c.listar_culturas(); return "200"
    except APIError as e:
        return str(e.status_code) if hasattr(e, "status_code") else str(e)[:12]

chamar()
cont = {}
for i in range(n):
    time.sleep(random.uniform(2.7, 3.4))
    r = chamar()
    cont[r] = cont.get(r, 0) + 1
    if r != "401":
        print(f"  [{i}] {r}")
print(f"RESULTADO {nome}: {n} requisições, {cont}, novas tentativas do SDK={len(novas)}")
for m in novas[:5]:
    print("  aviso:", m[:160])
