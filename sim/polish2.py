"""Transistor-level tuning of head + CTLE designs. polish2.py CKTAG|D:json OUT GENS [flat weight]. cells (integer HBT fingers) frozen, everything drawn as R, C, metal or doping is free"""
import sys, json, os, numpy as np; from concurrent.futures import ThreadPoolExecutor; from deck import *
a, out, gens = sys.argv[1], sys.argv[2], int(sys.argv[3]); FW = float(sys.argv[4]) if len(sys.argv) > 4 else .1
D0 = json.load(open(a[2:]))["D"] if a[:2] == "D:" else calib(design2(json.load(open(f"../results/ck_{a}.json"))["p"]))[0]; N, NS = D0["N"], D0["NS"]; NB = N-NS
SP = dict(off=(0, 8, .7), c0=(-.08, .08, .01), c1=(-.3, .02, .02), c3=(-.1, .1, .01), c4=(-.05, .05, .006), Rz=(17, 45, 2), REs=(.6, 1.8, .07), Czs=(.3, 2., .1), Rt=(40, 70, 2.), Rh=(35, 120, 4), Va=(1., 1.7, .05), Vc=(2.85, 3.4, .05), Rti=(36, 60, 1.5), NJ=(.2, .6, .015), Lt=(0, 45e-12, 3e-12), **{f"w{k}": (8, 56, 2.5) for k in range(6)}, Ltail=(420, 900, 40))
if NB: SP.update(Cc=(8e-15, 80e-15, 4e-15), Czb=(.2, 4., .2), gst=(60, 480, 25), **{f"b{k}": (450, 1500, 45) for k in range(NB)})
SP = {k: v for k, v in SP.items() if not os.environ.get('ONLY') or k in os.environ['ONLY'].split(',')}
K = list(SP); lo, hi, sg = np.array([SP[k] for k in K], float).T
B0 = dict(zip(("c0", "c1", "c3", "c4"), D0["c"]), Czs=1., REs=1., Czb=1., **{f"w{k}": v for k, v in enumerate(D0["wk"])}, **{f"b{k}": v for k, v in enumerate(D0["pitch"][NS-1:])}, **{k: D0[k] for k in ("off", "Rz", "Rt", "Rh", "Va", "Vc", "Rti", "NJ", "Lt", "Ltail", "Cc", "gst")})
def mk(x):
    q = {**B0, **dict(zip(K, np.clip(x, lo, hi)))}; D = json.loads(json.dumps(D0)); D["c"] = [q["c0"], q["c1"], q["c3"], q["c4"]]; D["Cz"] = [c*(q["Czs"] if k < NS else q["Czb"]) for k, c in enumerate(D0["Cz"])]; D["REl"] = [r*(q["REs"] if k < NS else 1) for k, r in enumerate(D0["REl"])]; D["wk"] = [q[f"w{k}"] for k in range(6)]
    for k in ("off", "Rz", "Rt", "Rh", "Va", "Vc", "Rti", "NJ", "Lt", "Ltail")+(("Cc", "gst") if NB else ()): D[k] = float(q[k])
    if NB: D["pitch"] = D0["pitch"][:NS-1]+[round(q[f"b{k}"]) for k in range(NB)]
    D["VTT"] = round(D["Vc"]+sum(D["I"])/2/(1/D["Rt"]+1/D["Rh"]), 3); return json.loads(json.dumps(D, default=float))
def ev(D, full=False, **k):
    try: r = tran(D, dt=.4e-12, probes=[f"v(c{s}{i})" for i in range(N) for s in "pn"], **k); f, e, s, _, _ = ac(D, fmax=60e9, n=60, **k)
    except Exception as x: return 99., dict(err=str(x)[-200:])
    m = score(r["P"], full); i = r["t"] > 40e-12; g = 20*np.log10(abs(e/e[0])); w = (f > 4.5e9) & (f < 53.5e9); m.update(S11=20*np.log10(abs(s[f <= 53e9]).max()), rip=np.ptp(g[w]), g53=g[52], vmax=r["x"][i].max(), vmin=r["x"][i].min(), jmin=r["vj"][0]-D["Va"], VTT=D["VTT"], loss=loss(D))
    c = 1.5*m["TD"]-m["OMA"]+3*max(0, float(os.environ.get('ERT', 4.05))-m["ER"])+max(0, m["S11"]+11)+20*max(0, 2.05-m["vmin"])+10*max(0, m["vmax"]-4.6)+10*max(0, .25-m["jmin"])+4*max(0, m["VTT"]-4.8)+FW*max(0, m["rip"]-1); return c, {k: float(v) for k, v in m.items()}
if __name__ == "__main__":
    b = dict(zip(("c0", "c1", "c3", "c4"), D0["c"]), Czs=1., REs=1., Czb=1., **{f"w{k}": v for k, v in enumerate(D0["wk"])}, **{f"b{k}": v for k, v in enumerate(D0["pitch"][NS-1:])}, **{k: D0[k] for k in ("off", "Rz", "Rt", "Rh", "Va", "Vc", "Rti", "NJ", "Lt", "Ltail", "Cc", "gst")}); x = np.clip([b[k] for k in K], lo, hi)
    g = np.random.default_rng(3); st = 1.; n = len(K); lam = int(os.environ.get('LAM', 16)); best = (*ev(mk(x)), x); print("start", round(best[0], 3), {k: round(v, 2) for k, v in best[1].items()}, flush=True); P = [(best[0], x)]; C = np.ones(n)
    with ThreadPoolExecutor(int(os.environ.get("NP", 8))) as ex:
        for t in range(gens):
            X = []
            for q in range(lam):                                     # half: local gaussian steps, half: differences of good points (learns correlated directions)
                d = st*sg*g.normal(size=n)*(g.random(n) < .5)
                if q % 2 and len(P) > 4: i, j = g.choice(len(P), 2, replace=False); d = d*.4+.8*(P[i][1]-P[j][1])
                X.append(np.clip(x+d, lo, hi))
            R = list(ex.map(lambda v: ev(mk(v)), X)); P = sorted(P+[(r[0], v) for r, v in zip(R, X)], key=lambda z: z[0])[:8]; w = np.log(8.5)-np.log(np.arange(1, len(P)+1)); x = sum(a_*p[1] for a_, p in zip(w/w.sum(), P)); i = int(np.argmin([r[0] for r in R]))
            if R[i][0] < best[0]: best = (R[i][0], R[i][1], X[i]); st = min(1.4, st*1.1)
            else: st = max(.15, st*.85)
            print(t, round(best[0], 3), {k: round(v, 2) for k, v in best[1].items() if k != "err"}, "step %.2f" % st, flush=True); json.dump(dict(D=mk(best[2]), m=best[1]), open(f"../results/{out}.json", "w"), indent=1)
