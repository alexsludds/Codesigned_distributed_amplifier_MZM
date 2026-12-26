"""Distributed CTLE architecture: NH head cells, then a long junction whose T-stubs peak (lam, tapered) and NB small line-sensing cells evenly spread along it.
ctle.py TAG SEED GENS NB PASSIVE(0/1) [START]   warm start from results/ck_START.json (default h7)"""
import sys, json, os, numpy as np, model as M, opt; from concurrent.futures import ProcessPoolExecutor
tag, seed, gens, NB, PAS = sys.argv[1], *map(int, sys.argv[2:6]); st = json.load(open(f"../results/ck_{sys.argv[6] if len(sys.argv) > 6 else 'h7'}.json"))["p"]; NH = st.get("NS", st["N"]); N = NH+NB; NK = 6; I0 = float(os.environ.get("ITOT", .1)); BMIN = float(os.environ.get("BMIN", .17)); NOFFE = bool(os.environ.get("NOFFE"))
S = {**{f"m{k}": (.45, float(os.environ.get("MMAX", 1.67))) for k in range(NH)}, **{f"m{k}": (BMIN, 1.2) for k in range(NH, N)}, **{f"p{k}": (165, float(os.environ.get("PMAX", 600))) for k in range(NH-1)}, **{f"R{k}": (16, 160) for k in range(NH)}, **{f"R{k}": (15, 3000) for k in range(NH, N)}, **{f"C{k}": (5e-15, 400e-15) for k in range(N)}, **{f"x{k}": (0, float(os.environ.get("LXMAX", 400))) for k in range(NH-1)}, **{f"w{k}": (8, 56) for k in range(NK)},
     "Lj": (1200, float(os.environ.get("LJMAX", 9000))), "Rz": (17, 60), "Rh": (12, 900), "Rt": (10, 70), "Lt": (0, 45e-12), "wi0": (2, 10), "wi1": (2, 10), "Rti": (30, 65), "Vc": (2.8, 3.5) if not os.environ.get("CHK") else (3.24, 3.25), "Va": (0, 1.7), "off": (0, 14), "NJ": (.06, .9), "c0": (-.08, .08), "c1": (-.32, .02), "c3": (-.1, .1), "c4": (-.05, .05)}
UC = float(os.environ.get("UC", 0))
if UC: S.pop("NJ"); S["js"] = (.7, 4.); S["lvp"] = (-.12, .03)
if NB: S["Cc"] = (8e-15, 250e-15); S["gst"] = (60, 480); S.update({f"b{k}": (.35, 2.2) for k in range(NB+1)})
EQ = bool(os.environ.get("EQ")); FULL = bool(os.environ.get("FULL"))          # EQ: evenly spaced stations; FULL: junction continuous under the stations
if NB and EQ: [S.pop(f"b{k}") for k in range(NB+1)]
if NB and FULL: S.pop("gst")
FF = os.environ.get("FF", "")          # feed-forward stations on a pilot line; polarity of each, e.g. FF=-++-
if FF: S.pop("Cc"); S["wp"] = (3, 14); S.update({f"x{k}": (0, float(os.environ.get("DLMAX", 2500))) for k in range(NH-1, N-1)}); SGN = [1. if a == "+" else -1. for a in FF]; assert len(FF) == NB
if PAS: S["lam0"] = (0, 25); S["lam1"] = (0, 25)
if NOFFE: [S.pop(c) for c in ("c0", "c1", "c3", "c4")]
K = list(S); lo, hi = np.array([S[k] for k in K], float).T; LOG = np.array([(k[0] in "pRC" and k not in ("Rz", "Rti", "Rt")) or k in ("NJ", "Lj", "js") for k in K])
def dec(z):
    z = np.clip(z, 0, 1); v = np.where(LOG, np.maximum(lo, 1e-18)*(hi/np.maximum(lo, 1e-18))**z, lo+(hi-lo)*z); q = dict(zip(K, map(float, v))); L = lambda c, n: [q.pop(f"{c}{k}") for k in range(n)]
    if NOFFE: q.update(c0=0., c1=0., c3=0., c4=0.)
    p = dict(kind="co", N=N, NS=NH, Itot=I0, cov=130., F2=.92, exh=.3, mx=0., **(dict(uc=UC, NJ=1.) if UC else {})); p.update(ml=L("m", N), pl=L("p", NH-1), REl=L("R", N), Czl=L("C", N), lxl=L("x", (N if FF else NH)-1), wk=L("w", NK)); Lj = q.pop("Lj"); q.update({f"b{k}": 1. for k in range(NB+1)} if NB and EQ else {}); q.update(dict(gst=0.) if FULL else {}); bs = np.array(L("b", NB+1) if NB else [1.]); bs = bs/bs.sum()*Lj; bs[-1:] = np.maximum(bs[-1:], 420) if NB else bs[-1:]; p["pl"] += bs[:-1].tolist(); q["Ltail"] = float(bs[-1]); p["cst"] = M.CST; p.update(dict(ff=1, sg=SGN, Cc=0., ab=int(os.environ.get("AB", 0))) if FF else {})
    if os.environ.get("CHK"): p["chk"] = 1
    p["xj"] = 30.+sum(p["pl"][:NH-1])+25; p["c"] = (q.pop("c0"), q.pop("c1"), q.pop("c3"), q.pop("c4")); return {**p, **q}
