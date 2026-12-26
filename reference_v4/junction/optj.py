"""Implant optimisation. optj.py KIND TAG SEED GENS   KIND lat | free (free = L / Z: separate windows for the deep and shallow body implants)
Score: settled phase swing and loss that the drawn driver (100 mA head) would reach on the undercut electrode, best length and rail width."""
import sys, json, os, warnings, numpy as np; warnings.filterwarnings("ignore"); from pn import *; from concurrent.futures import ProcessPoolExecutor
KN, KA, KR = 1.28, 1.0, .85                                                    # calibration to arXiv 2611.35453 (cal.py, cal2.py)
UC = json.load(open(H+"/../data/picuc_line.json")); BR = json.load(open(H+"/../data/picbare_line.json")); W_ = [q["w"] for q in UC]; FU = .8                  # share of the length that can be undercut
T = {k: np.array([FU*a[k]+(1-FU)*b[k] for a, b in zip(UC, BR)]) for k in ("L", "C0", "Ctop", "Cstem", "R30", "Rdc")}; F = np.array([2., 13, 26, 40, 53])*1e9; ALP = .5
def link(k, C, Rs, al, detail=False, T=T, alp=ALP):
    """k rad/(V mm) of one arm, C F/mm, Rs ohm mm, al dB/cm doped loss: best (score, L mm, w)"""
    b = None
    for i, w in enumerate(W_):
        Lt, C0, R0 = T["L"][i]*1e-3, (T["C0"][i]+.9*(T["Ctop"][i]+.2*T["Cstem"][i]))*1e-3, T["Rdc"][i]*1e-3; om = 2*np.pi*F; Y = 1j*om*(C0+45e-15/.9)+.92*1j*om*C/(1+1j*om*Rs*C); Zs = np.hypot(R0, T["R30"][i]*1e-3*np.sqrt(F/30e9))+1j*om*Lt; g = np.sqrt(Zs*Y); Z = np.sqrt(Zs/Y)          # 45 fF station load every 0.9 mm
        for L in np.arange(1.6, float(os.environ.get("LMAX", 7.1)), .3):
            d = g-1j*om*3.9/2.998e11; h = Z*(1-np.exp(-d*L))/d/(1+1j*om*Rs*C); a = abs(h); ph = .0370*a[0]*k*.92*2*(a[4]/a[0])**.5*(a[2]/a[0])**.25; ls = (al*.92+alp)*L/10; s = 10*np.log10(np.sin(min(ph/2, np.pi/2)))-ls-.35*max(0, 20*np.log10(a[0]/a[4])-3)                 # .0370: 0.98 rad for the design drawn before
            if b is None or s > b[0]: b = (s, L, w, ph, ls, 20*np.log10(a[4]/a[0]), abs(Z[3]), om[3]**-1*g[3].imag*2.998e11)
    return b if detail else b[0]
def implants(v, kind):
    q = dict(v); I = []
    if kind == "lat": q["a2"] = q["a1"]; q["b1"] = q["b2"] = q["a1"]
    I += [("B", q["Epd"], q["Dpd"], -3, q["a1"], "pre"), ("B", q["Eps"], q["Dps"], -3, q["a2"], "pre"), ("P", q["End"], q["Dnd"], q["b1"], 3, "pre"), ("As" if q["Ens"] > 60 else "P", q["Ens"] if q["Ens"] > 60 else q["Ens"], q["Dns"], q["b2"], 3, "pre")]
    return I+[("B", 10, q["Dpp"], -3, -q["pp"], "post"), ("P", 30, q["Dpp"], q["npl"], 3, "post"), ("B", 10, 2e15, -3, -.95, "post"), ("P", 30, 2e15, .95, 3, "post")]
SP = dict(Epd=(20, 60), Dpd=(3e11, 6e13), a1=(-.25, .2), Eps=(5, 20), Dps=(3e11, 6e13), a2=(-.2, .3), End=(80, 180), Dnd=(3e11, 6e13), b1=(-.3, .2), Ens=(20, 60), Dns=(3e11, 6e13), b2=(-.2, .25), Dpp=(1e13, 1e15), pp=(.30, .75), npl=(.30, .75))
K = list(SP); lo, hi = np.array([SP[k] for k in K]).T; LG = np.array([k[0] == "D" for k in K])
def dec(z): z = np.clip(z, 0, 1); return dict(zip(K, map(float, np.where(LG, lo*(hi/lo)**z, lo+(hi-lo)*z))))
GEO = dict(W=float(os.environ.get("W", .42)), hs=float(os.environ.get("HS", .09)), step=(.55, .15, 1.6), dx=.008, dz=.0073); _g = {}
def geo():
    if not _g: _g["g"] = Geo(**GEO)
    return _g["g"]
