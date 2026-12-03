#!/usr/bin/env python3
"""Dibuja una campana de Gauss con las ideas colocadas segun su probabilidad.

Solo usa la libreria estandar y genera un SVG.

Uso:
    python bell_curve.py ideas.json salida.svg

ideas.json:
{
  "title": "Ideas para ...",            (opcional)
  "typical": ["idea obvia 1", ...],      (ideas de la media, paso 2)
  "ideas": [{"name": "Idea", "p": 0.04}, ...]   (ideas finales con su p)
}

Posicion: una idea con probabilidad p de que la propusiera un LLM tipico
se coloca en z = Phi^-1(1 - p/2) (dos colas). p=1 -> centro; p=0.05 -> z~1.96.
Las ideas se reparten a izquierda y derecha solo para que no se pisen.
"""
import json
import math
import sys
from statistics import NormalDist
from xml.sax.saxutils import escape

N = NormalDist()
W, H = 900, 520
X0, X1 = 60, W - 60          # eje x
Y_BASE = 400                 # linea base de la curva
Y_TOP = 90                   # altura del pico
Z_MAX = 3.6
Z_TAIL = NormalDist().inv_cdf(1 - 0.10 / 2)   # p < 0.10 (umbral de la skill)


def zx(z):
    return X0 + (z + Z_MAX) / (2 * Z_MAX) * (X1 - X0)


def zy(z):
    return Y_BASE - (N.pdf(z) / N.pdf(0)) * (Y_BASE - Y_TOP)


def p_to_z(p):
    p = min(max(float(p), 1e-4), 1.0)
    if p >= 1.0:
        return 0.0
    return min(N.inv_cdf(1 - p / 2), Z_MAX - 0.1)


def zone_color(az):
    return "#15803d" if az >= Z_TAIL else ("#b45309" if az >= 1 else "#4b5563")


def short(text, n=26):
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


