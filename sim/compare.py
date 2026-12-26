"""Collect the architecture comparison (fast model, full receiver) -> results/compare.json"""
import json, numpy as np, model as M
o = {}
for t in ("h7", "h10n", "hp10", "d7", "h18", "h18b", "hp18"):
    q = json.load(open(f"../results/ck_{t}.json")); r = M.metrics(q["p"], True); e = r["eo"]; i = (M.F <= 80e9); o[t] = dict(cost=q["cost"], f=(M.F[i]/1e9).tolist(), eo=e[i].round(2).tolist(), **{k: round(float(r[k]), 2) for k in ("TD", "OMA", "ER", "S11", "PW", "L", "loss", "vmin")}); print(t, {k: v for k, v in o[t].items() if k not in ("f", "eo")}, "OMA-TD %.2f" % (r["OMA"]-r["TD"]), "ripple 5-53 GHz %.1f dB" % np.ptp(e[(M.F > 4e9) & (M.F < 53.2e9)]))
json.dump(o, open("../results/compare.json", "w"))
