"""Slow-charge check: series resistance and capacitance at 1 GHz and 30 GHz over the bias range (a pinched-off slab shows up as a jump at 1 GHz). pinch.py FILE..."""
import sys, json, os, numpy as np; d = json.load(open(sys.argv[1])); os.environ["W"], os.environ["HS"] = str(d["W"]), str(d["HS"])
from optj3 import *; V = np.array([0, .5, 1., 1.5, 2., 2.5, 3., 3.5, 4.])
for t in (0., .025, -.025):
    v = {**d["v"], "xB": d["v"]["xB"]+t, "xP": d["v"]["xP"]-t}; g = geo2(v); a, b = [evaluate(g, imp2(v), Vs=V, f=f) for f in (1e9, 30e9)]
    print(sys.argv[1], t, "Rs 1 GHz", (KR*a["Rs"]).round(1), "30 GHz", (KR*b["Rs"]).round(1), "C 1", a["Cy"].round(), "C 30", b["Cy"].round(), "charge", a["C"].round())