def build(data):
    title = data.get("title", "¿Cuánto te has alejado de la media?")
    typical = data.get("typical", [])
    ideas = sorted(data.get("ideas", []), key=lambda i: float(i.get("p", 1)))

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
        f'<text x="{W/2}" y="40" text-anchor="middle" font-size="22" '
        f'font-weight="600" fill="#1f2937">{escape(title)}</text>',
    ]

    # Zonas: centro (|z|<1), intermedia (1-2), colas (>2)
    def band(z_a, z_b, color):
        pts = [(zx(z_a), Y_BASE)]
        steps = 60
        for k in range(steps + 1):
            z = z_a + (z_b - z_a) * k / steps
            pts.append((zx(z), zy(z)))
        pts.append((zx(z_b), Y_BASE))
        d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        return f'<polygon points="{d}" fill="{color}"/>'

    out.append(band(-1, 1, "#e5e7eb"))
    for a, b in ((-Z_TAIL, -1), (1, Z_TAIL)):
        out.append(band(a, b, "#fde68a"))
    for a, b in ((-Z_MAX, -Z_TAIL), (Z_TAIL, Z_MAX)):
        out.append(band(a, b, "#86efac"))

    # Curva
    pts = " ".join(
        f"{zx(z):.1f},{zy(z):.1f}"
        for z in [(-Z_MAX + 2 * Z_MAX * k / 300) for k in range(301)]
    )
    out.append(f'<polyline points="{pts}" fill="none" stroke="#374151" stroke-width="2.5"/>')
    out.append(f'<line x1="{X0}" y1="{Y_BASE}" x2="{X1}" y2="{Y_BASE}" stroke="#374151" stroke-width="1.5"/>')

    # Etiquetas de zona
    for z, label in ((0, "La media (lo típico)"), (-1.32, "Raro"), (1.32, "Raro"),
                     (-2.6, "Cola (p&lt;0,10)"), (2.6, "Cola (p&lt;0,10)")):
        out.append(f'<text x="{zx(z):.1f}" y="{Y_BASE + 22}" text-anchor="middle" '
                   f'font-size="13" fill="#4b5563">{label}</text>')
    for z in (-3, -2, -1, 0, 1, 2, 3):
        out.append(f'<line x1="{zx(z):.1f}" y1="{Y_BASE}" x2="{zx(z):.1f}" y2="{Y_BASE + 5}" stroke="#374151"/>')

    # Ideas tipicas: puntos grises en el centro
    for k, _ in enumerate(typical[:10]):
        z = (k - (min(len(typical), 10) - 1) / 2) * 0.12
        out.append(f'<circle cx="{zx(z):.1f}" cy="{zy(z) + 14 + (k % 2) * 10:.1f}" r="5" '
                   f'fill="#9ca3af"><title>{escape(str(typical[k]))}</title></circle>')
    if typical:
        out.append(f'<text x="{zx(0):.1f}" y="{zy(0) - 10:.1f}" text-anchor="middle" font-size="12" '
                   f'fill="#6b7280">{len(typical)} ideas típicas descartadas</text>')

    # Ideas finales: puntos numerados (alternan lados) + leyenda debajo
    legend = []
    for k, idea in enumerate(ideas):
        side = 1 if k % 2 == 0 else -1
        z = p_to_z(idea.get("p", 1)) * side
        x, y = zx(z), zy(z)
        color = zone_color(abs(z))
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="{color}" stroke="#fff" stroke-width="2"/>')
        out.append(f'<text x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle" font-size="12" '
                   f'font-weight="700" fill="#fff">{k + 1}</text>')
        legend.append((k + 1, idea, abs(z), color))

    cols = 2
    rows = math.ceil(len(legend) / cols) if legend else 0
    for i, (num, idea, az, color) in enumerate(legend):
        col, row = i // rows if rows else 0, i % rows if rows else 0
        lx = 70 + col * (W / 2 - 20)
        ly = Y_BASE + 62 + row * 26
        name = escape(short(idea.get("name", f"Idea {num}"), 34))
        out.append(f'<circle cx="{lx:.1f}" cy="{ly - 4:.1f}" r="9" fill="{color}"/>')
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="11" '
                   f'font-weight="700" fill="#fff">{num}</text>')
        out.append(f'<text x="{lx + 16:.1f}" y="{ly:.1f}" font-size="14" fill="#1f2937">{name} '
                   f'<tspan fill="#6b7280" font-size="12">p≈{float(idea.get("p", 1)):.2f} · {az:.1f}σ</tspan></text>')
    legend_h = rows * 26

    # Resumen
    total_h = Y_BASE + 60 + legend_h + 70
    if ideas:
        zs = [p_to_z(i.get("p", 1)) for i in ideas]
        tails = sum(1 for z in zs if z >= Z_TAIL)
        avg = sum(zs) / len(zs)
        out.append(f'<text x="{W/2}" y="{total_h - 40}" text-anchor="middle" font-size="15" fill="#1f2937">'
                   f'Distancia media a la media: {avg:.1f}σ · {tails}/{len(ideas)} ideas en las colas (p&lt;0,10)</text>')
    out.append(f'<text x="{W/2}" y="{total_h - 18}" text-anchor="middle" font-size="11" fill="#9ca3af">'
               'p = probabilidad estimada de que un LLM típico la propusiera (estimación, no medida)</text>')
    out.append("</svg>")
    svg = "\n".join(out)
    svg = svg.replace(f'viewBox="0 0 {W} {H}"', f'viewBox="0 0 {W} {total_h}"', 1)
    svg = svg.replace(f'<rect width="{W}" height="{H}"', f'<rect width="{W}" height="{total_h}"', 1)
    return svg


def main():
    if len(sys.argv) != 3:
        sys.exit("Uso: python bell_curve.py ideas.json salida.svg")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(build(data))
    print(sys.argv[2])


if __name__ == "__main__":
    main()
