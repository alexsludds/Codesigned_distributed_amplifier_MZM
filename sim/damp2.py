"""which knob removes the 84 GHz oscillation of the stress case at least cost (dm kick, 1.6 ns)"""
from stab import *; from final import asbuilt; D = asbuilt(); ST = dict(FAST, Rcb=2., Lcb=8e-12, Lgnd=5e-12); NS = D["NS"]
n2 = lambda v: [min(a, v) if k < NS else a for k, a in enumerate(D["nx2"])]; n2u = [8 if k < NS and a == 7 else a for k, a in enumerate(D["nx2"])]
V = {"Rbs 4 ground 2.5 pH": (dict(), dict(Lgnd=2.5e-12)), "Rbs 4 base loop 6 pH": (dict(), dict(Lcb=6e-12)), "Rbs 8 nx2 6": (dict(Rbs=8., nx2=n2(6)), {}), "Rbs 8 nx2 5": (dict(Rbs=8., nx2=n2(5)), {}), "Rbs 8 nx2 8": (dict(Rbs=8., nx2=n2u), {}), "Rbs 14": (dict(Rbs=14.), {}), "Rbs 8 Rcb 4": (dict(Rbs=8.), dict(Rcb=4.)), "Rbs 8 Rcb 1": (dict(Rbs=8.), dict(Rcb=1.))}
def one(n):
    a, b = V[n]; q = kick({**D, **a}, "dm", 1.8e-9, **{**ST, **b})[0]; return " ".join("%.3g" % (1e3*x) for x in q)
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(V, ex.map(one, V)): print(j, "|", r, flush=True)
