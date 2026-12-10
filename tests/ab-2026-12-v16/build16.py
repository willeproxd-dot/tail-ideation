"""Mismas 30 típicas y mismas ideas A y B15 de la prueba v1.5, más 5 de la skill v1.6 (B16)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(D, "..", "ab-2026-12-v15")
topics = json.load(open(f"{D}/topics.json"))
for t in topics:
    old = json.load(open(f"{OLD}/{t}.json"))
    ideas = [i for i in old["ideas"] if i["grupo"] in ("A", "B15")]
    b16 = []
    for line in open(f"{D}/gen/{t}_B16.txt", encoding="utf-8"):
        line = line.strip().lstrip("-•*0123456789. ").strip()
        if ":" in line:
            a, b = line.split(":", 1)
            b16.append(dict(name=a.strip().strip("*"), desc=b.strip(), grupo="B16"))
    assert len(b16) == 5, (t, len(b16))
    json.dump(dict(title=old["title"], typical=old["typical"], ideas=ideas + b16),
              open(f"{D}/{t}.json", "w"), ensure_ascii=False, indent=1)
print("ok")
