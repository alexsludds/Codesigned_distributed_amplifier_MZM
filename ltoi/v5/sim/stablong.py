"""flagged stability cases over a long window: ring-down split into above and below ~10 GHz. usage: stablong.py [ns]"""
from stab import *; import stab; Tn = float(sys.argv[1])*1e-9 if len(sys.argv) > 1 else 5e-9; D = __import__("final").asbuilt(); LOOP = dict(Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=2.5e-12, LBT=10e-12)
R0 = stab.run
X = [("typ", "cm", {}), ("typ", "dm", {}), ("fast", "cm", FAST), ("typ x1.6", "cm", LOOP), ("typ x1.6", "dm", LOOP), ("fast x1.6", "cm", {**FAST, **LOOP})]
def full(x):
    n, m, k = x; N = D["N"]; loc = {}
    def cap(net, *a, **kk): d = R0(net, *a, **kk); loc["d"] = d; return d
    import types; g = dict(stab.__dict__); g["run"] = cap; types.FunctionType(stab.kick.__code__, g, "kick", stab.kick.__defaults__)(D, m, Tn, **k); d = loc["d"]; t, V = d[:, 0], d[:, 1:]; dt = t[1]-t[0]; from scipy.ndimage import gaussian_filter1d; V = V-V[-1]; lo = gaussian_filter1d(V, 15e-12/dt, axis=0, mode='nearest'); hi = V-lo          # 15 ps sigma: 10 GHz corner
    e = [.5e-9, 1e-9, 1.5e-9, 2.5e-9, 3.5e-9, Tn-.2e-9]; pp = lambda A, c: 1e3*np.ptp(A[(t > c-.15e-9) & (t < c+.15e-9)], 0).max(); return n, m, "ptp in 0.3 ns, mV | >10 GHz:", " ".join("%.5f" % pp(hi, c) for c in e), "| <10 GHz:", " ".join("%.5f" % pp(lo, c) for c in e)
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(full, X): print(*r, flush=True)
