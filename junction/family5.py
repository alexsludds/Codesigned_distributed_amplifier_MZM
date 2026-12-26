"""Version 5 junction: round the optimiser's recipe, check tolerances, write the dose family for the link model -> family5.json   family5.py r3_FILE.json"""
import sys, json, os; d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "r3_final.json")); os.environ["W"], os.environ["HS"] = str(d["W"]), str(d["HS"])
from optj3 import *; from concurrent.futures import ThreadPoolExecutor
def r5(x): return round(round(x/.005)*.005, 3)
def rnd(v):
    q = {k: (round(x) if k[0] == "E" else float("%.2g" % x) if k[0] == "D" else r5(x)) for k, x in v.items()}; q["d1"], q["d2"] = round(v["d1"], 2), round(v["d2"], 1); q["h1"] = round(v["h1"], 2)
    for a in "BP":
        if v["D"+a+"2"] < .1*v["D"+a]: q["D"+a+"2"] = 1e9          # negligible second implant: left out
    return q
if __name__ == "__main__":
    v = rnd(d["v"]); r = perf5(v, fine=True); print("optimiser", {k: round(float(x), 3) for k, x in d["perf"].items()}, "link %.3f" % lk(perf5(d["v"], fine=True))); print("rounded  ", {k: round(float(x), 3) for k, x in r.items()}, "link %.3f fill %.2f" % link5(r, True)); print(v)
    T = {"both masks closer 25 nm": dict(xB=.025, xP=-.025), "both masks apart 25 nm": dict(xB=-.025, xP=.025), "both masks right 25 nm": dict(xB=.025, xP=.025), "both masks left 25 nm": dict(xB=-.025, xP=-.025)}
    for n, t in T.items(): r = perf5({**v, **{k: v[k]+x for k, x in t.items()}}); print("  %-26s VpiL %.2f loss %.2f C %.0f Rs %.1f cut %.2f link %.2f" % (n, r["VpiL"], r["loss"], r["C"], r["Rs"], r["cut"], lk(r)))
    for n, t in {"more diffusion (25 nm)": dict(d=.025), "body dose +10 %": dict(s=1.1), "body dose -10 %": dict(s=.9)}.items(): r = perf5(v, **t); print("  %-26s VpiL %.2f loss %.2f C %.0f Rs %.1f cut %.2f link %.2f" % (n, r["VpiL"], r["loss"], r["C"], r["Rs"], r["cut"], lk(r)))
    V = np.array([0, .3, .7, 1.1, 1.5, 2., 2.5, 3., 3.5, 4., 5.]); fam = []
    for s in (.7, .85, 1., 1.2, 1.4, 1.7, 2.): R = evaluate(geo2(v), imp2(v, s), Vs=V); q = np.minimum(1, R["Cy"]/R["C"]); q[0] = q[1]; dn = np.diff(R["neff"])*(q[1:]+q[:-1])/2; fam.append(dict(s=s, V=V.tolist(), phi=(2*np.pi/LAM*1e3*KN*np.r_[0, np.cumsum(dn)]).tolist(), C=R["Cy"].tolist(), Rs=(KR*R["Rs"]).tolist(), loss=(KA*R["loss"]).tolist())); print("dose x%.2f" % s, "C", R["Cy"][[0, 4, 7]].round(), "Rs", (KR*R["Rs"])[[0, 4, 7]].round(1), "loss", R["loss"][[0, 4, 7]].round(2), "connected", q[[4, 7, 9]].round(2))
    json.dump(dict(recipe={k: v[k] for k in ("EB", "DB", "EB2", "DB2", "EP", "DP", "EP2", "DP2", "xB", "xP", "DpB", "pp", "DpP", "npl", "xc")} | dict(W=d["W"], hs=d["HS"], d1=v["d1"], h1=v["h1"], d2=v["d2"]), fam=fam), open(H+"/family5.json", "w"), indent=1)