if os.environ.get('CORR'): M.CORR = np.load(os.environ['CORR'])
FW = float(os.environ.get('FW', 0))
def f(z):
    pen = 30*(np.maximum(0, z-1)**2+np.maximum(0, -z)**2).sum()
    try: p = dec(z); r = M.metrics(p); w = r["s"]["m"]; s = r["s"]; return opt.cost({**r, "ER": r["ER"]+.4, "s": dict(m=np.clip(w, .6, None), p={**s["p"], "pitch": 999, "gp": 0})}, float(os.environ.get("WT", 1.5)))+10*max(0, .45-w[:NH].min())+10*max(0, .16-w.min())+5*max(0, s["wind"]-.8)+10*max([0]+[q-.85 for q in s.get("ibpk", [])])+pen+FW*max(0, np.ptp(r['eo'][(M.F > 4e9) & (M.F < 53.5e9)])-1)
    except Exception as e: return 99.+pen
def x_start():
    ns = st.get("NS", st["N"]); b = {k: st[k] for k in K if k in st}; [b.update({f"{a}{k}": st[l][k] for k in range(n)}) for a, l, n in (("m", "ml", ns), ("R", "REl", ns), ("C", "Czl", ns), ("p", "pl", ns-1), ("x", "lxl", ns-1), ("w", "wk", NK))]; sc = sum(st["ml"][:ns]); b.update({f"m{k}": st["ml"][k]*I0/12.5e-3/sc*(1-.035*NB) for k in range(ns)}); b.update({k: v for k, v in zip(("c0", "c1", "c3", "c4"), st["c"])}); b["Lj"] = sum(st["pl"][ns-1:])+st["Ltail"]
    for k in range(NH, N): b.update({f"m{k}": max(BMIN*1.1, .3), f"R{k}": 300., f"C{k}": 40e-15})
    if st["N"] == N and NB and "gst" in st:
        for k in range(NH, N): b.update({f"m{k}": st["ml"][k]*I0/12.5e-3/sum(st["ml"]), f"R{k}": st["REl"][k], f"C{k}": st["Czl"][k]})
        b.update({f"m{k}": st["ml"][k]*I0/12.5e-3/sum(st["ml"]) for k in range(NH)}); bs = np.array(st["pl"][NH-1:]+[st["Ltail"]]); b.update({f"b{k}": v for k, v in enumerate(bs/bs.mean())})
    if FF: [b.setdefault(f"x{k}", st["lxl"][k] if st.get("ff") else (1.12*st["pl"][k]*(1 if SGN[k-NH+1] > 0 else 0) if os.environ.get("DLM") and k < len(st["pl"]) else float(os.environ.get("DL0", 300)))) for k in range(NH-1, N-1)]; b.setdefault("wp", 9.); [b.update({f"R{k}": 150.}) for k in range(NH, N) if not st.get("ff")]
    b.setdefault("Cc", 40e-15); b.setdefault("js", 1.6); b.setdefault("lvp", -.02); b.setdefault("NJ", .3); b.setdefault("gst", 280.); [b.setdefault(f"b{k}", v) for k, v in enumerate((1., 1.2, .9, 1.3, .7, 1.1, .9, .8, 1., 1.1, .9, 1., 1., .9, 1.1, 1., 1.))]; b.setdefault("lam0", 2.); b.setdefault("lam1", 8.); v = np.array([b[k] for k in K], float); l1 = np.maximum(lo, 1e-18)
    with np.errstate(all="ignore"): return np.clip(np.where(LOG, np.log(np.maximum(v, l1)/l1)/np.log(hi/l1), (v-lo)/(hi-lo)), .02, .98)
