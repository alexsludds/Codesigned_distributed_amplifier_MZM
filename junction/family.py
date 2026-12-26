"""Proposed junction: two body implants (one B, one P), P+/N+ next to the rib, P++/N++ under the contacts. Tolerances, and the doping family for the link model -> family.json"""
from optj import *; v = json.load(open("res_lat.json"))["v"]
P0_ = dict(EB=40, DB=1.5e12, xB=.14, EP=140, DP=6.5e12, xP=-.05, Dplus=1.7e13, pp=.30, npl=.46)
def rec(p, s=1.): return [("B", p["EB"], p["DB"]*s, -3, p["xB"], "pre"), ("P", p["EP"], p["DP"]*s, p["xP"], 3, "pre"), ("B", 10, p["Dplus"], -3, -p["pp"], "post"), ("P", 30, p["Dplus"], p["npl"], 3, "post"), ("B", 10, 2e15, -3, -.95, "post"), ("P", 30, 2e15, .95, 3, "post")]
def sc(r): return link(r["k"], r["C"]*1e-15, r["Rs"], r["loss"], True)
if __name__ == "__main__":
    a = perf(implants(v, "lat")); print("optimiser result   ", {k: round(q, 2) for k, q in a.items()}, "score %.2f" % sc(a)[0])
    # local search over the rounded recipe, with a stronger P+ as a check
    best = None
    for db in (1.2e12, 1.6e12, 2.2e12, 3e12):
        for dp in (4.5e12, 6.5e12, 9e12):
            for xp in (-.09, -.05, -.01, .03): r = perf(rec({**P0_, "DB": db, "DP": dp, "xP": xp})); s = sc(r)[0]; best = max(best or (-99,), (s, db, dp, xp), key=lambda q: q[0])
    print("rounded recipe", best); B = {**P0_, "DB": best[1], "DP": best[2], "xP": best[3]}; r = perf(rec(B)); print("recipe             ", {k: round(q, 2) for k, q in r.items()}, "score %.2f" % sc(r)[0])
    for n, d in (("P mask +25 nm", dict(xP=B["xP"]+.025)), ("P mask -25 nm", dict(xP=B["xP"]-.025)), ("B mask +25 nm", dict(xB=B["xB"]+.025)), ("B mask -25 nm", dict(xB=B["xB"]-.025)), ("B dose +10 %", dict(DB=B["DB"]*1.1)), ("B dose -10 %", dict(DB=B["DB"]*.9)), ("P dose +10 %", dict(DP=B["DP"]*1.1)), ("P dose -10 %", dict(DP=B["DP"]*.9)), ("P+/N+ x3", dict(Dplus=5e13)), ("P+/N+ x3, 100 nm further out", dict(Dplus=5e13, pp=.40, npl=.56))): r = perf(rec({**B, **d})); print("  %-30s VpiL %.2f loss %.2f C %.0f Rs %.1f score %.2f" % (n, r["VpiL"], r["loss"], r["C"], r["Rs"], sc(r)[0]))
    fam = []
    V = np.array([0, .3, .7, 1.1, 1.5, 2., 2.5, 3., 3.5, 4., 5.])
    for s in (.7, 1., 1.4, 2., 2.8, 4.): R = evaluate(geo(), rec(B, s), Vs=V); fam.append(dict(s=s, V=V.tolist(), phi=(2*np.pi/LAM*1e3*KN*(R["neff"]-R["neff"][0])).tolist(), C=R["C"].tolist(), Rs=(KR*R["Rs"]).tolist(), loss=(KA*R["loss"]).tolist())); print("family x%.1f" % s, "C", R["C"][[0, 4, 7]].round(0), "Rs", (KR*R["Rs"])[[0, 4, 7]].round(1), "loss", R["loss"][[0, 4, 7]].round(1), "VpiL", (R["VpiL"]/KN)[[1, 4, 7]].round(2))
    json.dump(dict(recipe=B, fam=fam), open("family.json", "w"), indent=1)
