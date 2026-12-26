"""Transmitter settings at transistor level: 4 taps, optical bias and the SerDes level table LUT[previous symbol][this symbol] (odd symmetry: 8 free entries, limited to +-LMAX of the outer level).
Each round takes the derivative of the modulator phase against every setting from transistor transients, optimises on that linear model, and re-measures. usage: lut.py D.json|asbuilt OUT.json ROUNDS [nolut]"""
import json, sys, os, multiprocessing as mp
if __name__ == "__main__": sys.argv, A = [sys.argv[0]], sys.argv
from tapscan0 import *
LMAX = float(os.environ.get("LMAX", .06)); W = float(os.environ.get("WTD", 1.15)); IDX = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1)]          # (previous, this)
def table(v):
    T = np.zeros((4, 4))
    for (a, b), x in zip(IDX, v): T[a, b] = x; T[3-a, 3-b] = -x
    return T
def put(D, x): return {**D, "c": [float(v) for v in x[:4]], "off": float(np.clip(x[4], 0, 10)), "lvp": 0., "lut": table(x[5:]).tolist()}
def get(D): L = np.array(D["lut"]) if D.get("lut") else np.zeros((4, 4)); v = np.array([L[a, b] for a, b in IDX]); v[4:] -= D.get("lvp", 0.); return np.r_[D["c"], D["off"], np.clip(v, -LMAX, LMAX)]
def cost(m): return W*m["TD"]-m["OMA"]+3*max(0, 3.6-m["ER"])
def lin(x):
    d = x-X0; ph = PH0+G@np.r_[d[:4], d[5:]]; P = K_*.5*(1+np.sin(ph-np.radians(np.clip(x[4], 0, 10)))); q = rx.rxdense(P, (-3, -1, 0), 30); z = np.fft.irfft(np.fft.rfft(P)*rx.BE, rx.N); return cost(dict(TD=q[0], OMA=10*np.log10(max(q[1], 1e-4)), ER=10*np.log10(max(1.001, rx.settled(z, True)))))
def setg(*a): global X0, PH0, G, K_; X0, PH0, G, K_ = a
SG = np.array([.01, .02, .01, .005, 1.]+[.01]*8); ST = np.array([.01, .02, .01, .005]+[.012]*8)
def main():
    global X0, PH0, G, K_
    D = __import__("final").asbuilt() if A[1] == "asbuilt" else json.load(open(A[1])); D = D.get("D", D); lut = len(A) < 5; x = get(D); x[5:] *= lut; K_ = 10**(-loss(D)/10); rad = 1.; best = None; g = np.random.default_rng(1); free = np.r_[np.ones(5), np.full(8, float(lut))]
    ph = lambda v: tran(put(D, v), dt=.4e-12)["dphi"]; val = lambda p, v: score(K_*.5*(1+np.sin(p-np.radians(np.clip(v[4], 0, 10)))), True)
    n = 12 if lut else 4; ix = lambda i: i if i < 4 else i+1
    for t in range(int(A[3])):
        V = [x]
        for i in range(n): e = np.zeros(13); e[ix(i)] = ST[i]*(-1 if x[ix(i)] > 0 and i >= 4 else 1); V.append(x+e)
        ex = ThreadPoolExecutor(7); R = list(ex.map(ph, V)); ex.shutdown(wait=True); m = val(R[0], x)          # no live threads when the search forks
        print(t, "transistor TD %.2f OMA %.2f ER %.2f sum %.2f" % (m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"]), x[:5].round(3), "LUT %", (100*x[5:]).round(1), flush=True)
        if best is None or cost(m) < best[0]:
            best = (cost(m), m, x.copy()); X0, PH0 = x.copy(), R[0]; G = np.zeros((len(PH0), 12))
            for i in range(n): G[:, i] = (R[i+1]-PH0)/(V[i+1]-x)[ix(i)]
        else: rad *= .5                                          # worse than predicted: search again around the best point with half the step
        if t == int(A[3])-1: break
        with mp.get_context("spawn").Pool(6, setg, (X0, PH0, G, K_)) as pool:            # (mu, lambda) search on the linear model inside a trust region
            c = X0.copy(); s = SG*free*rad; bl = (lin(c), c)
            for k in range(26):
                Q = [c+s*g.normal(size=13) for _ in range(36)]
                for q in Q: q[:] = np.clip(q, X0-3*SG*rad, X0+3*SG*rad); q[5:] = np.clip(q[5:], -LMAX, LMAX); q[4] = np.clip(q[4], 0, 10)
                f = pool.map(lin, Q, chunksize=3); o = np.argsort(f); c = np.average([Q[i] for i in o[:9]], 0, weights=np.linspace(2, .3, 9)); s = s*.93
                if f[o[0]] < bl[0]: bl = (f[o[0]], Q[o[0]])
        x = bl[1]; print("   linear model predicts", round(cost(best[1]), 3), "->", round(bl[0], 3), flush=True)
    r = o3(tran(put(D, best[2]))["P"]); print("INDEPENDENT", "TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (r["tdecq"], r["oma_dB"], r["er"], r["oma_dB"]-r["tdecq"])); json.dump(put(D, best[2]), open(A[2], "w"), indent=1)
if __name__ == "__main__": main()
