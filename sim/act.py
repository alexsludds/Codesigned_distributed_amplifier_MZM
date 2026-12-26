import json, sys, numpy as np, os, model as M
t = sys.argv[1]; p = json.load(open(f"../results/ck_{t}.json"))["p"]; c = f"../data/corr_{t[:-1]}_{t[-1]}.npy"; M.CORR = np.load(c) if os.path.exists(c) else M.CORR
def show(n, q, **k):
    r = M.metrics({**p, **q}, True); print("%-34s TD %.2f OMA %.2f ER %.2f OMA-TD %.2f | vmin %.2f vmax %.2f VTT %.2f S11 %.1f phase pp %.2f loss %.2f boosters %s" % (n, r["TD"], r["OMA"], r["ER"], r["OMA"]-r["TD"], r["vmin"], r["vmax"], r["VTT"], r["S11"], r["phpp"], r["loss"], np.round(r["s"].get("ibpk", []), 2)))
c = p["c"]; show("as is", {})
for a in (.85, .7, .55): show(f"RE x{a} (more gain)", dict(REl=[r*(a if k < p["NS"] else 1) for k, r in enumerate(p["REl"])]))
for c1 in (-.2, -.16, -.12): show(f"c-1 {c1}", dict(c=[c[0], c1, c[2], c[3]]))
show("RE x.7, c-1 -.16", dict(c=[c[0], -.16, c[2], c[3]], REl=[r*(.7 if k < p["NS"] else 1) for k, r in enumerate(p["REl"])]))
show("RE x.7, c-1 -.16, Rh x1.6", dict(Rh=p["Rh"]*1.6, c=[c[0], -.16, c[2], c[3]], REl=[r*(.7 if k < p["NS"] else 1) for k, r in enumerate(p["REl"])]))
show("RE x.7, current x1.3", dict(Itot=.156, c=[c[0], -.18, c[2], c[3]], REl=[r*(.7 if k < p["NS"] else 1) for k, r in enumerate(p["REl"])]))
