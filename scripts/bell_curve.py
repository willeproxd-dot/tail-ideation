#!/usr/bin/env python3
"""Campana de Gauss: cuanto se alejan las ideas de lo tipico.

Solo libreria estandar. Genera un SVG.

Uso:
    python bell_curve.py ideas.json salida.svg

ideas.json:
{
  "title": "...",                                          (opcional)
  "typical": ["idea tipica 1 con su descripcion", ...],   (minimo 4)
  "ideas": [{"name": "Idea", "desc": "de que va", "p": 0.04}, ...]
}

Modo MEDIDO (por defecto si hay >= 4 tipicas). Similitud, por orden de preferencia:
  1. "sim": matriz de un juez ciego (ver scripts/judge.py) -> por significado.
  2. embeddings multilingues si sentence-transformers esta instalado.
  3. TF-IDF de palabras + trigramas (solo vocabulario).
  Se puede forzar con "method": "juez" | "embeddings" | "palabras".
  Con TF-IDF, cada texto se convierte en un vector (palabras + trigramas de letras).
  Distancia de un texto a lo tipico = 1 - su maxima similitud coseno con las
  ideas tipicas. Las tipicas tambien se miden entre si (dejando una fuera) y
  forman la campana: media 0, desviacion 1. Cada idea se coloca en
      z = (distancia_idea - media_tipicas) / desviacion_tipicas
  z > 0: mas lejos de lo tipico que lo tipico entre si. El modelo no elige z.
  Limite: es distancia de VOCABULARIO; la misma idea con otras palabras
  puntua lejos. Por eso se muestra tambien la p estimada, como contraste.

Modo ESTIMADO (menos de 4 tipicas): usa la p que estimo el modelo,
  z = Phi^-1(1 - p/2), y lo dice en el subtitulo.
"""
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from statistics import NormalDist, mean, pstdev
from xml.sax.saxutils import escape

N = NormalDist()
W = 900
X0, X1 = 60, W - 60
Y_BASE, Y_TOP = 400, 90
Z_MAX = 3.6
Z_TAIL = N.inv_cdf(1 - 0.10 / 2)   # 1,64: misma frontera que p < 0,10
STOP = set("""a al algo con de del el en es esta este la las lo los mas o para
por que se sin su sus un una uno y the of and to in for with on""".split())


