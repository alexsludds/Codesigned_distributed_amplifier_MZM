"""Would larger / harder peaking CTLE stations help? As-drawn design, transistor level; every variant gets its own 4 Tx taps and optical bias (found on the linearised phase, then re-simulated), independent TDECQ solver.
usage: ctlesize.py OUT NAME...   (no names: all)"""
from tapscan0 import *; import time
from scipy.optimize import minimize
B = asbuilt(); NS, N = B["NS"], B["N"]; WTD = 1.15
def var(size=2, cc=None, cz=1., re=1.):
    """size: input fingers per side (bias, Rz, Cz, RE scale with it); cc: coupling capacitor against the drawn one; cz, re: against the drawn value per unit"""
    D = {**B, "nx1": list(B["nx1"]), "nx2": list(B["nx2"]), "I": list(B["I"]), "RT": list(B["RT"]), "Cz": list(B["Cz"]), "REl": list(B["REl"])}; r = size/2
    for i in range(NS, N): D["nx1"][i] = size; D["nx2"][i] = max(2, round(size*2/3)); D["I"][i] *= r; D["RT"][i] /= r; D["Cz"][i] *= cz; D["REl"][i] *= re
    D["Cc"] = B["Cc"]*(cc or r); return D
V = {"drawn": var(), "Cc x2": var(cc=2.), "Cz x2": var(cz=2.), "size x1.5": var(3), "size x2": var(4), "size x3": var(6), "size x2 Cz x.5": var(4, cz=.5), "size x2 RE x2": var(4, re=2.), "size x2 Cc x1": var(4, cc=1.)}
Hf = lambda c: (lambda t: sum(a*np.exp(-2j*np.pi*rx.FR*(k-2)*rx.TS) for k, a in enumerate(t))/peak(t))(np.r_[c[:2], 1-abs(np.array(c)).sum(), c[2:]])
def peak(t): y = rx.LV+np.asarray(B["lut"])[np.roll(rx.IX, 1), rx.IX]; return max(1., abs(sum(a*np.roll(y, k-2) for k, a in enumerate(t))).max())
def go(n):
    t0 = time.time(); D = V[n]; ls = 10**(-loss(D)/10); k = {}; P = lambda ph, off: ls*.5*(1+np.sin(ph-np.radians(off))); out = {}
    f, e, s, _, _ = ac(D, fmax=100e9, n=100); g = 20*np.log10(abs(e)); ec = 20*np.log10(abs(ac(D, "c", fmax=160e9, n=160)[1])); q = dc(D); out.update(g1=g[0], g53=g[52]-g[0], g53abs=g[52], S11=20*np.log10(abs(s[:54]).max()), ripple=np.ptp(g[4:53]), cmpk=ec.max(), mA=1e3*sum(q["I"]), PW=1e3*(D["VTT"]*q["itt"]+2.35*q["icas"]+1.6*q["ibb"]))
    r = tran(D, dt=.4e-12); X = np.array(D["c"]+[D["off"]]); res = []
    for it in range(3):
        o = o3(r["P"]); res.append((WTD*o["tdecq"]-o["oma_dB"], float(o["tdecq"]), float(o["oma_dB"]), float(o["er"]), X.tolist())) if o else None
        if it == 2: break
        F = np.fft.rfft(r["dphi"]-r["dphi"].mean()); m0 = r["dphi"].mean(); H0 = Hf(X[:4]); sc = np.array([.02, .04, .02, .01, 2.])
        def J(z):
            x = X+z*sc
            if abs(x[1]) > .3 or not 0 <= x[4] <= 10: return 99.
            p = P(np.fft.irfft(F*Hf(x[:4])/H0, rx.N)+m0, x[4]); v, om, _ = rx.rxdense(p, (-3, 0), 25); er = 10*np.log10(max(1.001, rx.settled(np.fft.irfft(np.fft.rfft(p)*rx.BE, rx.N), True))); return WTD*v-10*np.log10(max(om, 1e-4))+3*max(0, 3.6-er)
        z = minimize(J, np.zeros(5), method="Nelder-Mead", options=dict(maxfev=70, initial_simplex=np.vstack([np.zeros(5), np.eye(5)*.6]))).x; X = X+z*sc; r = tran({**D, "c": X[:4].tolist(), "off": float(X[4])}, dt=.4e-12)
    b = min(res); out.update(TD0=res[0][1], OMA0=res[0][2], TD=b[1], OMA=b[2], ER=b[3], x=b[4], s=time.time()-t0); return {a: v if a == "x" else float(v) for a, v in out.items()}
if __name__ == "__main__":
    import multiprocessing as mp; nm = sys.argv[2:] or list(V); R = {}
    with mp.get_context("spawn").Pool(min(7, len(nm)), maxtasksperchild=1) as pool:
        J_ = {n: pool.apply_async(go, (n,)) for n in nm}
        for n, j in J_.items():
            try: R[n] = q = j.get()
            except Exception as e: print("%-16s" % n, "failed:", str(e)[-200:], flush=True); continue
            print("%-16s same Tx: %.2f / %.2f = %.2f | re-tuned TDECQ %.2f OMA %.2f ER %.1f sum %.2f | E/O dc %.1f dB, 53 GHz %.1f, ripple %.1f, S11 %.1f, CM peak %.1f | %.0f mA %.0f mW | %.0f s" % (n, q["TD0"], q["OMA0"], q["OMA0"]-q["TD0"], q["TD"], q["OMA"], q["ER"], q["OMA"]-q["TD"], q["g1"], q["g53"], q["ripple"], q["S11"], q["cmpk"], q["mA"], q["PW"], q["s"]), flush=True); json.dump(R, open(f"../results/{sys.argv[1]}.json", "w"), indent=1)
