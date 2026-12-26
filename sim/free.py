"""CMA-ES over a fully free distributed driver: every cell has its own size, position, degeneration, peaking and input delay; rail width at 6 knots; start of the junction free. free.py START TAG SEED GENS [N]
START: head (all cells before the junction), boost (group at the head + cells spread along the junction), embed (all cells spread, junction from the first tap)"""
import sys, json, os, numpy as np, model as M, opt; from concurrent.futures import ProcessPoolExecutor
start, tag, seed, gens = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) ; N = int(sys.argv[5]) if len(sys.argv) > 5 else 7
g0 = json.load(open("../results/opt_g0.json"))["p"]; NK = 6
NB = int(os.environ.get("NB", 3)); HP = start == "hp"; NH = N-NB if HP else N; NOFFE = bool(os.environ.get("NOFFE")); FLAT = float(os.environ.get("FLAT", 0))      # hp: NH head cells before the junction, NB small high-pass boosters evenly spread along it
S = {**{f"m{k}": (.45, 1.67) for k in range(N)}, **{f"p{k}": (165, 1500) for k in range(N-1)}, **{f"R{k}": (16, 160) for k in range(N)}, **{f"C{k}": (5e-15, 400e-15) for k in range(N)}, **{f"x{k}": (0, 700) for k in range(N-1)}, **{f"w{k}": (8, 56) for k in range(NK)},
     "xj": (0, 1700 if start != "embed" else 60), "Ltail": (60, 4000 if start != "embed" else 450), "Rz": (17, 60), "Rh": (12, 900), "Rt": (10, 70), "Lt": (0, 45e-12), "wi0": (2, 10), "wi1": (2, 10), "Rti": (30, 65), "Vc": (2.8, 3.5), "Va": (0, 1.7), "off": (0, 14), "NJ": (.06, .9), "mx": (0, .4), "c0": (-.08, .08), "c1": (-.32, .02), "c3": (-.1, .1), "c4": (-.05, .05)}
if HP:
    for k in range(NH, N): S[f"m{k}"] = (.17, 1.); S[f"R{k}"] = (30, 5000); S[f"C{k}"] = (5e-15, 600e-15)
    for k in range(NH-1, N-1): S.pop(f"p{k}"); S[f"x{k}"] = (0, 1200)
    S.pop("xj"); S["Lj"] = (1500, 8000); S.pop("Ltail")
if NOFFE: [S.pop(c) for c in ("c0", "c1", "c3", "c4")]
K = list(S); lo, hi = np.array([S[k] for k in K]).T; LOG = np.array([k[0] in "pRC" and k not in ("Rz", "Rti", "Rt") or k == "NJ" for k in K])
def dec(z):
    z = np.clip(z, 0, 1); v = np.where(LOG, np.maximum(lo, 1e-18)*(hi/np.maximum(lo, 1e-18))**z, lo+(hi-lo)*z); q = dict(zip(K, map(float, v))); L = lambda c, n: [q.pop(f"{c}{k}") for k in range(n)]
    if NOFFE: q.update(c0=0., c1=0., c3=0., c4=0.)
    if HP: Lj = q.pop("Lj"); q.update({f"p{k}": Lj/(NB+1) for k in range(NH-1, N-1)}, Ltail=Lj/(NB+1)); q["xj"] = 30.+sum(q[f"p{k}"] for k in range(NH-1))+25.
    p = dict(kind="co", N=N, Itot=float(os.environ.get("ITOT", .1)), cov=130., F2=.92, exh=.3); p.update(ml=L("m", N), pl=L("p", N-1), REl=L("R", N), Czl=L("C", N), lxl=L("x", N-1), wk=L("w", NK)); p["c"] = (q.pop("c0"), q.pop("c1"), q.pop("c3"), q.pop("c4")); return {**p, **q}
def enc(v): v = np.array([v[k] for k in K], float); return np.clip(np.where(LOG, np.log(np.maximum(v, lo)/np.maximum(lo, 1e-18))/np.log(hi/np.maximum(lo, 1e-18)), (v-lo)/(hi-lo)), .01, .99)
def f(z):
    pen = 30*(np.maximum(0, z-1)**2+np.maximum(0, -z)**2).sum()
    try: p = dec(z); r = M.metrics(p); w = r["s"]["m"]; return opt.cost({**r, "s": dict(m=np.clip(w, .6, None), p={**r["s"]["p"], "pitch": 999, "gp": 0})})+10*max(0, (.16 if HP else .45)-w.min())+pen+(FLAT*np.ptp(r["eo"][(M.F < 53.2e9)]) if FLAT else 0)
    except Exception as e: return 99.+pen
