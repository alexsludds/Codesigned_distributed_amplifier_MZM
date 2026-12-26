from stab import *; from final import asbuilt; D = asbuilt(); S = dict(FAST, Lcb=8e-12, Lgnd=5e-12)
X = [(f"fast {n}, Rbs {b}", dict(Rbs=b), dict(FAST, **k)) for b in (4, 7, 10) for n, k in (("Rcb 3", dict(Rcb=3.)), ("Rcb 3, 8 pH, gnd 5 pH", dict(Rcb=3., Lcb=8e-12, Lgnd=5e-12)))]+[(f"typ Rbs {b}", dict(Rbs=b), dict(Rcb=1.)) for b in (4, 7, 10)]
def f(x):
    k = {a: v for a, v in x[2].items() if a in ("Rcb",)}; return [kick({**D, **x[1]}, m, 2.5e-9, **x[2]) for m in ("cm", "dm")], (score(tran({**D, **x[1]}, **k)["P"]) if k else None)
with ThreadPoolExecutor(6) as ex:
    for x, (r, s) in zip(X, ex.map(f, X)): print(x[0], " ".join("| %s 1ns %.3f end %.4f mV %.0f GHz" % (m, q[0][1]*1e3, q[0][3]*1e3, q[1]) for m, q in zip(("cm", "dm"), r)), {k: round(v, 2) for k, v in s.items()} if s else "", flush=True)
