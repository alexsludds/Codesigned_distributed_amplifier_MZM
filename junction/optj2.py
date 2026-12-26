"""Junction optimisation for the version 5 driver. The score is linear in the logs of the junction properties; its slopes were measured on the transistor-level link (sim/jsens.py).
optj2.py TAG SEED GENS   env W, HS (rib width, slab, um), NIMP 1|2 (body implants per polarity), SK SR SC SL slopes per ln k, ln Rs, ln C, dB/cm"""
from optj import *; import optj
E_ = lambda n, d: float(os.environ.get(n, d)); SK, SR, SC, SL = E_("SK", 2.19), E_("SR", -.29), E_("SC", -.12), E_("SL", -.55); NI_ = int(E_("NIMP", 2)); K0J = dict(k=.1163, Rs=5.94, C=93., loss=2.13)          # reference: the version 4 junction on this scale, set by __main__ of cmpj
SP2 = dict(EB=(25, 60), DB=(5e11, 2e13), xB=(-.1, .2), EB2=(5, 20), DB2=(1e11, 1e13), EP=(80, 180), DP=(5e11, 2e13), xP=(-.15, .15), EP2=(20, 60), DP2=(1e11, 1e13), DpB=(8e12, 3e14), pp=(.28, .60), DpP=(8e12, 3e14), npl=(.28, .60), d1=(.42, .60), h1=(.12, .17), d2=(1.0, 1.6), xc=(.80, 1.00))
K2 = list(SP2); lo2, hi2 = np.array([SP2[k] for k in K2]).T; LG2 = np.array([k[0] == "D" for k in K2])
def dec2(z): z = np.clip(z, 0, 1); return dict(zip(K2, map(float, np.where(LG2, lo2*(hi2/lo2)**z, lo2+(hi2-lo2)*z))))
def enc2(v): v = np.array([v[k] for k in K2], float); return np.where(LG2, np.log(v/lo2)/np.log(hi2/lo2), (v-lo2)/(hi2-lo2))
def imp2(v, s=1.):
    I = [("B", v["EB"], v["DB"]*s, -3, v["xB"], "pre"), ("P", v["EP"], v["DP"]*s, v["xP"], 3, "pre")]
    if NI_ == 2 and v.get("DB2"): I += [("B", v["EB2"], v["DB2"]*s, -3, v["xB"], "pre"), ("P", v["EP2"], v["DP2"]*s, v["xP"], 3, "pre")]
    return I+[("B", 10, v["DpB"], -3, -v["pp"], "post"), ("P", 30, v["DpP"], v["npl"], 3, "post"), ("B", 10, 2e15, -3, -v["xc"], "post"), ("P", 30, 2e15, v["xc"], 3, "post")]
_G = {}
def geo2(v, fine=False):
    g = dict(W=E_("W", .42), hs=E_("HS", .09), step=(round(v["d1"], 2), round(v["h1"], 3), round(v["d2"], 1)), dx=.008 if not fine else .006, dz=.0073 if not fine else .0055); k = json.dumps(g)
    if k not in _G:
        if len(_G) > 40: _G.clear()
        _G[k] = Geo(**g)
    return _G[k]
def perf2(v, VB=1.5, s=1., fine=False): optj.geo = lambda: geo2(v, fine); return perf(imp2(v, s), VB)
def score(r): return SK*np.log(r["k"]/K0J["k"])+SR*np.log(r["Rs"]/K0J["Rs"])+SC*np.log(r["C"]/K0J["C"])+SL*(r["loss"]-K0J["loss"])
def f2(a):
    z, _ = a; pen = 30*((np.maximum(0, z-1)**2+np.maximum(0, -z)**2).sum())
    try: r = perf2(dec2(z)); return -score(r)+pen if r["C"] > 0 else 50.+pen
    except Exception: return 60.+pen
V4 = dict(EB=40, DB=3e12*1.17*1.2, xB=.14, EB2=10, DB2=1e11, EP=140, DP=4.5e12*1.17*1.2, xP=.03, EP2=40, DP2=1e11, DpB=1.7e13, pp=.30, DpP=1.7e13, npl=.46, d1=.55, h1=.15, d2=1.6, xc=.95)
if __name__ == "__main__":
    tag, seed, gens = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    with ProcessPoolExecutor(int(E_("NP", 3))) as ex: b = cma(f2, enc2(V4), .10, gens, ex, seed, None, lam=18, tag=tag)
    v = dec2(b[1]); r = perf2(v, fine=True); json.dump(dict(v=v, perf=r, score=float(score(r)), W=E_("W", .42), HS=E_("HS", .09), nimp=NI_), open(f"r2_{tag}.json", "w"), indent=1); print(tag, "score %.3f" % score(r), {k: round(float(q), 3) for k, q in r.items()}, {k: float("%.3g" % q) for k, q in v.items()})
