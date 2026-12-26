"""link quality of one design with changes; usage: link.py D_TAG"""
from stab import *; D = get(sys.argv[1]); NS = D["NS"]; w = {**D, "nx2": [6 if v == 5 and i < NS else v for i, v in enumerate(D["nx2"])]}; old = dict(LBT=12.4e-12, Lgnd=0.)
V = {"before": (D, old), "nx2 5": (D, {}), "nx2 6": (w, {}), "nx2 6, Rbs 0": ({**w, "Rbs": 0.}, {}), "nx2 6, Rbs 7": ({**w, "Rbs": 7.}, {})}
def f(n):
    d, k = V[n]; r = tran(d, **k); s = score(r["P"], False); _, e, s11, _, _ = ac(d, n=80, **k); return "TD %.2f OMA %.2f diff %.2f S11 %.1f E/O at 54 GHz %.1f dB" % (s["TD"], s["OMA"], s["OMA"]-s["TD"], 20*np.log10(abs(s11[:27]).max()), 20*np.log10(abs(e[26]/e[2])))
os.environ["NG_INIT"] = ""
with ThreadPoolExecutor(5) as ex:
    for n, r in zip(V, ex.map(f, V)): print("%-14s" % n, r, flush=True)
