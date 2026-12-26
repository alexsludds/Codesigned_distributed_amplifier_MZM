"""Where the doping loss of the version 5 junction comes from, and how it depends on the assumptions"""
import os, json, numpy as np; from family import *; from pn import *
B = json.load(open(H+"/family5.json"))["recipe"]; js = json.load(open(H+"/../layout/design.json"))["js"]; os.environ["W"], os.environ["HS"] = str(B["W"]), str(B["hs"]); from optj2 import imp2, geo2
g = geo2(B, True); hw = B["W"]/2; w = modew(g)
def parts(I, V=1.4, diff=None):
    Nd, Na = doping(g, I) if diff is None else doping(g, I, diff); n, p, _ = carriers(g, Nd, Na, V); n, p = np.where(g.act, n, 0), np.where(g.act, p, 0); X = g.X.ravel(); rib = abs(X) < hw; f = lambda a: 4.343*(w*a.ravel()); an, ap = 3.48e-22*n**1.229, 1.02e-19*p**1.089; ln, lp = f(an), f(ap); far = abs(X) > hw+B["d1"]-1e-9
    return dict(total=ln.sum()+lp.sum(), p_rib=lp[rib].sum(), n_rib=ln[rib].sum(), p_slab=lp[(X < -hw) & ~far].sum(), n_slab=ln[(X > hw) & ~far].sum(), contacts=(ln+lp)[far].sum()), Nd, Na, n, p
I = imp2(B, js); r, Nd, Na, n, p = parts(I); print("1.4 V  ", {k: round(float(v), 3) for k, v in r.items()}); W = w.reshape(-1); rib = abs(g.X.ravel()) < hw
print("0 V    ", {k: round(float(v), 3) for k, v in parts(I, 0.)[0].items()}); print("mode weight: rib %.3f all %.3f; depleted share of rib weight %.2f" % (W[rib].sum(), W.sum(), W[rib & ((n+p).ravel() < .5*abs(Nd-Na).ravel())].sum()/W[rib].sum()))
print("weighted mean doping in rib: P side %.2g, N side %.2g" % tuple((W*abs(Na-Nd).ravel())[rib & s].sum()/W[rib & s].sum() for s in ((Na > Nd).ravel(), (Nd > Na).ravel())))
print("ionised impurities summed (Na+Nd) mean %.2g vs net %.2g" % ((W*(Na+Nd).ravel())[rib].sum()/W[rib].sum(), (W*abs(Na-Nd).ravel())[rib].sum()/W[rib].sum()))
for d in (.01, .025, .04): print("diffusion %.0f nm: %.2f dB/cm" % (d*1e3, parts(I, diff=d)[0]["total"]))
for s in (.7, 1.5, 2.): print("body dose x%.1f: %.2f" % (s, parts(imp2(B, js*s))[0]["total"]))
# other published absorption laws near 1.3 um: Soref 1987 linear at 1.3 um (6.0e-18 N + 4.0e-18 P)
nn, pp = n.ravel(), p.ravel(); print("Soref 1987 linear, 1.3 um: %.2f dB/cm" % (4.343*(w*(6e-18*nn+4e-18*pp)).sum()))
