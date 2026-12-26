"""What could an ideal distributed equaliser be worth? Same optical loss as drawn, linear driver, chosen electro-optic response and phase swing; taps, bias re-optimised for each case (no level table). bound.py"""
import json, sys, numpy as np, multiprocessing as mp, rx
from scipy.optimize import minimize
FL = 1.4545; T = lambda c: np.r_[c[:2], 1-abs(np.array(c)).sum(), c[2:]]
def H(kind):
    f = rx.FR/1e9; d = np.load("../results/nominal.npz"); fd = np.r_[0, d["f"]/1e9]; e = d["eo"]; g = np.r_[1, abs(e)/abs(e[0])]; p = np.r_[0, np.unwrap(np.angle(e))-np.angle(e[0])]; k = (fd > 2) & (fd < 40); z = np.polyfit(fd[k], p[k], 1); p = p-z[0]*fd-np.round(z[1]/np.pi)*np.pi; p[0] = p[1]*0; roll = lambda f0: np.where(f < f0, 1, np.exp(-((f-f0)/18)**2))
    if kind == "drawn": return np.where(f <= 100, np.interp(f, fd, g)*np.exp(1j*np.interp(f, fd, p)), 0)
    if kind == "drawn, flat phase": return np.where(f <= 100, np.interp(f, fd, g), 0)+0j
    if kind.startswith("flat"): return roll(float(kind.split()[1]))+0j
    if kind.startswith("peak"): b = float(kind.split()[1]); return 10**(b/20*np.minimum(f/53.125, 1.15)**2)*roll(62)+0j          # rising response, b dB at 53 GHz
def go(a):
    kind, sw = a; h = H(kind); best = None
    def P(x): ph = np.fft.irfft(rx.txspec(T(x[:4]))*h, rx.N)*sw*np.exp(x[5]); return 10**(-FL/10)*.5*(1+np.sin(ph-np.radians(x[4])))
    def J(z, full=False):
        x = z*np.array([.02, .05, .02, .01, 3, .1])+np.array([0, -.1, 0, 0, 1, 0])
        if x[5] > 0 or not -1 <= x[4] <= 12 or abs(x[:4]).sum() > .45: return 99. if not full else (9.,-9.,0.,x)
        p = P(x); v, o, _ = rx.rxdense(p, (-3, 0), 25) if not full else rx.rxdense(p); er = 10*np.log10(max(1.001, rx.settled(np.fft.irfft(np.fft.rfft(p)*rx.BE, rx.N), True))); r = v, 10*np.log10(max(o, 1e-4)), er; return (*r, x) if full else v-r[1]+3*max(0, 3.5-er)
    for s in ((0,)*6, (0, -1.5, 0, 0, 0, -1), (0, 1.5, 0, 0, 0, -.5)):
        r = minimize(J, np.array(s, float), method="Nelder-Mead", options=dict(maxfev=160, initial_simplex=np.vstack([s, np.array(s)+np.eye(6)*np.array([.7, .9, .7, .7, .7, -.9])])))
        if best is None or r.fun < best.fun: best = r
    return a, J(best.x, True)
if __name__ == "__main__":
    C = [(k, s) for s in (1.0, 1.25, 1.6) for k in ("drawn", "drawn, flat phase", "flat 40", "flat 53", "flat 70", "peak 3", "peak 6")]
    with mp.get_context("spawn").Pool(int(sys.argv[1])) as p:
        for (k, s), r in p.imap(go, C): print("%-18s peak phase +-%.2f rad | TDECQ %.2f OMA %.2f ER %.1f | OMA-TDECQ %.2f | taps %s bias %.1f" % (k, s, r[0]-.18, r[1], r[2], r[1]-r[0]+.18, r[3][:4].round(3), r[3][4]), flush=True)
