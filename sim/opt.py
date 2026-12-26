"""Joint optimisation of driver, electrode, junction and Tx taps. usage: opt.py KIND TAG SEED GENS [Itot_mA] [w_tdecq]"""
import sys, json, os, time, numpy as np; os.environ["OMP_NUM_THREADS"] = "1"
import model as M; from concurrent.futures import ProcessPoolExecutor
XX = dict(NJ=(.35, 1.6), mx=(0, 1.2))
CO = dict(gp=(-1.2, 1.2), pitch=(150, 320), xe=(0, 1), m1=(-1.2, 1.2), m2=(-1, 1), RE=(14, 45), Rz=(18, 60), Cz=(10e-15, 500e-15), cz1=(-1.5, 1.5), wi0=(2, 12), wi1=(2, 12), Rti=(30, 70), w0=(8, 56), w1=(8, 56), F0=(0, .93), F1=(0, .93), Rh=(15, 900), Rt=(10, 60), Va=(0, 1.7), Lt=(0, 40e-12), ext=(.2, .6), exh=(.1, .6), Ltail=(50, 3700), w2=(8, 56), w3=(8, 56), Vc=(2.6, 3.7), off=(0, 16), lx=(0, 450))
CV = dict(pitch=(140, 320), m1=(-1.2, 1.2), m2=(-1, 1), RE=(14, 45), Rz=(18, 60), Cz=(10e-15, 500e-15), cz1=(-1.5, 1.5), wi0=(2, 12), wi1=(2, 12), Rti=(30, 70), w0=(8, 56), w1=(8, 56), F0=(.6, .93), Rb=(25, 900), Rt=(10, 60), Va=(0, 1.7), Vc=(2.6, 3.7), off=(0, 16), lx=(0, 450), wo0=(2, 12), wo1=(2, 12), Lm=(.5, 3.7), Lt=(0, 40e-12))
TX = dict(c0=(-.08, .12), c1=(-.35, .02), c3=(-.2, .12), c4=(-.1, .1))
def dec(x, sp, fix): q = {k: a+(b-a)*v for v, (k, (a, b)) in zip(x, sp.items())}; q["c"] = tuple(q.pop(k) for k in ("c0", "c1", "c3", "c4")); return {**fix, **q}
WT = 1.5
def cost(r, wt=1.5): return wt*r["TD"]-r["OMA"]+2*max(0, 4.-r["ER"])+1.*max(0, r["S11"]-float(os.environ.get("S11T", -11)))+20*max(0, 2.05-r["vmin"])+10*max(0, r["vmax"]-4.6)+.3*max(0, r["pk"]-4)+4*max(0, r["VTT"]-4.8)+20*max(0, .4-r["vmin"]+r["s"]["p"]["Va"])+10*max(0, r["s"]["m"].max()-1.67)+10*max(0, .6-r["s"]["m"].min())+.1*max(0, 165-r["s"]["p"]["pitch"]*(1-abs(r["s"]["p"]["gp"])/2))
def enc(p, sp):
    q = {**M.P0, **p}; c = q["c"]; q.update(c0=c[0], c1=c[1], c3=c[2], c4=c[3]); return np.array([np.clip((q[k]-a)/(b-a), 0, 1) for k, (a, b) in sp.items()])
def job(a):
    x, sp, fix, wt = a
    try: return cost(M.metrics(dec(x, sp, fix)), wt)
    except Exception as e: return 99.
def de(sp, fix, seed, gens, ex, wt=1.5, n=60, x0=None):
    g = np.random.default_rng(seed); D = len(sp); X = g.random((n, D)); 
    if x0 is not None: X[0] = x0; X[1:n//3] = np.clip(x0+.08*g.normal(size=(n//3-1, D)), 0, 1)
    C = np.array(list(ex.map(job, [(x, sp, fix, wt) for x in X], chunksize=2)))
    for t in range(gens):
        o = np.argsort(C); pb = X[o[g.integers(0, max(3, n//7), n)]]; a, b = X[g.integers(0, n, n)], X[g.integers(0, n, n)]; f = g.uniform(.35, .85, (n, 1)); cr = g.uniform(.5, 1, (n, 1)); U = X+f*(pb-X)+f*(a-b); U = np.where(U < 0, X*g.random((n, D)), np.where(U > 1, 1-(1-X)*g.random((n, D)), U)); k = g.random((n, D)) < cr; U = np.where(k, U, X); c = np.array(list(ex.map(job, [(x, sp, fix, wt) for x in U], chunksize=2))); w = c < C; X[w], C[w] = U[w], c[w]
        if t % 20 == 19: print(seed, t+1, C.min().round(3), np.median(C).round(3), flush=True); json.dump(dict(p=dec(X[C.argmin()], sp, fix), cost=C.min()), open(f"../results/ck_{sys.argv[2]}.json", "w"))
    return X[C.argmin()], C.min()
if __name__ == "__main__":
    kind, tag, seed, gens = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); I = float(sys.argv[5]) if len(sys.argv) > 5 else 100; wt = float(sys.argv[6]) if len(sys.argv) > 6 else 1.5
    k0 = kind; sp = {**(CO if kind[:2] == "co" and kind[:4] != "conv" else CV), **TX, **(XX if kind[-1] == '+' else {})}; kind = kind.rstrip('+'); fix = dict(kind=kind, Itot=I*1e-3); fix.update(json.loads(sys.argv[7]) if len(sys.argv) > 7 else {}); sp.update(json.loads(os.environ.get('SP', '{}'))); sp = {k: v for k, v in sp.items() if k not in fix}
    with ProcessPoolExecutor(int(os.environ.get("NP", 5))) as ex: x, c = de(sp, fix, seed, gens, ex, wt, x0=enc(json.load(open(f"../results/opt_{os.environ['X0']}.json"))["p"], sp) if "X0" in os.environ else None)
    p = dec(x, sp, fix); r = M.metrics(p, True); d = {k: float(v) for k, v in r.items() if np.ndim(v) == 0 and k != "s"}; json.dump(dict(p=p, m=d, cost=c), open(f"../results/opt_{tag}.json", "w"), indent=1); print(tag, {k: round(v, 2) for k, v in d.items()}); print({k: (round(v, 3) if isinstance(v, float) and abs(v) > 1e-3 else v) for k, v in p.items()}, np.round(M.weights({**M.P0, **p}), 2))
