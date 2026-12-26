"""one- or two-sided cascode-base capacitor with 8 small head cells: stability margin (stress inductances scaled) and link quality"""
from stab import *
D0 = get(sys.argv[1]); two = dict(Rcb=1.1, Lcb=4.5e-12, Lgnd=5e-12); one = dict(Rcb=2., Lcb=8e-12, Lgnd=5e-12, Ccb=.9e-12); bk = dict(Lcbk=8e-12, Rcbk=2.)
sc = lambda d, a: {**d, "Lcb": d["Lcb"]*a, "Lgnd": d["Lgnd"]*a}
V = [(n, rb, a, m, {"Rbs": rb}, {**FAST, **bk, **sc(d, a)}) for n, d in (("two", two), ("one", one)) for rb in (4., 7.) for a in (1., 1.5) for m in ("dm", "alt")]
def one_(x):
    try: q, f, v = kick({**D0, **x[4]}, x[3], 1.8e-9, **x[5]); return " ".join("%.3g" % (1e3*y) for y in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return str(e)[-90:]
def tr(x):
    n, rb, k = x; D = {**D0, "Rbs": rb}
    s = score(tran(D, **k)["P"], False); _, _, s11, _, _ = ac(D, n=80, **k); return "%s Rbs %g TD %.2f OMA %.2f diff %.2f S11 %.1f" % (n, rb, s["TD"], s["OMA"], s["OMA"]-s["TD"], 20*np.log10(abs(s11[:27]).max()))
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(V, ex.map(one_, V)): print("%s Rbs %g stress x%g %s" % j[:4], "|", r, flush=True)
    for r in ex.map(tr, [("two", 4., {}), ("one", 4., dict(Lcb=5e-12, Rcb=1., Ccb=.9e-12)), ("two", 7., {}), ("one", 7., dict(Lcb=5e-12, Rcb=1., Ccb=.9e-12))]): print(r, flush=True)
