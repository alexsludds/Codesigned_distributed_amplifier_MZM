"""why the receiver returns nothing for uj3, and the stress kick on uj2"""
from stab import *; D3 = json.load(open("../results/D_uj3.json")); D2 = json.load(open("../results/D_uj2.json")); ST = dict(FAST, Rcb=2., Lcb=8e-12, Lgnd=5e-12)
with ThreadPoolExecutor(2) as ex:
    a = ex.submit(lambda: tran(D3, dt=.4e-12)); b = ex.submit(lambda: kick(D2, "dm", 1.8e-9, **ST)); r = a.result(); P = r["P"]; print("P", P.min(), P.max(), "dphi", r["dphi"].min(), r["dphi"].max(), "vj", r["vj"]); print("dt .4", score(P), "fast", rx.rxfast(P)[:2]); print("stress uj2", b.result())
r = tran(D3); print("dt .3", score(r["P"]), score(r["P"], False)); P = r["P"]; print([rx.rxtrue(np.roll(P, k))[:2] for k in (0, 1, -1)])
