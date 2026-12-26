"""What limits the end-fed design? Remove one loss at a time; no re-tuning except the Tx taps' effect is left in, so these are upper-level sensitivities. Also: where the phase comes from."""
import json, copy, numpy as np, model as M
p = json.load(open("../results/opt_g0.json"))["p"]; T0 = copy.deepcopy((M.PL, M.BL)); R0 = M.RSJ
def lossless(on):
    for a, b in zip((M.PL, M.BL), T0):
        for q, z in zip(a, b): q["Rdc"], q["R30"] = (z["Rdc"]*1e-3, z["R30"]*1e-3) if on else (z["Rdc"], z["R30"])
def show(n, q):
    r = M.metrics(q, True); e = r["eo"]; g = lambda f: e[np.argmin(abs(M.F-f*1e9))]; print("%-34s TD %.2f OMA %.2f  OMA-TD %.2f | E/O at 26/53/70 GHz %.1f %.1f %.1f dB, junction+guide loss %.2f dB" % (n, r["TD"], r["OMA"], r["OMA"]-r["TD"], g(26), g(53), g(70), r["loss"]))
show("end-fed, as designed", p); lossless(True); show("  no conductor loss", p); lossless(False); M.RSJ = R0*.02; show("  no junction series resistance", p); M.RSJ = R0
s = M.solve(p); V = np.abs(np.einsum("mfk,kf->mf", s["Vj"].transpose(1, 0, 2), np.array([c[1] for c in s["c"]])*s["vb"])) ; n = V.shape[0]; act = slice(n-int(p["Ltail"]/75), n); 
for f in (5, 26.5, 53): i = np.argmin(abs(M.F-f*1e9)); v = V[act, i]; print(f, "GHz junction drive along the tail (start, middle, end), dB re start:", (20*np.log10(v[[0, len(v)//4, len(v)//2, 3*len(v)//4, -1]]/v[0])).round(1))