def fmt(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def short(text, n=40):
    text = str(text)
    return text if len(text) <= n else text[: n - 1] + "…"


def parse_p(value, name):
    try:
        p = float(str(value).replace(",", "."))
    except (TypeError, ValueError):
        sys.exit(f"Error: la idea '{name}' tiene p='{value}', que no es un número entre 0 y 1.")
    if not 0 <= p <= 1:
        sys.exit(f"Error: la idea '{name}' tiene p={p}; debe estar entre 0 y 1.")
    return max(p, 1e-4)


def norm(text):
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def features(text):
    words = [w for w in re.findall(r"[a-z0-9]+", norm(text)) if w not in STOP and len(w) > 2]
    feats = Counter(f"w:{w}" for w in words)
    for w in words:
        padded = f"_{w}_"
        for i in range(len(padded) - 2):
            feats[f"c:{padded[i:i+3]}"] += 0.3
    return feats


def tfidf(docs):
    feats = [features(d) for d in docs]
    df = Counter(k for f in feats for k in f)
    n = len(docs)
    vecs = []
    for f in feats:
        # sin el +1 habitual: las palabras del tema (en casi todos los textos) pesan ~0
        v = {k: c * math.log((1 + n) / (1 + df[k])) for k, c in f.items()}
        size = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({k: x / size for k, x in v.items()})
    return vecs


def cos(a, b):
    if len(a) > len(b):
        a, b = b, a
    return sum(x * b.get(k, 0.0) for k, x in a.items())


def lexical_sims(texts):
    vecs = tfidf(texts)
    return [[cos(a, b) for b in vecs] for a in vecs]


def embedding_sims(texts):
    """Embeddings multilingues si sentence-transformers esta instalado; si no, None."""
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
        vecs = model.encode(texts, normalize_embeddings=True)
        return [[float(sum(x * y for x, y in zip(a, b))) for b in vecs] for a in vecs]
    except Exception:
        return None


def judge_sims(data, n):
    """Matriz de similitud de un juez ciego (scripts/judge.py merge). Escala 0-10 o 0-1."""
    m = data.get("sim")
    if not m or len(m) != n or any(len(r) != n for r in m):
        return None
    top = max(max(r) for r in m) or 1
    scale = 10.0 if top > 1 else 1.0
    return [[v / scale for v in r] for r in m]


def nn_sims(data, nt, ni):
    nn = data.get("nn")
    if not nn or len(nn.get("typical", [])) != nt or len(nn.get("ideas", [])) != ni:
        return None
    return [v / 10 for v in nn["typical"]], [v / 10 for v in nn["ideas"]]


def measured_z(typical, ideas, data):
    nt = len(typical)
    nnres = nn_sims(data, nt, len(ideas)) if data.get("method", "auto") in ("auto", "juez") else None
    if nnres:
        typ_max, idea_max = nnres
        typ_d = [1 - m for m in typ_max]
        mu, sd = mean(typ_d), max(pstdev(typ_d), 0.05)
        return ([((1 - m) - mu) / sd for m in idea_max], [(d - mu) / sd for d in typ_d], "juez", idea_max)
    texts = list(typical) + [f"{i.get('name', '')}. {i.get('desc', '')}" for i in ideas]
    nt = len(typical)
    method = data.get("method", "auto")
    sims, used = None, None
    if method in ("auto", "juez"):
        sims, used = judge_sims(data, len(texts)), "juez"
    if sims is None and method in ("auto", "embeddings"):
        sims, used = embedding_sims(texts), "embeddings"
    if sims is None:
        sims, used = lexical_sims(texts), "palabras"
    typ_d = [1 - max(sims[j][k] for k in range(nt) if k != j) for j in range(nt)]
    mu, sd = mean(typ_d), max(pstdev(typ_d), 0.05)
    idea_max = [max(sims[nt + i][j] for j in range(nt)) for i in range(len(ideas))]
    idea_d = [1 - m for m in idea_max]
    return [(d - mu) / sd for d in idea_d], [(d - mu) / sd for d in typ_d], used, idea_max


def ratings(ideas, data, idea_max, used, zs):
    """Nota 0-10 = media geométrica de Distinción y Utilidad (una idea copia o absurda saca nota baja).
    Distinción = 10 * (1 - parecido con la típica más cercana); en modo palabras, 5 + 2,5·z.
    Utilidad = juez ciego ("util", 1-5) si existe; si no, 'u' (1-5) estimada por el modelo."""
    nt = len(data.get("typical", []))
    judged = data.get("util")
    res = []
    for k, i in enumerate(ideas):
        if judged and len(judged) == nt + len(ideas):
            u, src = float(judged[nt + k]), "juez"
        elif "u" in i:
            u, src = float(i["u"]), "estimada"
        else:
            u, src = None, None
        if used == "palabras":  # los parecidos léxicos son siempre bajos: se usa la σ (0σ = 5, 2σ = 10)
            d10 = max(0.0, min(10.0, 5 + 2.5 * zs[k]))
        else:
            d10 = max(0.0, min(10.0, 10 * (1 - idea_max[k]))) if idea_max else None
        u10 = (u - 1) / 4 * 10 if u is not None else None
        nota = math.sqrt(d10 * u10) if d10 is not None and u10 is not None else None
        flag = "copia" if idea_max and idea_max[k] >= 0.7 else ("absurda" if u is not None and u <= 1.5 else "")
        res.append(dict(d=d10, u=u10, nota=nota, src=src, flag=flag))
    typ_u = None
    if judged and len(judged) == nt + len(ideas) and nt:
        typ_u = mean((float(x) - 1) / 4 * 10 for x in judged[:nt])
    return res, typ_u


def zx(z):
    z = max(-Z_MAX + 0.15, min(Z_MAX - 0.15, z))
    return X0 + (z + Z_MAX) / (2 * Z_MAX) * (X1 - X0)


def zy(z):
    z = max(-Z_MAX + 0.15, min(Z_MAX - 0.15, z))
    return Y_BASE - (N.pdf(z) / N.pdf(0)) * (Y_BASE - Y_TOP)


def color(z):
    return "#15803d" if z >= Z_TAIL else ("#b45309" if z >= 1 else "#4b5563")


def build(data):
    typical = [str(t) for t in data.get("typical", [])]
    ideas = list(data.get("ideas", []))
    for i in ideas:
        i["_p"] = parse_p(i["p"], i.get("name", "?")) if "p" in i else None
    mode = "medido" if len(typical) >= 4 and ideas else "estimado"
    if mode == "estimado" and any(i["_p"] is None for i in ideas):
        sys.exit("Error: sin al menos 4 ideas típicas hace falta 'p' en cada idea.")

    if mode == "medido":
        zs, typ_z, used, idea_max = measured_z(typical, ideas, data)
        rates, typ_u = ratings(ideas, data, idea_max, used, zs)
        mode = f"medido ({used})"
        sub = {"juez": "Distancia por significado, puntuada por un juez ciego (no la elige quien generó las ideas)",
               "embeddings": "Distancia por significado (embeddings multilingües), no la elige el modelo",
               "palabras": "Distancia por vocabulario (no por significado), no la elige el modelo"}[used]
        if not all(i.get("desc") for i in ideas):
            sub += " · añade 'desc' a cada idea"
    else:
        zs = [N.inv_cdf(1 - i["_p"] / 2) for i in ideas]
        typ_z = [0.0] * len(typical)
        rates, typ_u, used = [dict(d=None, u=None, nota=None, src=None, flag="")] * len(ideas), None, None
        sub = "Posición según la p que estimó el propio modelo (no es una medida)"
    title = data.get("title", "¿Cuánto se alejan las ideas de lo típico?")
    if typical:
        sub += f" · rombos grises = {len(typical)} ideas típicas"
    has_nota = any(r["nota"] is not None for r in rates)
    order = sorted(range(len(ideas)), key=(lambda k: -(rates[k]["nota"] or 0)) if has_nota else (lambda k: -zs[k]))
    out = []

    def band(a, b, fill):
        pts = [(zx(a), Y_BASE)] + [(zx(a + (b - a) * s / 50), zy(a + (b - a) * s / 50)) for s in range(51)] + [(zx(b), Y_BASE)]
        return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}"/>'

    out.append(f'<text x="{W/2}" y="38" text-anchor="middle" font-size="22" font-weight="600" fill="#1f2937">{escape(title)}</text>')
    out.append(f'<text x="{W/2}" y="62" text-anchor="middle" font-size="13" fill="#6b7280">{escape(sub)}</text>')
    out.append(band(-Z_MAX + 0.15, 1, "#e5e7eb"))
    out.append(band(1, Z_TAIL, "#fde68a"))
    out.append(band(Z_TAIL, Z_MAX - 0.15, "#86efac"))
    curve = " ".join(f"{zx(-Z_MAX + 2*Z_MAX*k/200):.1f},{zy(-Z_MAX + 2*Z_MAX*k/200):.1f}" for k in range(201))
    out.append(f'<polyline points="{curve}" fill="none" stroke="#374151" stroke-width="2.5"/>')
    out.append(f'<line x1="{X0}" y1="{Y_BASE}" x2="{X1}" y2="{Y_BASE}" stroke="#374151" stroke-width="1.5"/>')
    for z, lab in ((-2.0, "Más típico aún"), (0, "Lo típico"), (1.32, "Distinto"), (2.6, "Muy distinto (cola)")):
        out.append(f'<text x="{zx(z):.1f}" y="{Y_BASE+22}" text-anchor="middle" font-size="13" fill="#4b5563">{lab}</text>')

    # ideas típicas: rombos sobre el eje, apilados si coinciden (no se tapan ni se confunden con las tuyas)
    stack = {}
    for k, z in enumerate(typ_z):
        x = round(zx(z))
        n = sum(1 for px in stack if abs(px - x) < 10 for _ in range(stack[px]))
        stack[x] = stack.get(x, 0) + 1
        y = Y_BASE - 7 - n * 11
        out.append(f'<path d="M{x},{y-5} L{x+5},{y} L{x},{y+5} L{x-5},{y} Z" fill="#9ca3af" stroke="#fff" stroke-width="1">'
                   f'<title>{escape(typical[k])}</title></path>')

    placed = []
    for rank, k in enumerate(order):
        x, y0 = zx(zs[k]), min(zy(zs[k]), Y_BASE - 14)
        y = y0
        step = 26 if y0 < Y_BASE - 150 else -26  # cerca del pico, hacia dentro; en las colas, hacia arriba
        while any(abs(x - px) < 26 and abs(y - py) < 26 for px, py in placed):
            y += step
        placed.append((x, y))
        c = color(zs[k])
        if y != y0:
            out.append(f'<line x1="{x:.1f}" y1="{y0:.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{c}" stroke-width="1.5"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{c}" stroke="#fff" stroke-width="2"/>')
        out.append(f'<text x="{x:.1f}" y="{y+4:.1f}" text-anchor="middle" font-size="12" font-weight="700" fill="#fff">{rank+1}</text>')

    rows = len(order)
    for rank, k in enumerate(order):
        lx, ly = 70, Y_BASE + 62 + rank * 28
        c = color(zs[k])
        r = rates[k]
        parts = []
        if r["nota"] is not None:
            parts.append(f"distinta {fmt(r['d'], 0)} · útil {fmt(r['u'], 0)}" + (" (est.)" if r["src"] == "estimada" else ""))
        parts.append(f"{fmt(zs[k], 1)}σ")
        if ideas[k]["_p"] is not None:
            parts.append(f"p≈{fmt(ideas[k]['_p'])}")
        if r["flag"]:
            parts.append(r["flag"].upper())
        out.append(f'<circle cx="{lx:.1f}" cy="{ly-4:.1f}" r="9" fill="{c}"/>')
        out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#fff">{rank+1}</text>')
        if r["nota"] is not None:
            out.append(f'<text x="{lx+16:.1f}" y="{ly:.1f}" font-size="15" font-weight="700" fill="#1f2937">{fmt(r["nota"], 1)}</text>')
        nx = lx + (58 if r["nota"] is not None else 16)
        out.append(f'<text x="{nx:.1f}" y="{ly:.1f}" font-size="14" fill="#1f2937">{escape(short(ideas[k].get("name", "Idea"), 44))} '
                   f'<tspan fill="#6b7280" font-size="12">{" · ".join(parts)}</tspan></text>')
    rows_h = rows * 28
    total_h = Y_BASE + 60 + rows_h + 70
    if ideas:
        tails = sum(z >= Z_TAIL for z in zs)
        copies = sum(r["flag"] == "copia" for r in rates)
        line = f"{tails}/{len(zs)} en la cola · {copies}/{len(zs)} copias de una típica"
        if has_nota:
            line = f"Nota media {fmt(mean(r['nota'] for r in rates if r['nota'] is not None), 1)}/10 · " + line
            if typ_u is not None:
                line += f" · utilidad {fmt(mean(r['u'] for r in rates), 1)} vs típicas {fmt(typ_u, 1)}"
        out.append(f'<text x="{W/2}" y="{total_h-40}" text-anchor="middle" font-size="15" fill="#1f2937">{escape(line)}</text>')
    note = ("Nota = media geométrica de distinta y útil (0-10) · σ = cuánto se diferencian las típicas entre sí"
            if mode.startswith("medido") else "p = probabilidad estimada por el modelo de que un LLM típico la propusiera")
    out.append(f'<text x="{W/2}" y="{total_h-18}" text-anchor="middle" font-size="11" fill="#9ca3af">{escape(note)}</text>')

    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {total_h}" '
            f'font-family="system-ui, -apple-system, Segoe UI, sans-serif">'
            f'<rect width="{W}" height="{total_h}" fill="#ffffff"/>')
    return head + "\n".join(out) + "</svg>", mode, zs, rates, order, ideas


def main():
    if len(sys.argv) != 3:
        sys.exit("Uso: python bell_curve.py ideas.json salida.svg")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    svg, mode, zs, rates, order, ideas = build(data)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{sys.argv[2]} (modo {mode})")
    for rank, k in enumerate(order):
        r = rates[k]
        nota = f"{fmt(r['nota'], 1):>4}" if r["nota"] is not None else "   -"
        d = fmt(r["d"], 0) if r["d"] is not None else "-"
        u = (fmt(r["u"], 0) + (" est." if r["src"] == "estimada" else "")) if r["u"] is not None else "-"
        print(f"{rank+1}. nota {nota} | distinta {d} | útil {u} | {fmt(zs[k], 1)}σ {r['flag']} | {ideas[k].get('name', '')}")


if __name__ == "__main__":
    main()
