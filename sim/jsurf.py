"""Response surface of the version 5 link to the junction: total phase efficiency K, total capacitance Ct, series resistance Rt (all relative to the version 4 junction at its length). Transistor level, independent TDECQ solver,
best of a few taps and drive levels per point; junction loss is left out (it only shifts OMA). jsurf.py run | fit -> results/jsurf.json"""
import sys, json, os, numpy as np, multiprocessing as mp
Q = [(0, 0, 0), (.25, 0, 0), (-.25, 0, 0), (0, .3, 0), (0, -.3, 0), (0, 0, .35), (0, 0, -.4), (.25, .3, 0), (.25, 0, .35), (0, .3, .35), (-.25, -.3, 0), (.25, -.3, .35), (.4, .4, .4), (.4, 0, 0), (0, 0, .7), (.2, .3, .7), (.4, .2, .7), (-.2, -.3, .5), (.2, -.2, -.3), (0, .55, 0), (.4, .55, .2), (.1, .1, .5), (.3, .15, .2), (.5, .3, .6)]
def point(q):
    import deck
    if not hasattr(deck, "_j0"): deck._j0 = deck._junc
    def w(*a): r = list(deck._j0(*a)); r[4] = r[4]*np.exp(q[0]); r[0] *= np.exp(q[1]); r[3] *= np.exp(q[2]); return tuple(r)
    deck._junc = w; from tapscan0 import tran, o3, loss
    D = json.load(open("../results/P6s.json")); c = D["c"]; best = None; l0 = loss(D)
    for s, B in ((1., (-.14, -.18, -.22)), (.85, (-.14, -.18, -.22)), (.72, (-.14, -.18))):
        for b in B:
            try: r = o3(tran({**D, "c": [c[0], b, c[2], c[3]]}, dt=.4e-12, scale=s)["P"])
            except Exception: r = None
            if r and (r["er"] > 3.5) and (best is None or r["oma_dB"]-r["tdecq"] > best[0]): best = (r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"]+l0, r["er"], b, s)
    return q, best
def basis(X): X = np.atleast_2d(X); a, b, c = X.T; return np.c_[np.ones(len(X)), a, b, c, a*a, b*b, c*c, a*b, a*c, b*c]
if __name__ == "__main__":
    if sys.argv[1] == "run":
        R = []
        with mp.get_context("spawn").Pool(int(os.environ.get("NP", 7)), maxtasksperchild=4) as p:
            for q, b in p.imap_unordered(point, Q): R.append((q, b)); print(q, b and [round(float(v), 3) for v in b], flush=True); json.dump(R, open("../results/jsurf_raw.json", "w"))
    R = [r for r in json.load(open("../results/jsurf_raw.json")) if r[1]]; X = np.array([r[0] for r in R]); y = np.array([r[1][2]-r[1][1] for r in R]); A = basis(X); w, *_ = np.linalg.lstsq(np.r_[A, .03*np.eye(10)], np.r_[y, np.zeros(10)+np.r_[.03*y[0], np.zeros(9)]], rcond=None); e = A@w-y; H = A@np.linalg.pinv(A); print("fit error rms %.3f dB, max %.3f, leave-one-out rms %.3f" % (e.std(), abs(e).max(), (e/(1-np.diag(H)).clip(.1)).std())); print(dict(zip("1 K C R KK CC RR KC KR CR".split(), w.round(3)))); json.dump(w.tolist(), open("../results/jsurf.json", "w"))
