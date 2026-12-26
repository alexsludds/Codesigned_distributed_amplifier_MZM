"""combined fix of the ~100 GHz oscillation in the stress case: 8 head cells of <= 8 fingers, separate ground ties of the two base capacitors, short base tap"""
from stab import *
D0 = get(sys.argv[1]); ST = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=5e-12)
V = {(rb, lg, lt): ({"Rbs": rb}, dict(Lgnd=lg*1e-12, LBT=lt*1e-12)) for rb, lg, lt in ((0., 2.5, 7), (4., 2.5, 7), (4., 5, 7), (4., 2.5, 12.4), (4., 5, 12.4), (7., 5, 12.4))}
X = [(n, m) for n in V for m in ("dm", "alt")]
def one(x):
    a, b = V[x[0]]
    try: q, f, v = kick({**D0, **a}, x[1], 1.8e-9, **{**ST, **b}); return " ".join("%.3g" % (1e3*y) for y in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return str(e)[-90:]
with ThreadPoolExecutor(3) as ex:
    for j, r in zip(X, ex.map(one, X)): print("Rbs %g Lgnd %g LBT %g %s" % (*j[0], j[1]), "|", r, flush=True)
