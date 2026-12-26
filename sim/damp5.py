"""ablation of the ~100 GHz oscillation: each change alone, stress case, head base damping 4 ohm"""
from stab import *; D = {**json.load(open("../results/D_va0.json")), "Rbs": 4.}; ST = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=5e-12); NS = D["NS"]
V = {"no shared ground L": ({}, dict(Lgnd=0)), "Lgnd 2.5": ({}, dict(Lgnd=2.5e-12)), "Lcb 2": ({}, dict(Lcb=2e-12)), "Rcb 4": ({}, dict(Rcb=4.)), "Rcb 8": ({}, dict(Rcb=8.)), "base tap L half": ({}, dict(LBT=6e-12)), "Rz 40": (dict(Rz=40.), {}), "nx1 max 8": (dict(nx1=[min(8, n) if k < NS else n for k, n in enumerate(D["nx1"])]), {}), "nx2 8": (dict(nx2=[8 if k < NS else n for k, n in enumerate(D["nx2"])]), {}), "riser L 25p": ({}, dict(LRISE=25e-12)), "riser L 8p": ({}, dict(LRISE=8e-12)), "typ corner": ({}, dict(corner="typ", T=60))}
def one(n):
    a, b = V[n]
    try: q, f, v = kick({**D, **a}, "dm", 1.5e-9, **{**ST, **b}); return " ".join("%.3g" % (1e3*x) for x in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return str(e)[-90:]
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(V, ex.map(one, V)): print("%-20s" % j, r, flush=True)
