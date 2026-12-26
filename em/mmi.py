"""O-band 1x2 (input) and 2x2 (output) multimode couplers in 220 nm SOI: effective-index 2-D eigenmode propagation, 1290-1330 nm. A first-pass design; 3-D FDTD is needed before tape-out. -> data/mmi.json"""
import numpy as np, json, os; from scipy.linalg import eigh; from scipy.optimize import brentq
H = os.path.dirname(os.path.abspath(__file__))
nsi = lambda l: np.sqrt(1+10.6684293*l*l/(l*l-.301516485**2)+.0030434748*l*l/(l*l-1.13475115**2)+1.54133408*l*l/(l*l-1104**2)); nox = lambda l: 1.4467
def slab(l, h=.22):
    k = 2*np.pi/l; a, b = nsi(l), nox(l); f = lambda n: k*np.sqrt(a*a-n*n)*h/2-np.arctan(np.sqrt((n*n-b*b)/(a*a-n*n))); return brentq(f, b+1e-6, a-1e-6)
def modes(l, prof, x):
    """TM-like in plane (E along x for TE polarisation): use the scalar form with the slab index"""
    k = 2*np.pi/l; h = x[1]-x[0]; n = len(x); A = np.diag((k*prof)**2-2/h**2)+np.diag(np.ones(n-1)/h**2, 1)+np.diag(np.ones(n-1)/h**2, -1); w, v = eigh(A); i = w > (k*nox(l))**2; w, v = w[i][::-1], v[:, i][:, ::-1]; return np.sqrt(w), v/np.sqrt((v**2).sum(0))
def T(l, W, L, y0s, ws, w1=1.1):
    """field transfer: inputs at y0s, outputs at ws (tapered port width w1), through a body of width W, length L"""
    x = np.arange(-W/2-1.5, W/2+1.5, .02); ne = slab(l); p = lambda c, w: np.where(abs(x-c) < w/2, ne, nox(l)); b, v = modes(l, p(0, W), x); po = lambda c: modes(l, p(c, w1), x)[1][:, 0]*1.; fix = lambda u: u*np.sign(u.sum())
    I = np.array([fix(po(c)) for c in y0s]); O = np.array([fix(po(c)) for c in ws]); return [(O@v)*np.exp(1j*b*q)@(v.T@I.T) for q in np.atleast_1d(L)]
if __name__ == "__main__":
    out = {}; LL = np.arange(4, 60, .1)
    for name, ins, W, d in (("mmi1x2", 1, 3., None), ("mmi2x2", 2, 3.6, None)):
        best = None
        for W in np.arange(2.8, 4.6, .2):
            for s in np.arange(W/6-.1, W/4+.12, .05):
                if 2*s-1.1 < .2 or s+.55 > W/2: continue
                I = [0.] if ins == 1 else [-s, s]; m = [np.array(T(l, W, LL, I, [-s, s])) for l in (1.295, 1.31, 1.325)]; pw = np.min([(abs(q[:, :, 0])**2).sum(1)-2*abs(abs(q[:, 0, 0])**2-abs(q[:, 1, 0])**2) for q in m], 0); i = pw.argmax()
                if best is None or pw[i] > best[0]: best = (pw[i], W, s, LL[i], [[(abs(q[i, j, 0])**2).round(4) for j in (0, 1)] for q in m], np.degrees(np.angle(m[1][i, 0, 0]/m[1][i, 1, 0])))
        print(name, "W %.2f um, ports at +/-%.2f um, L %.1f um; power bar/cross at 1295/1310/1325 nm" % best[1:4], best[4], "phase %.0f deg" % best[5]); out[name] = dict(W=round(best[1], 2), s=round(best[2], 3), L=round(float(best[3]), 2), w1=1.1)
    json.dump(out, open(H+"/../data/mmi.json", "w"), indent=1)
