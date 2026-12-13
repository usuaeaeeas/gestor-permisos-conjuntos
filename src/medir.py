"""Mediciones de rendimiento del informe. Ejecutar: python src/medir.py"""

import csv
import gc
import statistics
import time
from pathlib import Path

from permisos import ConjuntoPermisos, Universo

SALIDA = Path(__file__).parent.parent / "docs" / "mediciones" / "tiempos.csv"


def mediana_ms(funcion, repeticiones=51) -> float:
    tiempos = []
    for _ in range(repeticiones):
        t = time.perf_counter()
        funcion()
        tiempos.append((time.perf_counter() - t) * 1000)
    return statistics.median(tiempos)


def main() -> None:
    gc.disable()               # evita pausas del recolector dentro de una medición
    filas = []
    for m in (250, 500, 1000, 2000, 4000, 8000):
        # |A| = |B| = m con la mitad de los elementos en común
        nombres = [f"permiso_{i}" for i in range(m + m // 2)]
        a, b = ConjuntoPermisos(nombres[:m]), ConjuntoPermisos(nombres[m // 2:])
        u = Universo(nombres)
        ma, mb = u.a_mascara(a), u.a_mascara(b)

        def xor_mil():
            for _ in range(1000):
                ma ^ mb

        filas.append([m, mediana_ms(lambda: a.union(b)), mediana_ms(lambda: a.interseccion(b)),
                      mediana_ms(lambda: a.diferencia_simetrica(b)), mediana_ms(xor_mil),
                      max(len(c) for c in a._cubetas)])
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, "w", newline="") as f:
        w = csv.writer(f)
        # 1000 XOR en ms equivalen a un XOR en microsegundos
        w.writerow(["m", "union_ms", "interseccion_ms", "delta_ms", "xor_us", "cubeta_max"])
        w.writerows(filas)
    for fila in filas:
        print(fila)


if __name__ == "__main__":
    main()
