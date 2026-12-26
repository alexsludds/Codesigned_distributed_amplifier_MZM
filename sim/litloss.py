"""Silicon link with literature-like junctions: fixed version 5 driver chip, junction phase efficiency scaled by K, modulated length and main taps re-optimised. Loss does not change the electrical result, so it is applied afterwards.
litloss.py run | show -> results/litloss.json"""
import sys, json, os, numpy as np, multiprocessing as mp
KS = {"1.8": 2.4/1.8, "2.4": 1., "3.9": 2.4/3.9, "7.2": 2.4/7.2}          # V pi L of one arm (V cm) and phase factor; C and Rs of the version 5 junction are kept
def grid():
    if os.environ.get("ONLY") == "1.8": return [("1.8", lt, xj, b) for lt, xj in ((300, 0), (800, 0), (1400, 0), (300, 1000), (300, 1800)) for b in (-.12, -.16, -.2072, -.25)]          # GlobalFoundries-like V pi L
    G = [(k, lt, xj, b) for k in ("2.4",) for lt, xj in ((300, 0), (800, 0), (1400, 0), (2150.7, 0), (3000, 0), (4000, 0), (300, 1000), (300, 1800), (800, 1000), (1400, 1000)) for b in (-.16, -.2072, -.25)]
    return G+[(k, lt, 0, b) for k in ("3.9", "7.2") for lt in (800, 2150.7, 3500, 5000, 7000) for b in (-.12, -.16, -.2072)]
def point(q):
    import deck; k, lt, dx, b = q
    if not hasattr(deck, "_j0"): deck._j0 = deck._junc
    def w(*a): r = list(deck._j0(*a)); r[4] = r[4]*KS[k]; r[6] = r[6]*KS[k]; return tuple(r)
    deck._junc = w; from tapscan0 import asbuilt, tran, o3; D = asbuilt(); s0 = sum([D["exh"]]+list(D["pitch"])); xk = np.linspace(0, s0+D["Ltail"], len(D["wk"])); D["wk"] = [float(v) for v in np.interp(np.linspace(0, s0+lt, 41), xk, D["wk"])]          # rail widths stay where they are drawn
    D["Ltail"] = float(lt); D["xj"] += dx; D["c"][1] = b
    try: r = o3(tran(D, dt=.4e-12)["P"])
    except Exception as e: return q, str(e)[-80:]
    if not r: return q, None
    S = deck.segs(D); f = sum(x[0]*x[2] for x in S)*1e-4; g = (D["N"]-D["NS"])*D.get("gst", 0.)*1e-4; rest = max(0, (sum(x[0] for x in S)-D["xj"])*1e-4-g-f); return q, dict(td=r["tdecq"], oma0=r["oma_dB"]+deck.loss(D), er=r["er"], f=f, rest=rest, l0=deck.loss(D))
if __name__ == "__main__":
    F = "../results/litloss.json"; F2 = "../results/litloss18.json"
    if sys.argv[1] == "run":
        R = []
        with mp.get_context("spawn").Pool(int(os.environ.get("NP", 6)), maxtasksperchild=6) as p:
            for r in p.imap_unordered(point, grid()): R.append(r); print(r, flush=True); json.dump(R, open(F2 if os.environ.get("ONLY") else F, "w"))
    R = [r for r in json.load(open(F))+(json.load(open(F2)) if os.path.exists(F2) else []) if isinstance(r[1], dict)]
    for n, k, a in (("as published", "2.4", 1.55), ("doping 2 dB/cm", "2.4", 2.5), ("total 5", "2.4", 5.), ("total 5", "3.9", 5.), ("total 3.5", "3.9", 3.5), ("lowest measured", "7.2", 2.7), ("total 10", "2.4", 10.), ("10 dB V", "1.8", 5.6), ("10 dB V + .5", "1.8", 6.1), ("10 dB V", "2.4", 4.2), ("10 dB V + .5", "2.4", 4.7), ("14 dB V", "1.8", 7.8)):
        X = [(m["oma0"]-a*m["f"]-.5*m["rest"]-m["td"], q, m) for q, m in R if q[0] == k and m["er"] > 3.5]; s, q, m = max(X, key=lambda x: x[0]); d = [x for x in X if abs(x[1][1]-2150.7) < 1 and x[1][2] == 0]; print("%-16s VpiL %s, %4.1f dB/cm: best %.2f (TD %.2f relOMA %.2f ER %.1f, active %.1f mm, loss %.2f, tap %.2f) | drawn length %s" % (n, k, a, s, m["td"], s+m["td"], m["er"], m["f"]*10, a*m["f"]+.5*m["rest"], q[3], "%.2f" % max(x[0] for x in d) if d else "-"))
