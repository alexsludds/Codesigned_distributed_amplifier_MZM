"""cascode size and base damping together: stress dm kick and score"""
from stab import *; from final import asbuilt; D = asbuilt(); ST = dict(FAST, Rcb=2., Lcb=8e-12, Lgnd=5e-12); NS = D["NS"]; up = lambda d: [min(10, a+d) if k < NS and D["nx1"][k] > 8 else a for k, a in enumerate(D["nx2"])]
J = [(d, r, m) for d, r in ((1, 11.), (2, 8.), (2, 11.), (3, 8.)) for m in ("dm", "score")]
def one(j):
    d, r, m = j; E = {**D, "nx2": up(d), "Rbs": r}
    if m == "dm": return "stress "+" ".join("%.3g" % (1e3*x) for x in kick(E, "dm", 1.8e-9, **ST)[0])
    q = score(tran(E, dt=.4e-12)["P"]); return "TD %.2f OMA %.2f, OMA-TD %.2f" % (q["TD"], q["OMA"], q["OMA"]-q["TD"])
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(J, ex.map(one, J)): print("nx2 +%d, Rbs %g |" % j[:2], r, flush=True)
