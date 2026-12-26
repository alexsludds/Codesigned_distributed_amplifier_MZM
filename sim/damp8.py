"""ablation on the 8-cell design, stress case and nominal parasitics; usage: damp8.py D_TAG"""
from stab import *; D = get(sys.argv[1]); D["Rbs"] = 4.; NS = D["NS"]; ST = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=5e-12); cap = lambda k, n: [min(n, v) if i < NS else v for i, v in enumerate(D[k])]
V = {"fast, nominal L": ({}, None), "stress": ({}, {}), "Lgnd 0": ({}, dict(Lgnd=0)), "Lgnd 2.5": ({}, dict(Lgnd=2.5e-12)), "Lgnd 0, Lcb 2.8": ({}, dict(Lgnd=0, Lcb=2.8e-12, Rcb=.6)), "LBT 6": ({}, dict(LBT=6e-12)), "nx2=nx1": (dict(nx2=[a if i < NS else b for i, (a, b) in enumerate(zip(D["nx1"], D["nx2"]))]), {}), "Rcb 3": ({}, dict(Rcb=3.)), "Cz=0": (dict(Cz=[1e-17 if i < NS else c for i, c in enumerate(D["Cz"])]), {}), "Lgnd 2.5, LBT 6, Rbs 7": (dict(Rbs=7.), dict(Lgnd=2.5e-12, LBT=6e-12)), "typ, stress L": ({}, dict(corner="typ", T=60, VCAS=2.35, VBB=1.6, k_i=1., k_r=1., k_c=1.)), "Rbs 14": (dict(Rbs=14.), {})}
def one(n):
    a, b = V[n]
    try: q, f, v = kick({**D, **a}, "dm", 1.3e-9, **(FAST if b is None else {**ST, **b})); return " ".join("%.3g" % (1e3*x) for x in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return str(e)[-90:]
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(V, ex.map(one, V)): print("%-24s" % j, r, flush=True)
