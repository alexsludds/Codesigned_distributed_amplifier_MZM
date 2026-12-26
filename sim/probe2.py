"""What the line-sensing cells do: response and drive along the junction with their transconductance on / off."""
import json, sys, copy, numpy as np, model as M
def drv(s, fr):
    i = np.argmin(abs(M.F-fr*1e9)); NS = s["NS"]; v = abs((s["Vj"][i]*np.array([c[1][i] for c in s["c"][:NS]])*s["vb"][:, i]).sum(1)); return v
for t in sys.argv[1:]:
    p = json.load(open(f"../results/ck_{t}.json"))["p"]; ce = M.cells
    for on in (1, 0):
        def cells(q):
            m, c = ce(q); return m, [(a, b*(1 if k < q.get("NS", 99) else on), d, e) for k, (a, b, d, e) in enumerate(c)]
        M.cells = cells; r = M.metrics(p, True); e = r["eo"]; g = lambda f: e[np.argmin(abs(M.F-f*1e9))]; s = r["s"]; v = drv(s, 52.5); v5 = drv(s, 5); k0 = int(p["xj"]/80)
        u = v[k0:]; u5 = v5[k0:]; n = len(u); q = [0, n//4, n//2, 3*n//4, n-1]; print(t, "CTLEs on " if on else "CTLEs off", "TD %.2f OMA %.2f OMA-TD %.2f ER %.1f L %.0f" % (r["TD"], r["OMA"], r["OMA"]-r["TD"], r["ER"], r["L"]), "E/O 13/26/40/53: %.1f %.1f %.1f %.1f" % tuple(map(g, (13, 26, 40, 53))), "| 53 GHz drive along junction dB", (20*np.log10(u[q]/u[0])).round(1), "| peak use of bias", np.round(s.get("ibpk", []), 2), "wind %.2f" % s["wind"])
    M.cells = ce
