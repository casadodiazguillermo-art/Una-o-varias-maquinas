"""Experimento real: repartir un trabajo entre varios procesos y medir cuánto mejora.

Cada proceso hace de "máquina". El trabajo son trozos de datos que hay que
procesar (calcular su resumen SHA-256). Una parte del trabajo se hace a
propósito en un solo proceso, para ver la ley de Amdahl con datos medidos.

Uso:
    python medir.py                 # 1, 2 y 4 procesos, 10 % fijo
    python medir.py --procesos 1 2 4 8 --fija 0.25 --trozos 40

Los tiempos dependen de tu ordenador: lo importante es la forma, no los segundos.
"""

import argparse
import hashlib
import os
import time
from multiprocessing import Pool

TAMANO_TROZO = 8 * 1024 * 1024  # 8 MB por trozo
VUELTAS = 25                     # cuántas veces se procesa cada trozo


def procesar_trozo(semilla: int) -> str:
    """Simula leer y procesar un trozo de datos."""
    datos = semilla.to_bytes(4, "little") * (TAMANO_TROZO // 4)
    h = hashlib.sha256()
    for _ in range(VUELTAS):
        h.update(datos)
    return h.hexdigest()


def ejecutar(procesos: int, trozos: int, fija: float) -> float:
    """Segundos que tarda todo el trabajo con `procesos` en paralelo."""
    n_fijos = round(trozos * fija)
    fijos, repartibles = range(n_fijos), range(n_fijos, trozos)
    inicio = time.perf_counter()
    for t in fijos:                       # la parte que no se puede repartir
        procesar_trozo(t)
    with Pool(processes=procesos) as pool:  # la parte repartida
        pool.map(procesar_trozo, repartibles, chunksize=1)
    return time.perf_counter() - inicio


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Medir la mejora al repartir un trabajo")
    p.add_argument("--procesos", type=int, nargs="+", default=[1, 2, 4])
    p.add_argument("--trozos", type=int, default=20, help="trozos de trabajo (20)")
    p.add_argument("--fija", type=float, default=0.10, help="parte que no se reparte (0.10)")
    a = p.parse_args(argv)

    print(f"Núcleos en este ordenador: {os.cpu_count()}")
    print(f"Trabajo: {a.trozos} trozos de {TAMANO_TROZO // 2**20} MB; "
          f"{round(a.trozos * a.fija)} se hacen en un solo proceso ({a.fija:.0%})\n")
    print(f"{'Procesos':>8}  {'Segundos':>9}  {'Mejora medida':>13}  {'Mejora teórica (Amdahl)':>24}")

    base = None
    for n in a.procesos:
        seg = ejecutar(n, a.trozos, a.fija)
        base = base or seg
        teorica = 1 / (a.fija + (1 - a.fija) / n)
        print(f"{n:>8}  {seg:>9.2f}  {base / seg:>12.2f}x  {teorica:>23.2f}x")

    print("\nLa mejora medida suele quedar algo por debajo de la teórica: arrancar procesos y")
    print("repartirles el trabajo también cuesta. Es el 'precio de repartir' del examen.")


if __name__ == "__main__":  # obligatorio en Windows para usar multiprocessing
    main()
