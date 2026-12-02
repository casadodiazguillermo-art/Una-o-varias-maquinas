"""¿Una máquina o varias? Cuánto se tarda en leer unos datos y si cabe en la noche.

Responde al Problema 3 del examen: 12 TB, ventana de 8 horas, 200 MB/s por máquina.

  tiempo con n máquinas = T1 x f  +  T1 x (1 - f) / n

  T1 = lo que tarda una sola máquina
  f  = parte del trabajo que NO se puede repartir (la hace una sola máquina)

Uso:
    python tiempos.py                          # los datos del examen
    python tiempos.py --tb 30 --ventana 6 --fija 0.2
    python tiempos.py --grafica grafica.svg    # además dibuja la gráfica
"""

import argparse

MB_POR_TB = 1_000_000
SEGUNDOS_POR_HORA = 3_600


def horas_lectura(tb: float, mb_s: float, maquinas: int = 1, parte_fija: float = 0.0) -> float:
    """Horas que se tarda en leer `tb` con `maquinas` iguales."""
    if mb_s <= 0 or maquinas < 1:
        raise ValueError("Hace falta velocidad > 0 y al menos 1 máquina")
    if not 0 <= parte_fija <= 1:
        raise ValueError("La parte fija va de 0 a 1 (por ejemplo 0.10 = 10 %)")
    una = tb * MB_POR_TB / mb_s / SEGUNDOS_POR_HORA
    return una * parte_fija + una * (1 - parte_fija) / maquinas


def tb_por_ventana(horas: float, mb_s: float, maquinas: int = 1) -> float:
    """TB que da tiempo a leer en `horas` (todo repartible)."""
    return mb_s * horas * SEGUNDOS_POR_HORA * maquinas / MB_POR_TB


def aceleracion(maquinas: int, parte_fija: float = 0.0) -> float:
    """Cuántas veces más rápido que una sola máquina (ley de Amdahl)."""
    return 1 / (parte_fija + (1 - parte_fija) / maquinas)


def maquinas_minimas(tb, mb_s, ventana_h, parte_fija=0.0, tope=10_000):
    """La menor cantidad de máquinas con la que cabe en la ventana, o None si no hay forma."""
    for n in range(1, tope + 1):
        if horas_lectura(tb, mb_s, n, parte_fija) <= ventana_h:
            return n
    return None


def _num(x: float, dec: int = 1) -> str:
    """Formato español: 16.666 -> '16,7'; 60000 -> '60.000'."""
    if abs(x - round(x)) < 1e-9:  # 15.000000000000002 también es 15
        return f"{round(x):,}".replace(",", ".")
    entero, d = f"{x:,.{dec}f}".split(".")
    return entero.replace(",", ".") + "," + d


def _cabe(horas: float, ventana: float) -> str:
    return "cabe en la ventana" if horas <= ventana else "NO cabe en la ventana"


# ------------------------------------------------------------------ informe
def informe(tb, mb_s, ventana, maquinas, fija) -> str:
    mb = tb * MB_POR_TB
    seg = mb / mb_s
    t1 = horas_lectura(tb, mb_s)
    seg_v = ventana * SEGUNDOS_POR_HORA
    tn = horas_lectura(tb, mb_s, maquinas)
    parte_f = t1 * fija
    parte_r = t1 * (1 - fija)
    tnf = horas_lectura(tb, mb_s, maquinas, fija)
    pct = _num(fija * 100)

    lineas = [
        f"{_num(tb)} TB, ventana de {_num(ventana)} h, {_num(mb_s)} MB/s por máquina",
        "",
        "a) Una sola máquina:",
        f"   {_num(tb)} TB = {_num(mb)} MB",
        f"   {_num(mb)} / {_num(mb_s)} = {_num(seg)} s",
        f"   {_num(seg)} / 3.600 = {_num(t1)} h -> {_cabe(t1, ventana)}",
        "",
        "b) Lo máximo que lee una máquina en la ventana:",
        f"   {_num(ventana)} h x 3.600 = {_num(seg_v)} s",
        f"   {_num(mb_s)} x {_num(seg_v)} = {_num(mb_s * seg_v)} MB"
        f" = {_num(tb_por_ventana(ventana, mb_s), 2)} TB",
        "",
        f"c) Con {maquinas} máquinas:",
        f"   Todo repartible: {_num(t1)} / {maquinas} = {_num(tn)} h -> {_cabe(tn, ventana)}",
        f"   Con un {pct} % que no se reparte:",
        f"     parte fija: {_num(t1)} x {_num(fija, 2)} = {_num(parte_f, 2)} h",
        f"     parte repartida: {_num(parte_r, 2)} / {maquinas} = {_num(parte_r / maquinas, 2)} h",
        f"     total: {_num(parte_f, 2)} + {_num(parte_r / maquinas, 2)} = {_num(tnf)} h"
        f" -> {_cabe(tnf, ventana)}",
        f"   Va {_num(aceleracion(maquinas, fija))} veces más rápido, no {maquinas}:"
        " la parte fija frena la mejora (ley de Amdahl).",
        "",
    ]
    minimo = maquinas_minimas(tb, mb_s, ventana, fija)
    lineas.append(f"Máquinas mínimas para caber en {_num(ventana)} h con un {pct} % fijo: "
                  + (str(minimo) if minimo else "ninguna, la parte fija sola ya no cabe"))
    lineas += ["", f"{'Máquinas':>8}  {'Todo repartible':>16}  {pct + ' % fijo':>12}  {'Aceleración':>11}"]
    for n in (1, 2, 4, 8, 16, 32):
        lineas.append(f"{n:>8}  {_num(horas_lectura(tb, mb_s, n), 2) + ' h':>16}  "
                      f"{_num(horas_lectura(tb, mb_s, n, fija), 2) + ' h':>12}  "
                      f"{_num(aceleracion(n, fija), 2) + 'x':>11}")
    lineas.append(f"Con infinitas máquinas nunca baja de {_num(t1 * fija, 2)} h (la parte fija).")
    return "\n".join(lineas)


