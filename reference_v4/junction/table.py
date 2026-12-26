"""FOM table: optimised lateral (scaled doping family), deliberate L- and Z-shaped junctions, and the reference. fom.json"""
from optj import *; import copy
v0 = json.load(open("res_lat.json"))["v"]; print({k: (float("%.3g" % q)) for k, q in v0.items()}); O = {}
def show(n, I): r, R = perf(I, full=True); l = link(r["k"], r["C"]*1e-15, r["Rs"], r["loss"], True); O[n] = dict(r, score=float(l[0]), L=float(l[1]), VpiLv=R["VpiL"].tolist()); print("%-26s VpiL %.2f  loss %.1f  C %.0f  Rs %.1f  loss*VpiL %.1f  C*VpiL %.0f  fRC %.0f GHz | best score %.2f at L %.1f mm" % (n, r["VpiL"], r["loss"], r["C"], r["Rs"], r["aVL"], r["CVL"], 1e3/(2*np.pi*r["C"]*r["Rs"])*1e0*1e0*1e3/1e3*1e3, l[0], l[1]), flush=True)
def scale(v, s): v = dict(v); [v.__setitem__(k, v[k]*s) for k in ("Dpd", "Dps", "Dnd", "Dns")]; return v
for s in (.7, 1, 1.4, 2, 3, 5): show(f"lateral x{s}", implants(scale(v0, s), "lat"))
tail = [("B", 10, 1.5e14, -3, -.42, "post"), ("P", 30, 1.5e14, .42, 3, "post"), ("B", 10, 2e15, -3, -.95, "post"), ("P", 30, 2e15, .95, 3, "post")]
for s in (.4, .7, 1.2, 2):
    show(f"L-shaped x{s}", [("B", 12, 1.1e13*s, -3, .15, "pre"), ("B", 40, 1.2e13*s, -3, -.13, "pre"), ("P", 140, 1.5e13*s, -.13, 3, "pre"), ("P", 40, 5e12*s, .16, 3, "pre")]+tail)
    show(f"Z-shaped x{s}", [("B", 12, 1.1e13*s, -3, .08, "pre"), ("B", 40, 1.2e13*s, -3, -.08, "pre"), ("P", 140, 1.5e13*s, -.08, 3, "pre"), ("P", 40, 7e12*s, .08, 3, "pre")]+tail)
json.dump(O, open("fom.json", "w"), indent=1)
