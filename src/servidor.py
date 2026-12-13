"""
Interfaz web local. Ejecutar: python src/servidor.py y abrir http://127.0.0.1:8000

El navegador solo dibuja: todos los cálculos de conjuntos los hace el núcleo.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from permisos import ConjuntoPermisos, Grupo, Usuario, cota_inclusion_exclusion

PAGINA = Path(__file__).parent / "web" / "index.html"


def calcular(datos: dict) -> dict:
    """Permisos efectivos de un usuario que pertenece a los grupos recibidos."""
    u = Usuario("", [Grupo(str(i), ConjuntoPermisos(p)) for i, p in enumerate(datos["grupos"])])
    suma, union, disjuntos = cota_inclusion_exclusion([g.permisos for g in u.grupos])
    return {"union": sorted(u.efectivos_union()),
            "interseccion": sorted(u.efectivos_interseccion()),
            "suma": suma, "tam_union": union, "disjuntos": disjuntos}


def aplicar_delta(datos: dict) -> dict:
    """P(G) △ D. Sirve para aplicar un cambio y también para revertirlo."""
    a, d = ConjuntoPermisos(datos["permisos"]), ConjuntoPermisos(datos["delta"])
    return {"permisos": sorted(a.diferencia_simetrica(d))}


RUTAS = {"/api/calcular": calcular, "/api/delta": aplicar_delta}


class Manejador(BaseHTTPRequestHandler):
    def _responder(self, estado: int, tipo: str, cuerpo: bytes) -> None:
        self.send_response(estado)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._responder(200, "text/html", PAGINA.read_bytes())
        else:
            self._responder(404, "text/plain", b"no encontrado")

    def do_POST(self):
        funcion = RUTAS.get(self.path)
        if funcion is None:
            return self._responder(404, "application/json", b"{}")
        try:
            datos = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            estado, salida = 200, funcion(datos)
        except (KeyError, TypeError, ValueError, AttributeError) as error:
            estado, salida = 400, {"error": str(error)}
        self._responder(estado, "application/json", json.dumps(salida).encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print("Abrir http://127.0.0.1:8000 (Ctrl+C para salir)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Manejador).serve_forever()
