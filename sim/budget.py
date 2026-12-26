"""Where the dB go: transistor-level phase waveforms of the drawn design, replayed with more phase per volt, less optical loss, a faster junction. results/budget.json"""
import deck, json; from off3 import *
def runs():
    J = {}; c = D["c"]
    for c1 in (-.25, -.20, -.15, -.10): J[c1] = {**D, "c": [c[0], c1, .02, 0.]}
    with ThreadPoolExecutor(3) as ex: return dict(zip(J, ex.map(lambda d: tran(d, dt=.4e-12)["dphi"], J.values())))
def light(ph, k, L, off): return 10**(-L/10)*.5*(1+np.sin(k*ph-np.radians(off)))
def best(W, k, L, ertgt=3.5):
    """best Tx tap / bias for OMA-TDECQ with TDECQ below 2 dB; quick receiver for the search, independent solver for the result"""
    b = None
    for c1, ph in W.items():
        for off in (0, 4, 8):
            m = score(light(ph-ph.mean(), k, L, off), False)
            if m["TD"] < 2.4 and m["ER"] > ertgt and (b is None or m["OMA"]-m["TD"] > b[0]): b = (m["OMA"]-m["TD"], c1, off)
    if b is None: return None
    q = o3(light(W[b[1]]-W[b[1]].mean(), k, L, b[2])); return (*[float(q[a]) for a in ("tdecq", "oma_dB", "er")], *b[1:]) if q else (np.nan, np.nan, np.nan, *b)
if __name__ == "__main__":
    L0 = loss(D); S = segs(D); f = sum(q[0]*q[2] for q in S)*1e-4; Ld = (LOSS-LPAS)*D["NJ"]*f; print("loss %.2f dB = doping %.2f + undoped rib %.2f" % (L0, Ld, L0-Ld)); W = runs(); R0 = deck.RSJ
    ph = W[-.25]; lv = rx.LV; print("phase swing: peak-peak %.2f rad, settled 0-to-3 step %.2f rad" % (np.ptp(ph), abs(rx.settled(np.fft.irfft(np.fft.rfft(ph)*rx.BE, rx.N)))))
    deck.RSJ = R0*.3; Wr = runs(); deck.RSJ = R0
    P = {}
    for n, w, k, L in [("today", W, 1, L0)]+[(f"phase x{k}", W, k, L0) for k in (1.25, 1.5, 2, 2.5)]+[("doping loss halved", W, 1, L0-Ld/2), ("all arm loss 0.4 dB", W, 1, .4), ("junction Rs x0.3", Wr, 1, L0), ("two passes: phase x2, loss x2", W, 2, 2*L0), ("phase x1.5, doping loss x1.5", W, 1.5, L0+Ld/2), ("phase x1.5 + Rs x0.3", Wr, 1.5, L0), ("phase x1.5, Rs x0.3, loss 1.2", Wr, 1.5, 1.2), ("phase x2, loss 0.4 dB", W, 2, .4)]:
        q = best(w, k, L); P[n] = q; print("%-32s TDECQ %.2f OMA %.2f ER %.1f  OMA-TDECQ %.2f  (c-1 %.2f, off %d)" % (n, *q[:3], q[1]-q[0], q[3], q[4]) if q else (n, "none"), flush=True)
    json.dump(P, open("../results/budget.json", "w"), indent=1)
