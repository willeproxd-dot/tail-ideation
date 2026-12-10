#!/usr/bin/env python3
"""Juez ciego: similitud por SIGNIFICADO sin embeddings.

MODO RECOMENDADO (v1.5), vecino más cercano: escala a 30+ típicas, dos órdenes, varios jueces.
  python judge.py nn-prompt ideas.json 1 > p1.txt   y   ... 2 > p2.txt  (orden inverso)
  Pasa cada prompt a uno o varios jueces nuevos (mejor de modelos distintos) y guarda
  cada respuesta como resp_orden1_<juez>.txt / resp_orden2_<juez>.txt
  python judge.py nn-merge ideas.json resp_orden*_*.txt   -> promedia todo en "nn" y "util"

MODO ANTIGUO, todos los pares (solo para pocas típicas):

1) python judge.py prompt ideas.json > prompt.txt   (parecido de mecanismo + utilidad 1-5)
   Baraja todos los textos (tipicas + ideas), los numera sin decir cual es cual
   y guarda el orden en ideas.json ("_judge_order"). Pasa prompt.txt a un modelo
   NUEVO (subagente o chat aparte) que no haya visto la generacion.
2) python judge.py merge ideas.json respuesta.txt
   Lee el JSON del juez y escribe la matriz "sim" (0-10) en ideas.json.
3) python bell_curve.py ideas.json campana.svg   -> usa la matriz del juez.
"""
import json
import random
import re
import sys


def texts(data):
    t = [str(x) for x in data.get("typical", [])]
    t += [f"{i.get('name', '')}: {i.get('desc', '')}" for i in data.get("ideas", [])]
    return t


def prompt(path):
    data = json.load(open(path, encoding="utf-8"))
    items = texts(data)
    order = list(range(len(items)))
    random.Random(len(items) * 7919).shuffle(order)
    data["_judge_order"] = order
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    lines = "\n".join(f"{pos + 1}. {items[k]}" for pos, k in enumerate(order))
    print(f"""Eres un evaluador. Abajo hay {len(items)} ideas numeradas sobre el mismo tema.
Para CADA par de ideas (i < j), puntúa de 0 a 10 cuánto se parecen en su MECANISMO CENTRAL
(cómo funcionan), no en las palabras ni en el tema común:
0 = mecanismos sin nada en común · 5 = comparten la mitad del mecanismo · 10 = la misma idea.

{lines}

Además, puntúa la UTILIDAD de cada idea de 1 a 5: ¿se podría hacer con medios razonables y
serviría de verdad para el objetivo? (1 = absurda o inviable · 3 = viable con pegas · 5 = viable y muy útil).
No premies ni castigues la originalidad.

Responde SOLO con JSON: {{"pairs": [[i, j, puntuación], ...], "util": {{"1": u, "2": u, ...}}}}
con los {len(items) * (len(items) - 1) // 2} pares y las {len(items)} utilidades.""")


def merge(path, answer_path):
    data = json.load(open(path, encoding="utf-8"))
    order = data.get("_judge_order")
    if not order:
        sys.exit("Primero ejecuta: judge.py prompt ideas.json")
    raw = open(answer_path, encoding="utf-8").read()
    match = re.search(r"\{.*\}", raw, re.S)
    if not match:
        sys.exit("No encuentro JSON en la respuesta del juez.")
    pairs = json.loads(match.group(0))["pairs"]
    n = len(order)
    sim = [[10.0 if a == b else None for b in range(n)] for a in range(n)]
    for i, j, s in pairs:
        a, b = order[int(i) - 1], order[int(j) - 1]
        sim[a][b] = sim[b][a] = float(s)
    missing = sum(v is None for r in sim for v in r)
    if missing:
        sys.exit(f"Faltan {missing // 2} pares en la respuesta del juez.")
    data["sim"] = sim
    util = json.loads(match.group(0)).get("util")
    if util:
        u = [None] * n
        for pos, val in util.items():
            u[order[int(pos) - 1]] = float(val)
        if None in u:
            sys.exit("Faltan utilidades en la respuesta del juez.")
        data["util"] = u
    data.pop("_judge_order", None)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Matriz {n}x{n} guardada en {path}")


