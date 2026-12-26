"""CMA-ES of the tantalate electrode and Tx settings against a frozen driver at transistor level (version 5 by default, see DRV in lt.py). opt.py NAME GENERATIONS [START.json] ; env NP workers, FTX SerDes bandwidth"""
import sys, os, json, time, numpy as np, multiprocessing as mp; H = os.path.dirname(os.path.abspath(__file__))
#        name  lo  hi  step
V = [("g", 5.5, 9., .3), ("d", 0., .001, .0001), ("d2", 0., .001, .0001)]+[("wk%d" % i, 12., 36., 4.) for i in range(6)]+[("Ltail", 800., float(os.environ.get("LMAX", 8000.)), 600.), ("Rt", 25., 75., 5.), ("Rh", 15., 80., 5.), ("Lt", 25e-12, 60e-12, 5e-12), ("off", -8., 8., 1.), ("c0", -.08, .1, .02), ("c1", -.4, .05, .03), ("c2", -.12, .12, .02), ("c3", -.08, .08, .015)]
def un(u): u = np.asarray(u); return {n: lo+(hi-lo)*min(1, max(0, x)) for (n, lo, hi, _), x in zip(V, u)}
def pack(q): return dict(g=q["g"], d=q["d"], wk=[q["wk%d" % i] for i in range(6)], c=[q["c%d" % i] for i in range(4)], scale=1., boost=1., **{k: q[k] for k in ("Ltail", "Rt", "Rh", "Lt", "off")})
def flat(p): q = {**p, **{"wk%d" % i: v for i, v in enumerate(p["wk"])}, **{"c%d" % i: v for i, v in enumerate(p["c"])}}; return np.array([(q[n]-lo)/(hi-lo) for n, lo, hi, _ in V])
def ev(u):
    import lt; e = float(sum(np.maximum(0, u-1)**2+np.maximum(0, -u)**2))
    try: m = lt.fast({**pack(un(u)), "lut": LUT} if LUT else pack(un(u))); return m["TD"]-m["OMA"]+max(0, 4.-m["ER"])+20*e, {k: float(v) for k, v in m.items()}
    except Exception as x: return 20., str(x)[-80:]
def init(l): global LUT; LUT = l
if __name__ == "__main__":
    import lt; name, NG = sys.argv[1], int(sys.argv[2]); p0 = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {**lt.P0, "Ltail": 3500.}; n = len(V); lam = int(os.environ.get("POP", 12)); mu = lam//2; w = np.log(mu+.5)-np.log(np.arange(1, mu+1)); w /= w.sum(); me = 1/(w**2).sum()
    cs, cc = (me+2)/(n+me+5), (4+me/n)/(n+4+2*me/n); c1 = 2/((n+1.3)**2+me); cm = min(1-c1, 2*(me-2+1/me)/((n+2)**2+me)); ds = 1+cs+2*max(0, np.sqrt((me-1)/(n+1))-1); cn = n**.5*(1-1/(4*n)+1/(21*n*n)); S0 = np.array([s/(hi-lo) for _, lo, hi, s in V])
    x, sg, C, ps, pc = flat(p0), float(os.environ.get("SG", 1.)), np.eye(n), np.zeros(n), np.zeros(n); best = (9e9, None); rng = np.random.default_rng(int(os.environ.get("SEED", 1)))
    with mp.get_context("spawn").Pool(int(os.environ.get("NP", 4)), init, (p0.get("lut"),)) as P:
        for g in range(NG):
            D, B = np.linalg.eigh(C); D = np.sqrt(np.maximum(D, 1e-12)); Y = (B*D@rng.standard_normal((n, lam))).T; X = [np.array(x+sg*S0*y) for y in Y]; X = ([x.copy()] if g == 0 else [])+X; R = P.map(ev, X, 1)
            for u, (f, m) in zip(X, R):
                if f < best[0]: best = (f, u, m); json.dump(dict(pack(un(u)), **({"lut": p0["lut"]} if "lut" in p0 else {}), f=f, m=m), open(H+"/data/opt_%s.json" % name, "w"), indent=1)
            if g == 0: R = R[1:]
            o = np.argsort([r[0] for r in R])[:mu]; yw = w@Y[o]; x = x+sg*S0*yw; ps = (1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B/D@(B.T@yw)); hs = np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*g+2)) < (1.4+2/(n+1))*cn; pc = (1-cc)*pc+hs*np.sqrt(cc*(2-cc)*me)*yw; C = (1-c1-cm)*C+c1*np.outer(pc, pc)+cm*(Y[o].T*w)@Y[o]; sg *= np.exp(cs/ds*(np.linalg.norm(ps)/cn-1))
            q = un(best[1]); print("%3d best %.3f med %.2f step %.2f |" % (g, best[0], np.median([r[0] for r in R]), sg), " ".join("%s %.3g" % (k, v) for k, v in q.items()), "|", {k: round(v, 2) for k, v in best[2].items()}, flush=True)
