"""Análisis preregistrado (ver PREREG.md)."""
import json, os, re, sys
from statistics import mean
from scipy.stats import wilcoxon, spearmanr
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "..", "..", "scripts"))

import judge as J

topics = json.load(open(f"{D}/topics.json"))
MODELS, ORDERS, G = ("haiku", "sonnet"), ("1",), ("A", "B14", "B15")
per = {}        # (t, model, order) -> {("i",k): (s,u)}
for t in topics:
    data = json.load(open(f"{D}/{t}.json"))
    for m in MODELS:
        for o in ORDERS:
            _, X = J.nn_layout(data, o)
            raw = open(f"{D}/judge/{t}_resp_orden{o}_{m}.txt", encoding="utf-8").read()
            res = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
            per[(t, m, o)] = {key: (float(res[f"X{p+1}"]["s"]), float(res[f"X{p+1}"]["u"])) for p, key in enumerate(X)}

S, U = {g: [] for g in G}, {g: [] for g in G}
UT = []
for t in topics:
    data = json.load(open(f"{D}/{t}.json"))
    ni, nt = len(data["ideas"]), len(data["typical"])
    for g in G:
        idx = [k for k, i in enumerate(data["ideas"]) if i["grupo"] == g]
        S[g].append(mean(per[(t, m, o)][("i", k)][0] for k in idx for m in MODELS for o in ORDERS))
        U[g].append(mean(per[(t, m, o)][("i", k)][1] for k in idx for m in MODELS for o in ORDERS))
    UT.append(mean(per[(t, m, o)][("t", k)][1] for k in range(nt) for m in MODELS for o in ORDERS))

def cmp(a, b, M, name):
    d = [x - y for x, y in zip(M[a], M[b])]
    w = wilcoxon(M[a], M[b])
    better = sum(x < 0 for x in d) if name == "parecido" else sum(x > 0 for x in d)
    return mean(d), w.pvalue, better

print("Medias por grupo (20 temas):")
for g in G:
    print(f"  {g:4} parecido {mean(S[g]):.2f}/10 · utilidad {mean(U[g]):.2f}/5")
print(f"  típicas: utilidad {mean(UT):.2f}/5")
out = {}
for a, b in (("B15", "A"), ("B14", "A"), ("B15", "B14")):
    ds, ps, ns = cmp(a, b, S, "parecido"); du, pu, nu = cmp(a, b, U, "utilidad")
    out[f"{a}-{b}"] = dict(d_parecido=ds, p_parecido=ps, temas_menos_parecido=ns, d_util=du, p_util=pu)
    print(f"{a} vs {b}: parecido {ds:+.2f} (p={ps:.4f}, menos parecido en {ns}/20 temas) · utilidad {du:+.2f} (p={pu:.4f})")

# fiabilidad
def vec(m=None, o=None):
    v = []
    for t in topics:
        data = json.load(open(f"{D}/{t}.json"))
        for k in range(len(data["ideas"])):
            ms = [m] if m else MODELS; os_ = [o] if o else ORDERS
            v.append(mean(per[(t, mm, oo)][("i", k)][0] for mm in ms for oo in os_))
    return v
pairs = [(a, b) for i, a in enumerate(MODELS) for b in MODELS[i + 1:]]
rj = {f"{a}-{b}": spearmanr(vec(m=a), vec(m=b)).statistic for a, b in pairs}
ro = spearmanr(vec(o="1"), vec(o="2")).statistic if len(ORDERS) > 1 else float("nan")
print("Acuerdo entre jueces (Spearman, parecido por idea):", {k: round(v, 2) for k, v in rj.items()})
print(f"Acuerdo entre órdenes: {ro:.2f}")
# robustez: conclusión por juez
for m in MODELS:
    sm = {g: [] for g in G}
    for t in topics:
        data = json.load(open(f"{D}/{t}.json"))
        for g in G:
            idx = [k for k, i in enumerate(data["ideas"]) if i["grupo"] == g]
            sm[g].append(mean(per[(t, m, o)][("i", k)][0] for k in idx for o in ORDERS))
    print(f"  solo juez {m}: B15-A parecido {mean(sm['B15'])-mean(sm['A']):+.2f} p={wilcoxon(sm['B15'], sm['A']).pvalue:.4f}")

c1 = out["B15-A"]["d_parecido"] < 0 and out["B15-A"]["p_parecido"] < 0.05
c2 = out["B15-A"]["d_util"] >= -0.2
print(f"\nCRITERIO 1 (B15 menos parecido que A, p<0,05): {'CUMPLE' if c1 else 'NO CUMPLE'}")
print(f"CRITERIO 2 (utilidad B15-A >= -0,2): {out['B15-A']['d_util']:+.2f} -> {'CUMPLE' if c2 else 'NO CUMPLE'}")
print("RESULTADO:", "v1.5 FUNCIONA" if c1 and c2 else "v1.5 NO DEMOSTRADA")
json.dump(dict(medias={g: dict(parecido=mean(S[g]), util=mean(U[g])) for g in G}, comparaciones=out,
               acuerdo_jueces=rj, acuerdo_ordenes=ro, util_tipicas=mean(UT), criterio1=c1, criterio2=c2),
          open(f"{D}/stats15_result.json", "w"), indent=1, default=lambda o: bool(o) if hasattr(o, "__bool__") else str(o))
