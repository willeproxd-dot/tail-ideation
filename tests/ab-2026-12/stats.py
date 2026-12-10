"""Análisis A/B v1.3: parecido (2 jueces), utilidad y tests de permutación estratificados por tema."""
import json, os, random, re, sys
from statistics import mean
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import bell_curve as bc

TOPICS = ["ascensor", "panaderia", "despertador", "biblioteca", "finexamenes", "paraguas", "herramientas", "podcast"]
D = os.path.dirname(os.path.abspath(__file__))


def load_sim(topic, judge):
    path = f"{D}/{topic}.json" if judge == "sonnet" else f"{D}/{topic}_haiku.json"
    return json.load(open(path))


def per_idea(topic, judge):
    d = load_sim(topic, judge)
    nt, sim = len(d["typical"]), d["sim"]
    out = []
    for k, i in enumerate(d["ideas"]):
        mx = max(sim[nt + k][t] for t in range(nt))
        out.append({"topic": topic, "g": i["grupo"], "name": i["name"], "maxsim": mx})
    d["method"] = "juez"
    for i in d["ideas"]:
        i["_p"] = 0.5
    zs, _, _, _ = bc.measured_z(d["typical"], d["ideas"], d)
    for o, z in zip(out, zs):
        o["z"] = z
    return out


def utility(topic):
    u = json.load(open(f"{D}/util_{topic}.json"))
    return u  # {name: score}


def perm_test(rows, key, n=20000, seed=1):
    """Diferencia de medias B - A, permutando etiquetas dentro de cada tema."""
    rng = random.Random(seed)
    def diff(rs):
        a = [r[key] for r in rs if r["g"] == "A"]; b = [r[key] for r in rs if r["g"] == "B"]
        return mean(b) - mean(a)
    obs = diff(rows)
    by_t = {}
    for r in rows:
        by_t.setdefault(r["topic"], []).append(r)
    hits = 0
    for _ in range(n):
        shuffled = []
        for rs in by_t.values():
            labels = [r["g"] for r in rs]; rng.shuffle(labels)
            shuffled += [dict(r, g=l) for r, l in zip(rs, labels)]
        if abs(diff(shuffled)) >= abs(obs):
            hits += 1
    return obs, (hits + 1) / (n + 1)


def spearman(x, y):
    def rank(v):
        order = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = rank(x), rank(y); mx, my = mean(rx), mean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den


report = {}
for judge in ["sonnet", "haiku"]:
    rows = [r for t in TOPICS for r in per_idea(t, judge)]
    for r in rows:
        r["copia"] = 1.0 if r["maxsim"] >= 7 else 0.0
    res = {}
    for g in "AB":
        rs = [r for r in rows if r["g"] == g]
        res[g] = dict(copias=int(sum(r["copia"] for r in rs)), n=len(rs), cola=sum(r["z"] >= bc.Z_TAIL for r in rs),
                      z=mean(r["z"] for r in rs), maxsim=mean(r["maxsim"] for r in rs))
    res["p_maxsim"] = perm_test(rows, "maxsim")
    res["p_copia"] = perm_test(rows, "copia")
    res["p_z"] = perm_test(rows, "z")
    res["temas_mejor"] = sum(
        mean(r["maxsim"] for r in rows if r["topic"] == t and r["g"] == "B") <
        mean(r["maxsim"] for r in rows if r["topic"] == t and r["g"] == "A") for t in TOPICS)
    report[judge] = res
    report[f"rows_{judge}"] = rows

# acuerdo entre jueces (todos los pares de todas las matrices)
xs, ys = [], []
for t in TOPICS:
    a, b = load_sim(t, "sonnet")["sim"], load_sim(t, "haiku")["sim"]
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            xs.append(a[i][j]); ys.append(b[i][j])
report["acuerdo_spearman"] = spearman(xs, ys)

# utilidad
urows = []
for t in TOPICS:
    u = utility(t)
    d = json.load(open(f"{D}/{t}.json"))
    for i in d["ideas"]:
        urows.append({"topic": t, "g": i["grupo"], "u": float(u[i["name"]])})
report["util"] = {g: mean(r["u"] for r in urows if r["g"] == g) for g in "AB"}
report["p_util"] = perm_test(urows, "u")

for judge in ["sonnet", "haiku"]:
    r = report[judge]
    print(f"== Juez {judge}")
    for g, name in (("A", "simple"), ("B", "skill")):
        x = r[g]
        print(f"  {name:6} casi copias {x['copias']}/{x['n']} · cola {x['cola']}/{x['n']} · z medio {x['z']:+.2f} · parecido máx medio {x['maxsim']:.2f}/10")
    print(f"  diferencia parecido máx (B-A) {r['p_maxsim'][0]:+.2f}  p={r['p_maxsim'][1]:.4f}")
    print(f"  diferencia tasa de copias (B-A) {r['p_copia'][0]:+.2f}  p={r['p_copia'][1]:.4f}")
    print(f"  diferencia z (B-A) {r['p_z'][0]:+.2f}  p={r['p_z'][1]:.4f}")
    print(f"  temas donde la skill se parece menos a lo típico: {r['temas_mejor']}/{len(TOPICS)}")
print(f"Acuerdo entre jueces (Spearman sobre todos los pares): {report['acuerdo_spearman']:.2f}")
print(f"Utilidad media (1-5): simple {report['util']['A']:.2f} · skill {report['util']['B']:.2f} · diferencia {report['p_util'][0]:+.2f} p={report['p_util'][1]:.4f}")
json.dump({k: v for k, v in report.items() if not k.startswith("rows_")}, open(f"{D}/stats_result.json", "w"), indent=1, default=str)
