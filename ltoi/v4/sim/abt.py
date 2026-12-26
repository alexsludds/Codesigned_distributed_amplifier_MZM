"""Class-AB head at transistor level against the class-A one. abt.py"""
from tapscan0 import *
B = {**(json.load(open("../results/P1.json")) if os.path.exists("../results/P1.json") else {**asbuilt(), "CXF": 3e-15})}; NS = B["NS"]; IA = sum(B["I"][:NS])
def mk(q, re, c1=None, vch=2.35, **k):
    D = json.loads(json.dumps(B)); D["REl"] = [r*re if i < NS else r for i, r in enumerate(D["REl"])]; D["Cz"] = [c/re**.5 if i < NS else c for i, c in enumerate(D["Cz"])]; D["VCH"] = vch; D.update(k)
    if c1 is not None: D["c"][1] = c1
    return biasab(D, q*IA)
def f(D, **k):
    N = D["N"]; r = tran(D, dt=.4e-12, probes=[f"v(c{s}{i})" for i in range(N) for s in "pn"]+[f"v(m{s}{i})" for i in range(N) for s in "pn"]+["i(vtt)"], **k); o = o3(r["P"]); i = r["t"] > 300e-12; x = r["x"][i]; c, v = x[:, :2*N], x[:, 2*N:4*N]; _, e, s, _, _ = ac(D, fmax=90e9, n=45, **k); g = 20*np.log10(abs(e/e[0])); q = dc(D, **k)
    return dict(TD=o["tdecq"] if o else 9, OMA=o["oma_dB"] if o else -9, ER=o["er"] if o else 0, S11=20*np.log10(abs(s[:27]).max()), g53=np.interp(53, np.arange(2, 91, 2), g), pp=np.ptp(r["dphi"]), vce=(c-v).max(), vmin=(c-v).min(), Iq=1e3*q["itt"], Iavg=1e3*abs(np.trapezoid(x[:, -1], r["t"][i])/np.ptp(r["t"][i])))
def go(a): 
    try: D = mk(*a[0], **a[1]); return D, f(D)
    except Exception as e: return None, str(e)[-150:]
fmt = lambda q: "TDECQ %.2f OMA %.2f sum %.2f ER %.1f | S11 %.1f, 53 GHz %.1f dB, phase %.2f rad | VCE cascode %.2f..%.2f V | supply current quiescent %.0f, average %.0f mA" % (q["TD"], q["OMA"], q["OMA"]-q["TD"], q["ER"], q["S11"], q["g53"], q["pp"], q["vmin"], q["vce"], q["Iq"], q["Iavg"]) if isinstance(q, dict) else q
if __name__ == "__main__":
    V = [((q, re), {}) for q, re in ((.7, .9), (.5, .9), (.7, 1.3))]
    with ThreadPoolExecutor(4) as ex:
        a = ex.submit(f, B); R = list(ex.map(go, V)); print("class A       ", fmt(a.result()))
        for v, (D, q) in zip(V, R): print("AB I x%.1f RE x%.1f"%v[0], fmt(q), "VBH %.3f"%D["VBH"] if D else "", flush=True)
