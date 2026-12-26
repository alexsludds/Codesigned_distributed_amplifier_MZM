"""Stability of the full assembly by kick test: every tail node and every collector gets a 1 ps current pulse (common-mode and differential patterns); the ring-down of all node voltages must decay.
usage: stab.py TAG   (results/TAG.json or layout/design.json when TAG = design)"""
import sys, json, numpy as np; from scipy.ndimage import gaussian_filter1d; from concurrent.futures import ThreadPoolExecutor; from deck import *
os.environ["NG_INIT"] = "option reltol=1e-4\n"          # the default tolerance can abort at the first step
FAST = dict(corner="bcs", T=0, k_r=.9, k_c=.9, VCAS=2.35*1.05, VBB=1.68, k_i=1.05)
def _ck(p): return calib((design2 if 'NS' in p else design)(p))[0]
def get(tag): return json.load(open(H+"/../layout/design.json")) if tag == "design" else json.load(open(H+f"/../results/{tag}.json")) if tag[:2] == "D_" else _ck(json.load(open(H+f"/../results/{tag}.json"))["p"])
def kick(D, mode, Tn=2.6e-9, **k):
    net, p, J, z = core(D, **k); N = D["N"]; sg = {"cm": (1, 1), "dm": (1, -1), "alt": (1, 1)}[mode]; o = [net, f"Vsp sp 0 {D.get('VBH', p['VBB'])}\nVsn sn 0 {D.get('VBH', p['VBB'])}\nRsp sp p0 50\nRsn sn n0 50"]
    for i in range(N):
        a = (-1)**i if mode == "alt" else 1; pl = lambda A: f"PULSE(0 {A:.4g} 100p 1p 1p 2p 1)"
        o += [f"Ikc{s}{i} 0 c{s}{i} {pl(a*q*3e-3)}\nIkb{s}{i} 0 b{s}{i} {pl(a*q*1e-3)}" for s, q in zip("pn", sg)]+([f"Ikt{i} 0 t{i} {pl(a*2e-3)}"] if mode != "dm" and i < D.get("NS", N) else [])
    v = [f"v({n}{s}{i})" for i in (0, N//2, N-1) for n in "cbmev" for s in "pn"] if False else [f"v({n}{s}{i})" for i in ((0, N//2, N-1) if D.get('NS', N) == N else (0, D['NS']//2, D['NS']-1, D['NS'], D['NS']+1, N-1)) for n in ("c", "b", "m", "e", "vb") for s in "pn"]
    d = run("\n".join(o), f"tran .4p {Tn}", v, post="linearize", timeout=600); t, V = d[:, 0], d[:, 1:]; pk = lambda a, b: np.ptp(V[(t > a) & (t < b)], 0).max(); w = [(.1e-9, .5e-9), (.8e-9, 1.2e-9), (Tn-1.2e-9, Tn-.8e-9), (Tn-.4e-9, Tn)]
    V = V-gaussian_filter1d(V, 15e-12/(t[1]-t[0]), axis=0, mode='nearest'); q = [pk(*x) for x in w]; i = np.ptp(V[t > Tn-.8e-9], 0).argmax(); y = V[t > Tn-.8e-9][:, i]; y = y-y.mean(); f = np.fft.rfftfreq(8*len(y), .4e-12); return q, f[abs(np.fft.rfft(y*np.hanning(len(y)), 8*len(y))).argmax()]/1e9, v[i]
if __name__ == "__main__":
    D = get(sys.argv[1]) if sys.argv[1] != "asbuilt" else __import__("final").asbuilt(); X = [(n, m, k) for n, k in (("typ", {}), ("fast", FAST), ("fast, CTLE boost x1.4", dict(FAST, boost=1.4)), ("fast, all base loops x1.6", dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=2.5e-12, LBT=10e-12)), ("typ, all base loops x1.6", dict(Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=2.5e-12, LBT=10e-12))) for m in ("cm", "dm", "alt")]
    with ThreadPoolExecutor(5) as ex:
        for (n, m, k), r in zip(X, ex.map(lambda x: kick(D, x[1], 1.6e-9, **x[2]), X)): q, f, v = r; print(f"{n:28s} {m:3s} ptp mV: first {q[0]*1e3:7.1f}  after 0.8 ns {q[1]*1e3:8.3f}  end {q[3]*1e3:8.4f}  {'NOT DECAYED' if q[3] > 1e-5 else 'decays'}  ({f:.0f} GHz at {v})", flush=True)
