import json, sys; from deck import *; from concurrent.futures import ThreadPoolExecutor
D = json.load(open("../results/D_qm2.json")); NS = D["NS"]; h = D["pitch"][:NS-1]
def mk(b, lt, **k): return {**D, "pitch": h+list(b), "Ltail": float(lt), **k}
V = {"A 1113 470 840 1030, 265": (mk((1113, 470, 840, 1030), 870, gst=265.), {}), "B same, CTLEs off": (mk((1113, 470, 840, 1030), 870, gst=265.), dict(boost=.02)), "C 1000 600 900 1000": (mk((1000, 600, 900, 1000), 820, gst=265.), {}), "D as A, gst 320": (mk((1113, 470, 840, 1030), 870, gst=320.), {}), "E as A, Cc x2": (mk((1113, 470, 840, 1030), 870, gst=265., Cc=2.1e-14), {}), "F as E, CTLEs off": (mk((1113, 470, 840, 1030), 870, gst=265., Cc=2.1e-14), dict(boost=.02)), "G E + boost 1.4": (mk((1113, 470, 840, 1030), 870, gst=265., Cc=2.1e-14), dict(boost=1.4)), "H 1200 500 1000 800": (mk((1200, 500, 1000, 800), 820, gst=265., Cc=2.1e-14), {}), "I E, off+4": (mk((1113, 470, 840, 1030), 870, gst=265., Cc=2.1e-14, off=4.2), {})}
def f(n):
    E, k = V[n]; fr, e, s, _, _ = ac(E, fmax=100e9, n=100, **k); g = 20*np.log10(abs(e/e[0])); m = score(tran(E, dt=.4e-12, **k)["P"]); return m, g, 20*np.log10(abs(s[fr < 53.5e9]).max())
with ThreadPoolExecutor(6) as ex:
    for n, (m, g, s) in zip(V, ex.map(f, V)): print("%-26s" % n, "TD %.2f OMA %.2f ER %.2f OMA-TD %.2f S11 %.1f" % (m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"], s), "E/O 5,13,20,26,33,40,46,53,60,70:", g[[4, 12, 19, 25, 32, 39, 45, 52, 59, 69]].round(1), "rip %.1f" % np.ptp(g[4:53]), flush=True)