# ---------- modo "vecino más cercano" (escala a muchas típicas; dos órdenes; varios jueces) ----------
def nn_layout(data, orden):
    nt, ni = len(data.get("typical", [])), len(data.get("ideas", []))
    rng = random.Random(1000 * int(orden) + nt * 31 + ni)
    T = list(range(nt)); rng.shuffle(T)
    X = [("i", k) for k in range(ni)] + [("t", k) for k in range(nt)]
    rng.shuffle(X)
    if int(orden) % 2 == 0:
        T.reverse(); X.reverse()
    return T, X


def nn_prompt(path, orden):
    data = json.load(open(path, encoding="utf-8"))
    typ = [str(x) for x in data.get("typical", [])]
    ideas = [f"{i.get('name', '')}: {i.get('desc', '')}" for i in data.get("ideas", [])]
    T, X = nn_layout(data, orden)
    tpos = {k: p + 1 for p, k in enumerate(T)}
    tl = "\n".join(f"T{p + 1}. {typ[k]}" for p, k in enumerate(T))
    xl = []
    for p, (kind, k) in enumerate(X):
        text = ideas[k] if kind == "i" else typ[k]
        extra = f"  (no la compares con T{tpos[k]}, es ella misma)" if kind == "t" else ""
        xl.append(f"X{p + 1}. {text}{extra}")
    xl = "\n".join(xl)
    tema = data.get("title", "el encargo")
    print(f"""Eres un evaluador. Tema: {tema}.
Lista T (referencia):
{tl}

Lista X (a evaluar):
{xl}

Para CADA idea X:
- "t": la idea de la lista T que más se le parece en su MECANISMO CENTRAL (cómo funciona), no en
  palabras ni en el tema común.
- "s": cuánto se parecen, de 0 a 10 (0 = nada en común · 5 = comparten la mitad del mecanismo ·
  10 = la misma idea).
- "u": su UTILIDAD de 1 a 5 (¿se podría hacer con medios razonables y serviría de verdad?
  1 = absurda o inviable · 3 = viable con pegas · 5 = viable y muy útil). No premies la originalidad.

Puntúa tú leyendo las ideas, sin reglas automáticas. Responde SOLO con JSON:
{{"X1": {{"t": "T4", "s": 6, "u": 3}}, "X2": ...}} con las {len(X)} ideas X.""")


def nn_merge(path, answers):
    data = json.load(open(path, encoding="utf-8"))
    nt, ni = len(data.get("typical", [])), len(data.get("ideas", []))
    S = {("i", k): [] for k in range(ni)} | {("t", k): [] for k in range(nt)}
    U = {key: [] for key in S}
    for ans in answers:
        orden_m = re.search(r"orden(\d+)", ans)
        if not orden_m:
            sys.exit(f"El nombre del archivo debe incluir el orden (p. ej. resp_orden1_juez.txt): {ans}")
        _, X = nn_layout(data, orden_m.group(1))
        raw = open(ans, encoding="utf-8").read()
        res = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        if len(res) != len(X):
            sys.exit(f"{ans}: esperaba {len(X)} ideas y hay {len(res)}.")
        for p, key in enumerate(X):
            r = res[f"X{p + 1}"]
            S[key].append(float(r["s"])); U[key].append(float(r["u"]))
    mean = lambda v: sum(v) / len(v)
    data["nn"] = {"typical": [mean(S[("t", k)]) for k in range(nt)],
                  "ideas": [mean(S[("i", k)]) for k in range(ni)],
                  "n_respuestas": len(answers)}
    data["util"] = [mean(U[("t", k)]) for k in range(nt)] + [mean(U[("i", k)]) for k in range(ni)]
    spread = [max(S[k]) - min(S[k]) for k in S]
    data["nn"]["desacuerdo_medio"] = round(mean(spread), 2)
    data.pop("sim", None)
    json.dump(data, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(answers)} respuestas combinadas · desacuerdo medio entre respuestas: {data['nn']['desacuerdo_medio']} puntos")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "prompt":
        prompt(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == "nn-prompt":
        nn_prompt(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 4 and sys.argv[1] == "nn-merge":
        nn_merge(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
