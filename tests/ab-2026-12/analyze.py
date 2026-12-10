import json, sys
from statistics import mean
sys.path.insert(0, "scripts")
import bell_curve as bc

rows = []
for topic in ["ascensor", "panaderia", "despertador"]:
    d = json.load(open(f"tests/ab-2026-12/{topic}.json"))
    for i in d["ideas"]:
        i["_p"] = 0.5
    nt = len(d["typical"])
    out = {}
    for method in ["juez", "palabras"]:
        d["method"] = method
        zs, _, used = bc.measured_z(d["typical"], d["ideas"], d)
        assert used == method, (topic, used)
        for g in "AB":
            zg = [z for z, i in zip(zs, d["ideas"]) if i["grupo"] == g]
            out[(method, g)] = (mean(zg), sum(z >= bc.Z_TAIL for z in zg))
    # diversidad interna (juez): similitud media entre las 5 ideas del grupo
    sim = d["sim"]
    for g in "AB":
        idx = [nt + k for k, i in enumerate(d["ideas"]) if i["grupo"] == g]
        pairs = [sim[a][b] for x, a in enumerate(idx) for b in idx[x + 1:]]
        out[("intra", g)] = mean(pairs)
        # cuantas ideas casi copian una tipica (juez >= 7/10)
        out[("copia", g)] = sum(max(sim[a][t] for t in range(nt)) >= 7 for a in idx)
    rows.append((topic, out))

print(f"{'tema':12} {'grupo':5} {'z juez':>7} {'cola juez':>9} {'z palabras':>10} {'cola pal':>8} {'parecido interno':>16} {'casi copia típica':>17}")
for topic, o in rows:
    for g, name in (("A", "simple"), ("B", "skill")):
        print(f"{topic:12} {name:6} {o[('juez',g)][0]:7.2f} {o[('juez',g)][1]:>5}/5 {o[('palabras',g)][0]:10.2f} {o[('palabras',g)][1]:>5}/5 {o[('intra',g)]:16.2f} {o[('copia',g)]:>14}/5")
for g, name in (("A", "simple"), ("B", "skill")):
    print(f"TOTAL {name:6} z juez {mean(o[('juez',g)][0] for _,o in rows):.2f} · cola {sum(o[('juez',g)][1] for _,o in rows)}/15 · "
          f"z palabras {mean(o[('palabras',g)][0] for _,o in rows):.2f} · cola {sum(o[('palabras',g)][1] for _,o in rows)}/15 · "
          f"casi copias {sum(o[('copia',g)] for _,o in rows)}/15")
