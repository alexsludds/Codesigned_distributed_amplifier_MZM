"""stability margin of the head cells: base-loop inductances (Lcb, Lgnd, Lcbk) scaled by a from the pessimistic extraction case until the kick no longer decays. usage: margin.py D_TAG"""
from stab import *; D = get(sys.argv[1]); NS = D["NS"]; BASE = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=2.5e-12, LBT=8e-12)
V = {"fast": (4., 0, {}), "typ": (4., 0, dict(corner="typ", T=60, VCAS=2.35, VBB=1.6, k_i=1., k_r=1., k_c=1.))}; A = (1., 1.3, 1.6, 2., 2.5)
def one(x):
    n, a = x; rb, dn, b = V[n]; E = {**D, "Rbs": rb, "nx2": [v+dn if i < NS else v for i, v in enumerate(D["nx2"])]}; k = {**BASE, **b}; k.update({q: k[q]*a for q in ("Lcb", "Lgnd", "Lcbk")})
    try: q, f, v = kick(E, "cm", 1.4e-9, **k); return "%.3g mV %s" % (1e3*q[3], "ok" if q[3] < 1e-5 else "OSC %.0f GHz" % f)
    except Exception as e: return "FAIL "+str(e)[-60:]
X = [(n, a) for n in V for a in A]
with ThreadPoolExecutor(6) as ex:
    for (n, a), r in zip(X, ex.map(one, X)): print("%-18s x%.1f %s" % (n, a, r), flush=True)
