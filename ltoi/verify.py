"""Transistor-level verification, independent 802.3dj TDECQ solver. verify.py DESIGN.json nominal|sens|corners SHARD OF ; stab SHARD OF"""
import sys, os, json; A = sys.argv[:]; import lt, deck, rx, numpy as np; sys.argv = A[:1]
from abt import f, fmt; from final import CORN; from deck import dc, biasab
D = lt.put(lt.base(), json.load(open(A[1]))); IQ = sum(dc(D)["I"][:D["NS"]]); w = A[2]; i, n = int(A[3]), int(A[4]); R = {}; OUT = lt.H+"/data/v_%s_%s%d.json" % (os.path.basename(A[1])[:-5], w, i)
def run1(k, g):
    k = dict(k); s = k.pop("scale", 1.); [lt.G_.__setitem__(a, b) for a, b in {**dict(k_eo=1., k_r=1., k_n=1.), **g}.items()]; return f(biasab(D, IQ, **k) if k else D, **{**k, "scale": s})
if w == "stab":
    sys.argv = ["x", "asbuilt"]; import stab; from stabab import C, LP; X = [(a, m) for a in C for m in ("cm", "dm", "alt")][i::n]
    for a, m in X:
        k = dict(C[a]); d = dict(D); d["CXF"] = D["CXF"]*k.pop("CX_", 1.); d = biasab(d, IQ, **k)
        try: q, fr, v = stab.kick(d, m, 1.6e-9, **k); t = "%s (first %.0f mV, 0.8 ns %.3f, end %.4f mV, %.0f GHz at %s)" % ("decays" if q[3] < 1e-5 else "NOT DECAYED", q[0]*1e3, q[1]*1e3, q[3]*1e3, fr, v)
        except Exception as e: t = "failed "+str(e)[-90:]
        print("%-30s %-3s %s" % (a, m, t), flush=True); R[a+" "+m] = t
else:
    X = dict(nominal={"nominal, SerDes %.0f GHz, pattern %d" % (rx.FTX/1e9, rx.PS): ({}, {})},
        sens={"kit's own V pi L (9 % better)": ({}, dict(k_eo=1.09)), "V pi L 10 % worse": ({}, dict(k_eo=1/1.1)), "electrode loss +30 %": ({}, dict(k_r=1.3)), "electrode loss -25 %": ({}, dict(k_r=.75)), "line capacitance +10 % (index +5 %)": ({}, dict(k_n=1.1)), "line capacitance -10 %": ({}, dict(k_n=.9)), "stations off": (dict(boost=.02), {}), "stations x1.4": (dict(boost=1.4), {})},
        corners={k: (v, {}) for k, v in CORN.items() if k not in ("typ", "Cj_hi", "Cj_lo")})[w]
    if w == "corners": X["fast, drive x0.85"] = (dict(CORN["fast"], scale=.85), {})
    for a in list(X)[i::n]:
        try: q = run1(*X[a]); print("%-38s %s" % (a, fmt(q)), flush=True); R[a] = {k: float(v) for k, v in q.items()}
        except Exception as e: print(a, "FAILED", str(e)[-120:], flush=True); R[a] = "failed"
json.dump(R, open(OUT, "w"), indent=1)
