"""Gradient of the transistor-level score (OMA - TDECQ, independent solver) to the junction properties at the version 5 baseline. jsens.py base|k|rs|cj|len"""
import sys; G = sys.argv[1]; sys.argv = sys.argv[:1]
import deck; _j = deck._junc; S = dict(k=(4, 1.12), rs=(3, .7), cj=(0, .8))
if G in S:
    def _w(*a): r = list(_j(*a)); i, x = S[G]; r[i] = r[i]*x; return tuple(r)
    deck._junc = _w
from tapscan0 import *
D = json.load(open(os.environ.get("BASE", "../results/P6s.json"))); c = D["c"]
def one(j):
    b, s, o = j
    try: r = o3(tran({**D, "c": [c[0], b, c[2], c[3]], "off": o}, dt=.4e-12, scale=s)["P"]); return r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], b, s, o
    except Exception as e: return (-99.,)*7
with ThreadPoolExecutor(int(os.environ.get("NP", 2))) as ex: R = sorted(ex.map(one, [(b, s, D["off"]) for b, s in ((-.12, 1.), (-.15, 1.), (-.18, 1.), (-.21, 1.), (-.15, .9), (-.18, .9), (-.21, .9))]))[::-1]
print("%-5s %.3f (TDECQ %.2f OMA %.2f ER %.1f, tap %.3f drive %.2f)" % (G, *R[0][:6]), "loss %.2f dB, C %.0f fF/mm Rs %.2f, active %.2f mm" % (loss(D), junc(D)[0]*1e15, junc(D)[3], sum(q[0]*q[2] for q in segs(D))*1e-3), flush=True)