def x_start():
    b = {**{f"m{k}": 1. for k in range(N)}, **{f"R{k}": g0["RE"] for k in range(N)}, **{f"C{k}": g0["Cz"] for k in range(N)}, **{f"x{k}": 5. for k in range(N-1)}, **{k: g0[k] for k in ("Rz", "Rt", "Lt", "wi0", "wi1", "Rti", "Vc", "Va", "off", "NJ")}, "mx": .01, "Rh": g0["Rh"], **dict(zip(("c0", "c1", "c3", "c4"), g0["c"]))}
    if start == "head": b.update({f"p{k}": 220. for k in range(N-1)}, xj=220.*(N-1)+30, Ltail=3600.); w = (8.5, 20, 50, 50, 35, 20)
    if start == "boost": h = N-int(os.environ.get('NB', 3)); b.update({f"p{k}": 200. if k < h-1 else 3800/(N-h+1) for k in range(N-1)}, xj=200.*(h-1)+30, Ltail=3800/(N-h+1)); b.update({f"m{k}": 1.5 if k < h else .7 for k in range(N)}); b.update({f"R{k}": g0["RE"] if k < h else 90. for k in range(N)}); b.update({f"x{k}": 5. if k < h-1 else 300. for k in range(N-1)}); w = (9, 25, 45, 40, 30, 20)
    if start == "embed": b.update({f"p{k}": 480. for k in range(N-1)}, xj=10., Ltail=400.); b.update({f"x{k}": 200. for k in range(N-1)}); w = (9, 12, 16, 20, 24, 24)
    if HP: b.update({f"p{k}": 220. for k in range(NH-1)}, Lj=4000.); b.update({f"m{k}": 1.4 if k < NH else .35 for k in range(N)}); b.update({f"R{k}": g0["RE"] if k < NH else 1000. for k in range(N)}); b.update({f"C{k}": g0["Cz"] if k < NH else 60e-15 for k in range(N)}); b.update({f"x{k}": 5. if k < NH-1 else 450. for k in range(N-1)}); w = (9, 30, 45, 40, 30, 20)
    b.update({f"w{k}": v for k, v in enumerate(w)}); return enc(b)
if __name__ == "__main__":
    g = np.random.default_rng(seed); n = len(K); lam = 28; mu = lam//2; w = np.log(mu+.5)-np.log(np.arange(1, mu+1)); w /= w.sum(); me = 1/(w**2).sum(); cc, cs = (4+me/n)/(n+4+2*me/n), (me+2)/(n+me+5); c1 = 2/((n+1.3)**2+me); cm = min(1-c1, 2*(me-2+1/me)/((n+2)**2+me)); dm = 1+2*max(0, np.sqrt((me-1)/(n+1))-1)+cs; chi = np.sqrt(n)*(1-1/(4*n)+1/(21*n*n))
    m = x_start(); s = .08; C = np.eye(n); pc = ps = np.zeros(n); best = (f(m), m); print(tag, "start", round(best[0], 3), n, "variables", flush=True); B, Dg = np.eye(n), np.ones(n)
    with ProcessPoolExecutor(int(os.environ.get("NP", 4))) as ex:
        for t in range(gens):
            Y = (g.normal(size=(lam, n))*Dg)@B.T; X = m+s*Y; F = np.array(list(ex.map(f, X, chunksize=2))); i = np.argsort(F)
            if F[i[0]] < best[0]: best = (F[i[0]], X[i[0]])
            y = w@Y[i[:mu]]; m = m+s*y; ps = (1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B@((B.T@y)/Dg)); h = np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*t+2)) < (1.4+2/(n+1))*chi; pc = (1-cc)*pc+h*np.sqrt(cc*(2-cc)*me)*y; C = (1-c1-cm)*C+c1*np.outer(pc, pc)+cm*(Y[i[:mu]].T*w)@Y[i[:mu]]; s *= np.exp(cs/dm*(np.linalg.norm(ps)/chi-1)); s = min(s, .3)
            if t % 5 == 0: e, B = np.linalg.eigh((C+C.T)/2); Dg = np.sqrt(np.maximum(e, 1e-12))
            if t % 40 == 39: print(tag, t+1, round(best[0], 3), "step %.3f" % s, flush=True); json.dump(dict(p=dec(best[1]), cost=best[0]), open(f"../results/ck_{tag}.json", "w"), indent=1)
    p = dec(best[1]); r = M.metrics(p, True); d = {k: float(v) for k, v in r.items() if np.ndim(v) == 0 and k not in ("s",)}; json.dump(dict(p=p, m=d, cost=best[0]), open(f"../results/opt_{tag}.json", "w"), indent=1); print(tag, {k: round(v, 2) for k, v in d.items()})