def perf(I, VB=1.4, full=False):
    R = evaluate(geo(), I, Vs=(0., VB-.9, VB, VB+.9, VB+1.8)); s = KN*(R["neff"][3]-R["neff"][1])/1.8; k = 2*np.pi/LAM*1e3*abs(s); r = dict(k=k, VpiL=LAM*1e-4/2/abs(s), C=(R["C"][1]+2*R["C"][2]+R["C"][3])/4, Rs=KR*R["Rs"][2], loss=KA*R["loss"][2], loss0=KA*R["loss"][0]); r["aVL"] = r["loss"]*r["VpiL"]; r["CVL"] = r["C"]*r["VpiL"]; return (r, R) if full else r
def f(a):
    z, kind = a; pen = 30*((np.maximum(0, z-1)**2+np.maximum(0, -z)**2).sum())
    try: r = perf(implants(dec(z), kind)); return -link(r["k"], r["C"]*1e-15, r["Rs"], r["loss"])+pen if r["C"] > 0 else 50.+pen
    except Exception as e: return 60.+pen
START = dict(lat=dict(Epd=35, Dpd=1.2e13, a1=0, Eps=10, Dps=4e12, a2=0, End=130, Dnd=1.2e13, b1=0, Ens=40, Dns=6e12, b2=0, Dpp=1e14, pp=.45, npl=.45), free=dict(Epd=35, Dpd=8e12, a1=-.12, Eps=12, Dps=1.2e13, a2=.1, End=150, Dnd=1.3e13, b1=-.1, Ens=40, Dns=8e12, b2=.12, Dpp=1e14, pp=.45, npl=.45))
def enc(v): v = np.array([v[k] for k in K], float); return np.where(LG, np.log(v/lo)/np.log(hi/lo), (v-lo)/(hi-lo))
def cma(fun, m, s, gens, ex, seed, arg, lam=20, tag=""):
    g = np.random.default_rng(seed); n = len(m); mu = lam//2; w = np.log(mu+.5)-np.log(np.arange(1, mu+1)); w /= w.sum(); me = 1/(w**2).sum(); cc, cs = (4+me/n)/(n+4+2*me/n), (me+2)/(n+me+5); c1 = 2/((n+1.3)**2+me); cm = min(1-c1, 2*(me-2+1/me)/((n+2)**2+me)); dm = 1+2*max(0, np.sqrt((me-1)/(n+1))-1)+cs; chi = np.sqrt(n)*(1-1/(4*n)); C = np.eye(n); pc = ps = np.zeros(n); B, D = np.eye(n), np.ones(n); best = (fun((m, arg)), m)
    for t in range(gens):
        Y = (g.normal(size=(lam, n))*D)@B.T; X = m+s*Y; Q = np.array(list(ex.map(fun, [(x, arg) for x in X]))); i = np.argsort(Q)
        if Q[i[0]] < best[0]: best = (Q[i[0]], X[i[0]])
        y = w@Y[i[:mu]]; m = m+s*y; ps = (1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B@((B.T@y)/D)); h = np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*t+2)) < (1.4+2/(n+1))*chi; pc = (1-cc)*pc+h*np.sqrt(cc*(2-cc)*me)*y; C = (1-c1-cm)*C+c1*np.outer(pc, pc)+cm*(Y[i[:mu]].T*w)@Y[i[:mu]]; s = min(s*np.exp(cs/dm*(np.linalg.norm(ps)/chi-1)), .4); e, B = np.linalg.eigh((C+C.T)/2); D = np.sqrt(np.maximum(e, 1e-12))
        if t % 20 == 19: print(tag, t+1, "score %.3f step %.3f" % (-best[0], s), flush=True)
    return best
if __name__ == "__main__":
    kind, tag, seed, gens = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    with ProcessPoolExecutor(int(os.environ.get("NP", 3))) as ex: b = cma(f, enc(START[kind]), .12, gens, ex, seed, kind, tag=tag)
    v = dec(b[1]); r = perf(implants(v, kind)); l = link(r["k"], r["C"]*1e-15, r["Rs"], r["loss"], True); json.dump(dict(kind=kind, geo=GEO, v=v, perf=r, link=[float(q) for q in l]), open(f"res_{tag}.json", "w"), indent=1); print(tag, {k: round(float(q), 2) for k, q in r.items()}, "link: score %.2f L %.1f mm w %d phase %.2f rad loss %.2f dB, 53 GHz %.1f dB, Z %.0f, n %.2f" % l)
