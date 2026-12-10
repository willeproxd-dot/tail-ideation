"""Monta un ideas.json por tema: 30 típicas (3 modelos) + 15 ideas (A, B14, B15)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
topics = json.load(open(f"{D}/topics.json"))


def parse(p, n):
    out = []
    for line in open(p, encoding="utf-8"):
        line = line.strip().lstrip("-•*0123456789. ").strip()
        if ":" in line:
            a, b = line.split(":", 1)
            out.append((a.strip().strip("*"), b.strip()))
    assert len(out) == n, (p, len(out))
    return out


for t, tema in topics.items():
    typ = []
    for m in ("haiku", "sonnet", "opus"):
        typ += [f"{a}: {b}" for a, b in parse(f"{D}/gen/{t}_typ_{m}.txt", 10)]
    ideas = []
    for g in ("A", "B14", "B15"):
        ideas += [dict(name=a, desc=b, grupo=g) for a, b in parse(f"{D}/gen/{t}_{g}.txt", 5)]
    json.dump(dict(title=tema, typical=typ, ideas=ideas), open(f"{D}/{t}.json", "w"), ensure_ascii=False, indent=1)
print("ok", len(topics))