if __name__ == "__main__":
    g = np.random.default_rng(seed); n = len(K); lam = 28; mu = lam//2; w = np.log(mu+.5)-np.log(np.arange(1, mu+1)); w /= w.sum(); me = 1/(w**2).sum(); cc, cs = (4+me/n)/(n+4+2*me/n), (me+2)/(n+me+5); c1 = 2/((n+1.3)**2+me); cm = min(1-c1, 2*(me-2+1/me)/((n+2)**2+me)); dm = 1+2*max(0, np.sqrt((me-1)/(n+1))-1)+cs; chi = np.sqrt(n)*(1-1/(4*n)+1/(21*n*n))
    m = x_start(); s = float(os.environ.get("S0", .06)); C = np.eye(n); pc = ps = np.zeros(n); best = (f(m), m); print(tag, "start", round(best[0], 3), n, "variables", flush=True); B, Dg = np.eye(n), np.ones(n)
    with ProcessPoolExecutor(int(os.environ.get("NP", 4))) as ex:
        for t in range(gens):
            Y = (g.normal(size=(lam, n))*Dg)@B.T; X = m+s*Y; Q = np.array(list(ex.map(f, X, chunksize=2))); i = np.argsort(Q)
            if Q[i[0]] < best[0]: best = (Q[i[0]], X[i[0]])
            y = w@Y[i[:mu]]; m = m+s*y; ps = (1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B@((B.T@y)/Dg)); h = np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*t+2)) < (1.4+2/(n+1))*chi; pc = (1-cc)*pc+h*np.sqrt(cc*(2-cc)*me)*y; C = (1-c1-cm)*C+c1*np.outer(pc, pc)+cm*(Y[i[:mu]].T*w)@Y[i[:mu]]; s = min(s*np.exp(cs/dm*(np.linalg.norm(ps)/chi-1)), .3)
            if t % 5 == 0: e, B = np.linalg.eigh((C+C.T)/2); Dg = np.sqrt(np.maximum(e, 1e-12))
            if t % 40 == 39: p = dec(best[1]); r = M.metrics(p); print(tag, t+1, round(best[0], 3), "TD %.2f OMA %.2f rip %.1f lam %.1f..%.1f booster mA" % (r["TD"], r["OMA"], np.ptp(r["eo"][(M.F > 4e9) & (M.F < 53.5e9)]), p.get("lam0", 0), p.get("lam1", 0)), (np.array(r["s"]["m"][NH:])*12.5).round(1), "step %.3f" % s, flush=True); json.dump(dict(p=p, cost=best[0]), open(f"../results/ck_{tag}.json", "w"), indent=1)
