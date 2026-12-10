#!/usr/bin/env python3
"""Juez ciego: similitud por SIGNIFICADO sin embeddings.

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


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "prompt":
        prompt(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "merge":
        merge(sys.argv[2], sys.argv[3])
    else:
        sys.exit(__doc__)
