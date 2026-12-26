"""Transistor-level what-ifs around one design: what.py D.json"""
import json, sys; from deck import *; from concurrent.futures import ThreadPoolExecutor
D = json.load(open(sys.argv[1])); D = D.get("D", D); NS = D["NS"]; cb = lambda f: [c*(1 if k < NS else f) for k, c in enumerate(D["Cz"])]
V = {"base": {}, "Cc x2": dict(Cc=D["Cc"]*2), "Cc x3, Czb x2": dict(Cc=D["Cc"]*3, Cz=cb(2)), "Czb x3": dict(Cz=cb(3)), "Cz head x1.3": dict(Cz=[c*(1.3 if k < NS else 1) for k, c in enumerate(D["Cz"])]), "Cz head x0.7": dict(Cz=[c*(.7 if k < NS else 1) for k, c in enumerate(D["Cz"])]), "gst +100": dict(gst=D["gst"]+100), "Rti 50": dict(Rti=50.), "off +2": dict(off=D["off"]+2)}
def f(n):
    E = {**D, **V[n]}; fr, e, s, _, _ = ac(E, fmax=100e9, n=100); g = 20*np.log10(abs(e/e[0])); m = score(tran(E, dt=.4e-12)["P"]); return m, g, 20*np.log10(abs(s[fr < 53.5e9]).max())
with ThreadPoolExecutor(5) as ex:
    for n, (m, g, s) in zip(V, ex.map(f, V)): print("%-16s" % n, "TD %.2f OMA %.2f ER %.2f OMA-TD %.2f S11 %.1f" % (m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"], s), "E/O 5,13,20,26,33,40,46,53,60,70:", g[[4, 12, 19, 25, 32, 39, 45, 52, 59, 69]].round(1), flush=True)
