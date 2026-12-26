"""What is each remaining limit worth? As-drawn design with one thing changed, transistor level, best of a few pre-cursor taps and drive levels (nothing else re-tuned). sens.py GROUP"""
import sys; G = sys.argv[1] if len(sys.argv) > 1 else "a"; sys.argv = sys.argv[:1]
import rx
if G == "serdes": rx.FTX = 70e9
import deck
if G == "metal": _p = deck.picq; deck.picq = lambda *a, **k: (lambda q: {**q, "Rdc": q["Rdc"]*.5, "R30": q["R30"]*.5})(_p(*a, **k))
if G in ("eff", "rs", "cj", "metal77", "all"):
    _j = deck._junc
    def _w(*a):
        r = list(_j(*a))
        if G == "eff": r[4] = r[4]*1.2
        if G == "rs": r[3] = r[3]*.6
        if G == "cj": r[0] = r[0]*.85
        return tuple(r)
    deck._junc = _w
if G in ("metal77", "all"): _p = deck.picq; deck.picq = lambda *a, **k: (lambda q: {**q, "Rdc": q["Rdc"]*.6, "R30": q["R30"]*.77})(_p(*a, **k))
if G == "all": rx.FTX = 70e9
from tapscan0 import *
D = asbuilt()
def sq(a): p = D["pitch"]; q = [round(x*a) for x in p[:7]]; return {**D, "pitch": q+p[7:], "xj": D["xj"]-(sum(p[:7])-sum(q))}
V = dict(a={"as drawn": (D, {}), "head pitch x0.8": (sq(.8), {}), "head pitch x0.6": (sq(.6), {}), "CTLEs at half bias": (D, dict(boost=.5)), "pillar and pad parasitics x0.3": (D, dict(LPIL=2.4e-12, CPADE=1.2e-15, CPADP=.8e-15, Lpin=2.4e-12, Cpin=4e-15)), "collector riser 15 to 7 pH": (D, dict(LRISE=7e-12)), "crossed C 1.7 fF at pillar": ({**D, "CXF": 1.7e-15, "dk": dict(LXF=25e-12, CXW=4e-15)}, {})}, serdes={"SerDes 70 GHz": (D, {})}, metal={"electrode loss x0.5": (D, {})}, eff={"junction 20 % more efficient": (D, {})}, rs={"junction series R x0.6": (D, {})}, cj={"junction C x0.85": (D, {})}, metal77={"copper, 2x thicker rails (R x0.77)": (D, {})}, all={"copper rails, SerDes 70 GHz, C 1.7 fF at pillar, small pads": ({**D, "CXF": 1.7e-15, "dk": dict(LXF=25e-12, CXW=4e-15)}, dict(LPIL=2.4e-12, CPADE=1.2e-15, CPADP=.8e-15, Lpin=2.4e-12, Cpin=4e-15))})[G]
def one(j):
    n, b, s = j; E, k = V[n]; c = D["c"]
    try: r = o3(tran({**E, "c": [c[0], b, c[2], c[3]]}, dt=.4e-12, scale=s, **k)["P"]); return n, b, s, r["tdecq"], r["oma_dB"], r["er"]
    except Exception as e: return n, b, s, 9., -9., 0.
J = [(n, b, s) for n in V for b, s in ((-.196, 1.), (-.15, 1.), (-.24, 1.), (-.17, .9), (-.196, .8))]; B = {}
with ThreadPoolExecutor(int(os.environ.get("NP", 5))) as ex:
    for r in ex.map(one, J):
        if r[0] not in B or r[4]-r[3] > B[r[0]][4]-B[r[0]][3]: B[r[0]] = r
for n, r in B.items(): E, k = V[n]; f, e, s, _, _ = ac(E, fmax=80e9, n=40, **k); g = 20*np.log10(abs(e/e[0])); print("%-32s OMA-TDECQ %.2f (TDECQ %.2f OMA %.2f ER %.1f, tap %.3f drive %.2f) | 53 GHz %.1f, 60 GHz %.1f dB, S11 %.1f" % (n, r[4]-r[3], r[3], r[4], r[5], r[1], r[2], np.interp(53, f/1e9, g), np.interp(60, f/1e9, g), 20*np.log10(abs(s[f <= 53.5e9]).max())), flush=True)
