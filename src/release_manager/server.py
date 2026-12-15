import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import pagina

PORTA_PADRAO = 7130


def criar_servidor(porta=PORTA_PADRAO):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            try:
                if self.path == "/":
                    self._enviar(200, pagina(), "text/html; charset=utf-8")
                elif self.path == "/api/health":
                    self._enviar(200, json.dumps({"ok": True, "agente": "ARA 713 Release Manager", "porta": PORTA_PADRAO}))
                elif self.path == "/api/demo":
                    self._enviar(200, json.dumps(core.demo(), ensure_ascii=False))
                else:
                    self._enviar(404, json.dumps({"ok": False, "erro": "rota não encontrada"}, ensure_ascii=False))
            except Exception as e:  # noqa: BLE001
                self._enviar(400, json.dumps({"ok": False, "erro": str(e)}, ensure_ascii=False))

        def do_POST(self):
            try:
                if self.path != "/api/plano":
                    self._enviar(404, json.dumps({"ok": False, "erro": "rota não encontrada"}, ensure_ascii=False))
                    return
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > 512 * 1024:
                    raise ValueError("corpo grande demais")
                dados = json.loads(self.rfile.read(tamanho) or b"{}")
                resultado = core.plano(dados.get("atual", "0.1.0"), dados.get("tipo", "minor"), dados.get("projeto", "projeto"))
                self._enviar(200, json.dumps(resultado, ensure_ascii=False))
            except Exception as e:  # noqa: BLE001
                self._enviar(400, json.dumps({"ok": False, "erro": str(e)}, ensure_ascii=False))

    return ThreadingHTTPServer(("127.0.0.1", porta), Handler)


def servir(porta=PORTA_PADRAO):
    servidor = criar_servidor(porta)
    print(f"ARA 713 · Release Manager em http://127.0.0.1:{porta}/")
    servidor.serve_forever()
