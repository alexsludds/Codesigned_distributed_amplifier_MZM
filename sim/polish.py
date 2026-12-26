"""Final tuning on the transistor-level deck (all six cells equal, geometry frozen). polish.py IN OUT GENS   IN: results/IN.json (optimiser result) or a design json path"""
import sys, json, os, numpy as np; from concurrent.futures import ThreadPoolExecutor; from deck import *
SP = dict(off=(0, 8, .8), c0=(-.08, .08, .01), c1=(-.3, 0, .02), c3=(-.1, .1, .01), c4=(-.05, .05, .006), RE=(22, 45, 2), Rz=(17, 45, 2.5), Czs=(.4, 1.6, .1), Rt=(40, 70, 2.5), Rh=(35, 90, 4), Va=(1., 1.7, .06), Vc=(2.9, 3.4, .06), Rti=(36, 60, 2))
def mk(D0, q):
    D = json.loads(json.dumps(D0)); D["c"] = [q["c0"], q["c1"], q["c3"], q["c4"]]; D["Cz"] = [c*q["Czs"] for c in D0["Cz"]]
    for k in ("off", "RE", "Rz", "Rt", "Rh", "Va", "Vc", "Rti"): D[k] = float(q[k])
    D["VTT"] = round(D["Vc"]+sum(D["I"])/2/(1/D["Rt"]+1/D["Rh"]), 3); return D
def ev(D, full=False):
    N = D["N"]
    try: r = tran(D, probes=[f"v(c{s}{i})" for i in range(N) for s in "pn"]); f, e, s, _, _ = ac(D, fmax=60e9, n=60)
    except Exception as x: return 99., {}
    m = score(r["P"], full); i = r["t"] > 40e-12; m.update(S11=20*np.log10(abs(s[f <= 53e9]).max()), vmax=r["x"][i].max(), vmin=r["x"][i].min(), jmin=r["vj"][0]-D["Va"], phpp=float(np.ptp(r["dphi"])), VTT=D["VTT"], loss=loss(D))
    c = 1.5*m["TD"]-m["OMA"]+3*max(0, 4.05-m["ER"])+max(0, m["S11"]+11)+20*max(0, 2.05-m["vmin"])+10*max(0, m["vmax"]-4.6)+10*max(0, .25-m["jmin"])+4*max(0, m["VTT"]-4.8); return c, {k: float(v) for k, v in m.items()}
if __name__ == "__main__":
    a, out, gens = sys.argv[1], sys.argv[2], int(sys.argv[3]); D0 = json.load(open(a)) if a.endswith(".json") else design(json.load(open(H+f"/../results/{a}.json"))["p"])
    if not a.endswith(".json"): n1 = round(sum(D0["nx1"])/D0["N"]); D0.update(nx1=[8]*D0["N"], nx2=[5]*D0["N"], I=[.1/6]*D0["N"], Cz=[float(np.mean(D0["Cz"]))]*D0["N"]); D0 = calib(D0)[0]
    g = np.random.default_rng(5); K = list(SP); lo, hi, sg = np.array([SP[k] for k in K], float).T; q0 = dict(zip(("c0", "c1", "c3", "c4"), D0["c"]), Czs=1., **{k: D0[k] for k in ("off", "RE", "Rz", "Rt", "Rh", "Va", "Vc", "Rti")}); x = np.clip([q0[k] for k in K], lo, hi); st = 1.; best = (*ev(mk(D0, dict(zip(K, x)))), x); print("start", best[:2], flush=True)
    with ThreadPoolExecutor(int(os.environ.get("NP", 5))) as ex:
        P = [(best[0], x)]
        for t in range(gens):
            X = [np.clip(x+st*sg*g.normal(size=len(K)), lo, hi) for _ in range(12)]; R = list(ex.map(lambda v: ev(mk(D0, dict(zip(K, v)))), X)); P = sorted(P+[(r[0], v) for r, v in zip(R, X)], key=lambda z: z[0])[:5]; w = np.array([.35, .25, .18, .13, .09])[:len(P)]; x = sum(a_*p[1] for a_, p in zip(w/w.sum(), P)); i = int(np.argmin([r[0] for r in R]))
            if R[i][0] < best[0]: best = (R[i][0], R[i][1], X[i]); st = min(1.3, st*1.1)
            else: st *= .8
            print(t, round(best[0], 3), {k: round(v, 2) for k, v in best[1].items()}, "step %.2f" % st, flush=True); D = mk(D0, dict(zip(K, best[2]))); json.dump(dict(D=D, m=best[1]), open(H+f"/../results/{out}.json", "w"), indent=1)
