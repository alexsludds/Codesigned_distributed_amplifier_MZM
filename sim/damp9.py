"""common-mode-only damping: resistor in the shared ground return of the two cascode-base capacitors. usage: damp9.py D_TAG"""
from stab import *; D = get(sys.argv[1]); D["Rbs"] = 4.; ST = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=5e-12)
V = [(r, l, m) for l in (5,) for r in (0, 5, 12, 25, 50) for m in ("dm", "cm")]
def one(x):
    r, l, m = x
    try: q, f, v = kick(D, m, 1.4e-9, **{**ST, "Rgc": r+1e-3, "Lgnd": l*1e-12}); return " ".join("%.3g" % (1e3*x) for x in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return "FAIL "+str(e)[-90:]
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(V, ex.map(one, V)): print("Rgc %g Lgnd %g %s |" % j, r, flush=True)
