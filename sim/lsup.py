"""supply and ground-pin inductance: VCAS, VBB and VTT each behind L, with the on-chip decoupling; kick test"""
from stab import *; D = __import__("final").asbuilt(); X = [(n, l, m, k) for n, k in (("typ", {}), ("fast", FAST)) for l in (30, 100) for m in ("cm", "dm")]
def one(x):
    try: return kick(D, x[2], 2.4e-9, Lsup=x[1]*1e-12, Ctt=1e-12, **x[3])
    except RuntimeError as e: return str(e)[:60]
with ThreadPoolExecutor(5) as ex:
    for (n, l, m, k), r in zip(X, ex.map(one, X)): print(n, "supply L %d pH" % l, m, r if isinstance(r, str) else "ringing mV: %.3f after 0.8 ns, %.4f end (%.0f GHz at %s)" % (1e3*r[0][1], 1e3*r[0][3], r[1], r[2]), flush=True)
