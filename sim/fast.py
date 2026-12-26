"""fast corner: time step, ringing, supplies, Tx re-tuning"""
from final import *; D = asbuilt(); c = D["c"]; F0 = CORN["fast"]
V = {"fast dt.3": (D, F0, .3), "fast dt.2": (D, F0, .2), "fast, nominal supplies": (D, dict(corner="bcs", T=0, k_r=.9, k_c=.9), .3), "fast lvp 0": ({**D, "lvp": 0.}, F0, .3), "fast c-1 -.12": ({**D, "c": [c[0], -.12, c[2], c[3]]}, F0, .3), "fast c-1 -.27": ({**D, "c": [c[0], -.27, c[2], c[3]]}, F0, .3)}
def one(v):
    d, k, h = v; r = tran(d, dt=h*1e-12, **k); z = abs(np.fft.rfft(r["dphi"])); f = rx.FR/1e9; b = (f > 75) & (f < 110); return r["P"], (z[b]**2).sum()**.5/(z[(f > 1) & (f < 53)]**2).sum()**.5, f[b][z[b].argmax()], r["dphi"].min(), r["dphi"].max()
with ThreadPoolExecutor(4) as ex:
    for n, (P, a, fp, lo, hi) in zip(V, ex.map(one, V.values())): m = score(P); print("%-24s TD %.2f OMA %.2f ER %.2f | 75-110 GHz content %.3f peak at %.0f GHz, phase %.2f..%.2f" % (n, m["TD"], m["OMA"], m["ER"], a, fp, lo, hi), flush=True)
