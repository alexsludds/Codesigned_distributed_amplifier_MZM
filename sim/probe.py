import json, sys, copy, numpy as np, model as M
q = json.load(open(f"../results/ck_{sys.argv[1]}.json")); p = q["p"]; NB = int(sys.argv[2]); NH = p["N"]-NB
def rep(n, p):
    r = M.metrics(p, True); e = r["eo"]; g = lambda f: e[np.argmin(abs(M.F-f*1e9))]; print("%-40s TD %.2f OMA %.2f ER %.1f OMA-TD %.2f loss %.2f VTT %.2f | E/O 13/26/40/53 GHz: %.1f %.1f %.1f %.1f dB" % (n, r["TD"], r["OMA"], r["ER"], r["OMA"]-r["TD"], r["loss"], r["VTT"], g(13), g(26), g(40), g(53))); return r
r = rep(sys.argv[1], p); s = r["s"]
if NB:
    T = s["Tph"]*s["vb"]; h, b = T[:NH].sum(0), T[NH:].sum(0)
    for f in (5, 26.5, 40, 52.5): i = np.argmin(abs(M.F-f*1e9)); print("  %4.0f GHz: boosters / head group %.1f dB at %.0f deg; each booster dB re head" % (f, 20*np.log10(abs(b[i]/h[i])), np.degrees(np.angle(b[i]/h[i]))), (20*np.log10(abs(T[NH:, i]/h[i]))).round(1), np.degrees(np.angle(T[NH:, i]/h[i])).round())
    keep = M.PL; M.PL = M.BL; rep("  EIC metal cleared above the rails", p); M.PL = keep
    cp = M.CPADE, M.CPADP, M.CWO; M.CPADE = M.CPADP = M.CWO = 1e-16; rep("  no pad / wiring capacitance", p); M.CPADE, M.CPADP, M.CWO = cp
