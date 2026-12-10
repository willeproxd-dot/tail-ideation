"""Monta un JSON por tema: mismas 10 típicas y mismas 5 ideas del prompt simple (A) que en v1.3, más 5 de la skill v1.4 (B)."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(D, "..", "ab-2026-12")
topics = json.load(open(f"{D}/topics.json"))
for k in topics:
    old = json.load(open(f"{OLD}/{k}.json"))
    A = [dict(name=i["name"], desc=i["desc"], grupo="A") for i in old["ideas"] if i["grupo"] == "A"]
    B = []
    for line in open(f"{D}/gen/{k}_B.txt", encoding="utf-8"):
        line = line.strip().lstrip("-•* ").strip()
        if ":" in line:
            n, d = line.split(":", 1)
            B.append(dict(name=n.strip(), desc=d.strip(), grupo="B"))
    assert len(A) == 5 and len(B) == 5, (k, len(A), len(B))
    assert len({i["name"] for i in A + B}) == 10, k
    data = dict(title=topics[k], typical=old["typical"], ideas=A + B)
    json.dump(data, open(f"{D}/{k}.json", "w"), ensure_ascii=False, indent=1)
    json.dump(data, open(f"{D}/{k}_haiku.json", "w"), ensure_ascii=False, indent=1)
print("ok")
