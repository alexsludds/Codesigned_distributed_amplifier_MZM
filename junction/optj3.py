"""Junction optimisation for the version 5 driver on the measured link surface (sim/jsurf.py). Best fill per junction; average over implant misalignment and diffusion.
optj3.py TAG SEED GENS   env W HS NIMP NP START(r2/r3 file)"""
import pn; from optj2 import *; import optj2; optj2.SP2['xB'] = (-.1, .26); optj2.hi2[2] = .26
K0J.update(k=.109, Rs=6.38, C=89.6, loss=2.055)          # version 4 recipe, dose 1.17, same definitions (v4ref.py)
WJ = np.array(json.load(open(H+"/../results/jsurf.json"))); ACT = .5715; FR = np.linspace(.6, 1.06, 24); BL, BH = np.array([-.25, -.3, -.4]), np.array([.5, .55, .7])
def surf(X): a, b, c = X.T; return np.c_[np.ones(len(X)), a, b, c, a*a, b*b, c*c, a*b, a*c, b*c]@WJ
def link5(r, full=False):
    """OMA - TDECQ (dB) at the best fill; outside the fitted box the point is pulled to its edge and fined"""
    lf = np.log(FR); X = np.c_[np.log(r["k"]/K0J["k"])+lf, np.log(r["C"]/K0J["C"])+lf, np.log(r["Rs"]/K0J["Rs"])-lf]; Y = np.clip(X, BL, BH); s = surf(Y)-2*np.maximum(0, abs(X-Y)-np.array([.0, .15, .0])*(X < Y)).sum(1)-ACT*FR*r["loss"]*(2.055/K0J["loss"])-.35; i = int(np.argmax(s)); return (float(s[i]), float(FR[i])) if full else float(s[i])
VS5 = (0., .6, 1.5, 2.4, 3., 3.6)
def perf5(v, d=.010, fine=False, s=1., full=False):
    """as perf, but only charge that follows a 30 GHz signal counts: C from the admittance, k scaled by the connected share of the depletion charge; cut = lost share summed over 1.5, 2.4 and 3 V beyond 7 %"""
    f = pn.doping.__defaults__; pn.doping.__defaults__ = (d, f[1])
    try: R = evaluate(geo2(v, fine), imp2(v, s), Vs=VS5)
    finally: pn.doping.__defaults__ = f
    q = np.minimum(1, R["Cy"][2:5]/R["C"][2:5]); sl = KN*(R["neff"][3]-R["neff"][1])/1.8*q[:2].mean(); k = 2*np.pi/LAM*1e3*abs(sl); r = dict(k=k, VpiL=LAM*1e-4/2/abs(sl), C=(R["Cy"][1]+2*R["Cy"][2]+R["Cy"][3])/4, Rs=KR*R["Rs"][1:4].max(), loss=KA*R["loss"][2], cut=float(np.maximum(0, .93-q).sum())); return (r, R) if full else r
def pd(v, d=.010, **k): return perf5(v, d, **k)
def lk(r): return link5(r)-4*r["cut"]
TOL = [dict(), dict(xB=.025, xP=-.025), dict(xB=-.025, xP=.025), dict(xB=.025, xP=.025), dict(d=.025)]
def rob(v, **k): return [lk(pd({**v, "xB": v["xB"]+t.get("xB", 0), "xP": v["xP"]+t.get("xP", 0)}, t.get("d", .010), **k)) for t in TOL]
def f3(a):
    z, _ = a; pen = 30*((np.maximum(0, z-1)**2+np.maximum(0, -z)**2).sum())
    try: s = rob(dec2(z)); return -(.35*s[0]+.4*np.mean(s)+.25*min(s))+pen if np.isfinite(s).all() else 50.+pen
    except Exception: return 60.+pen
if __name__ == "__main__":
    tag, seed, gens = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); v0 = json.load(open(os.environ["START"]))["v"] if os.environ.get("START") else V4
    if gens == 0: r = perf5(v0, fine=True); print(tag, {k: round(float(q), 3) for k, q in r.items()}, link5(r, True), np.round(rob(v0), 3)); sys.exit()
    with ProcessPoolExecutor(int(E_("NP", 2))) as ex: b = cma(f3, enc2(v0), float(E_("SG", .07)), gens, ex, seed, None, lam=14, tag=tag)
    v = dec2(b[1]); r = perf5(v, fine=True); q = rob(v); json.dump(dict(v=v, perf=r, link=link5(r, True), rob=q, W=E_("W", .42), HS=E_("HS", .09), nimp=NI_), open(f"r3_{tag}.json", "w"), indent=1); print(tag, "score %.3f" % -b[0], "link %.3f fill %.2f" % link5(r, True), "tol", np.round(q, 2), {k: round(float(q), 3) for k, q in r.items()}, {k: float("%.3g" % q) for k, q in v.items()})
