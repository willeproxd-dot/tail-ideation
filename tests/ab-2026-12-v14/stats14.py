"""Prueba de la regla de utilidad (v1.4). Criterio fijado antes de ver datos:
   (1) utilidad B - A >= -0,2 (media de los dos jueces) y
   (2) casi copias B < A con p < 0,05 en los dos jueces."""
import json, os, random
from statistics import mean
D = os.path.dirname(os.path.abspath(__file__))
TOPICS = list(json.load(open(f"{D}/topics.json")))


def rows(judge):
    out = []
    for t in TOPICS:
        d = json.load(open(f"{D}/{t}.json" if judge == "sonnet" else f"{D}/{t}_haiku.json"))
        nt, sim, util = len(d["typical"]), d["sim"], d["util"]
        for k, i in enumerate(d["ideas"]):
            mx = max(sim[nt + k][j] for j in range(nt))
            out.append(dict(topic=t, g=i["grupo"], maxsim=mx, copia=float(mx >= 7), u=util[nt + k]))
        out.append(dict(topic=t, g="T", u=mean(util[:nt])))
    return out


def perm(rs, key, n=20000, seed=1):
    rs = [r for r in rs if r["g"] in "AB"]
    rng = random.Random(seed)
    diff = lambda x: mean(r[key] for r in x if r["g"] == "B") - mean(r[key] for r in x if r["g"] == "A")
    obs = diff(rs)
    by = {}
    for r in rs:
        by.setdefault(r["topic"], []).append(r)
    hits = 0
    for _ in range(n):
        sh = []
        for grp in by.values():
            lab = [r["g"] for r in grp]; rng.shuffle(lab)
            sh += [dict(r, g=l) for r, l in zip(grp, lab)]
        hits += abs(diff(sh)) >= abs(obs)
    return obs, (hits + 1) / (n + 1)


res = {}
for judge in ["sonnet", "haiku"]:
    rs = rows(judge)
    A = [r for r in rs if r["g"] == "A"]; B = [r for r in rs if r["g"] == "B"]; T = [r for r in rs if r["g"] == "T"]
    res[judge] = dict(
        copias_A=int(sum(r["copia"] for r in A)), copias_B=int(sum(r["copia"] for r in B)),
        u_A=mean(r["u"] for r in A), u_B=mean(r["u"] for r in B), u_T=mean(r["u"] for r in T),
        u4_A=sum(r["u"] >= 4 for r in A), u4_B=sum(r["u"] >= 4 for r in B),
        p_copia=perm(rs, "copia"), p_u=perm(rs, "u"), p_maxsim=perm(rs, "maxsim"))
    r = res[judge]
    print(f"== Juez {judge}")
    print(f"  casi copias: simple {r['copias_A']}/40 · skill v1.4 {r['copias_B']}/40 · p={r['p_copia'][1]:.4f}")
    print(f"  parecido máx (B-A): {r['p_maxsim'][0]:+.2f} p={r['p_maxsim'][1]:.4f}")
    print(f"  utilidad: simple {r['u_A']:.2f} · skill v1.4 {r['u_B']:.2f} · típicas {r['u_T']:.2f} · diferencia {r['p_u'][0]:+.2f} p={r['p_u'][1]:.4f}")
    print(f"  ideas con utilidad >= 4: simple {r['u4_A']}/40 · skill {r['u4_B']}/40")

du = mean(res[j]["p_u"][0] for j in res)
ok1 = du >= -0.2
ok2 = all(res[j]["p_copia"][1] < 0.05 and res[j]["copias_B"] < res[j]["copias_A"] for j in res)
print(f"\nCRITERIO 1 (utilidad B-A >= -0,2): {du:+.2f} -> {'CUMPLE' if ok1 else 'NO CUMPLE'}")
print(f"CRITERIO 2 (menos copias, p<0,05 en ambos jueces): {'CUMPLE' if ok2 else 'NO CUMPLE'}")
print("RESULTADO:", "LA REGLA FUNCIONA" if ok1 and ok2 else "LA REGLA NO SE HA DEMOSTRADO")
json.dump(res, open(f"{D}/stats14_result.json", "w"), indent=1)