# ------------------------------------------------------------------ gráfica
def grafica_svg(tb, mb_s, ventana, fija, max_maquinas=8) -> str:
    """Gráfica en SVG hecha a mano (sin librerías): horas según el número de máquinas."""
    ancho, alto, m = 640, 380, 60
    t1 = horas_lectura(tb, mb_s)
    ymax = max(t1, ventana) * 1.1

    def x(n):
        return m + (n - 1) / (max_maquinas - 1) * (ancho - 2 * m)

    def y(h):
        return alto - m - h / ymax * (alto - 2 * m)

    def linea(valores, color, discontinua=False):
        pts = " ".join(f"{x(n):.1f},{y(h):.1f}" for n, h in valores)
        dash = ' stroke-dasharray="6 4"' if discontinua else ""
        puntos = "".join(f'<circle cx="{x(n):.1f}" cy="{y(h):.1f}" r="3.5" fill="{color}"/>'
                         for n, h in valores)
        return (f'<polyline points="{pts}" fill="none" stroke="{color}" '
                f'stroke-width="2.5"{dash}/>{puntos}')

    ns = range(1, max_maquinas + 1)
    todo = [(n, horas_lectura(tb, mb_s, n)) for n in ns]
    conf = [(n, horas_lectura(tb, mb_s, n, fija)) for n in ns]
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" '
        'font-family="sans-serif" font-size="13">',
        f'<rect width="{ancho}" height="{alto}" fill="white"/>',
        f'<text x="{ancho / 2}" y="28" text-anchor="middle" font-size="16" font-weight="bold">'
        f'Horas para leer {_num(tb)} TB a {_num(mb_s)} MB/s por máquina</text>',
    ]
    paso = 2 if ymax <= 20 else 5
    h = 0
    while h <= ymax:
        partes.append(f'<line x1="{m}" x2="{ancho - m}" y1="{y(h):.1f}" y2="{y(h):.1f}" stroke="#e5e5e5"/>'
                      f'<text x="{m - 8}" y="{y(h) + 4:.1f}" text-anchor="end" fill="#555">{h}</text>')
        h += paso
    for n in ns:
        partes.append(f'<text x="{x(n):.1f}" y="{alto - m + 20}" text-anchor="middle" fill="#555">{n}</text>')
    lx = ancho - m - 230
    partes += [
        f'<text x="{ancho / 2}" y="{alto - 14}" text-anchor="middle" fill="#333">Número de máquinas</text>',
        f'<text x="18" y="{alto / 2}" text-anchor="middle" fill="#333" '
        f'transform="rotate(-90 18 {alto / 2})">Horas</text>',
        f'<line x1="{m}" x2="{ancho - m}" y1="{y(ventana):.1f}" y2="{y(ventana):.1f}" '
        'stroke="#c0392b" stroke-width="2" stroke-dasharray="3 3"/>',
        f'<text x="{ancho - m}" y="{y(ventana) - 6:.1f}" text-anchor="end" fill="#c0392b">'
        f'Ventana de {_num(ventana)} h</text>',
        linea(todo, "#1f4e79"),
        linea(conf, "#e67e22", discontinua=True),
        f'<rect x="{lx}" y="52" width="230" height="48" fill="white" stroke="#ccc"/>',
        f'<line x1="{lx + 10}" x2="{lx + 35}" y1="68" y2="68" stroke="#1f4e79" stroke-width="2.5"/>',
        f'<text x="{lx + 42}" y="72">Todo repartible</text>',
        f'<line x1="{lx + 10}" x2="{lx + 35}" y1="88" y2="88" stroke="#e67e22" '
        'stroke-width="2.5" stroke-dasharray="6 4"/>',
        f'<text x="{lx + 42}" y="92">Un {_num(fija * 100)} % no se reparte</text>',
        "</svg>",
    ]
    return "\n".join(partes)


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="¿Una máquina o varias?")
    p.add_argument("--tb", type=float, default=12, help="TB a leer (12)")
    p.add_argument("--velocidad", type=float, default=200, help="MB/s por máquina (200)")
    p.add_argument("--ventana", type=float, default=8, help="horas disponibles (8)")
    p.add_argument("--maquinas", type=int, default=4, help="máquinas para el apartado c (4)")
    p.add_argument("--fija", type=float, default=0.10, help="parte que no se reparte, de 0 a 1 (0.10)")
    p.add_argument("--grafica", metavar="FICHERO.svg", help="guardar una gráfica en SVG")
    a = p.parse_args(argv)
    print(informe(a.tb, a.velocidad, a.ventana, a.maquinas, a.fija))
    if a.grafica:
        with open(a.grafica, "w", encoding="utf-8") as f:
            f.write(grafica_svg(a.tb, a.velocidad, a.ventana, a.fija))
        print(f"\nGráfica guardada en {a.grafica}")


if __name__ == "__main__":
    main()
