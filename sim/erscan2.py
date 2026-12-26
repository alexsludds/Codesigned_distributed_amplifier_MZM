"""Shorter modulators with a new driver chip: CTLE stations moved closer together, rail widths left at their positions relative to the stations. erscan2.py -> results/erscan2.json, results/E_f*.json (start files)"""
import json, os, sys; sys.argv = sys.argv[:1]
from tapscan0 import *; import deck
D0 = json.load(open("../results/P8b.json")); n = D0["NS"]-1; T = (827, 450); G = [(f, lt, b) for f in (1., .8, .65, .5) for lt in T for b in (-.15, -.185)]
def mk(f, lt, b):
    D = json.loads(json.dumps(D0)); hd = D["exh"]+sum(D["pitch"][:n]); s0 = D["exh"]+sum(D["pitch"]); D["pitch"] = D["pitch"][:n]+[max(385, round(p*f)) for p in D["pitch"][n:]]; s1 = D["exh"]+sum(D["pitch"]); w = D["wk"]; xk = np.linspace(0, s0+D["Ltail"], len(w)); x1 = np.linspace(0, s1+lt, len(w))
    D["wk"] = [float(np.interp(x if x < hd else hd+(x-hd)*(s0+D["Ltail"]-hd)/(s1+lt-hd), xk, w)) for x in x1]; D["Ltail"] = float(lt); D["c"][1] = b; return D
def go(q):
    D = mk(*q)
    try: r = o3(tran(D, dt=.4e-12)["P"]); return q, [r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], sum(s[0]*s[2] for s in deck.segs(D))/1e3]
    except Exception as e: return q, None
with ThreadPoolExecutor(int(os.environ.get("NP", 7))) as ex: R = list(ex.map(go, G))
json.dump(R, open("../results/erscan2.json", "w"))
for q, r in R: print("spacing x%.2f, tail %d um, tap %.3f:" % q, "junction %.2f mm  relOMA-TDECQ %.2f  TDECQ %.2f relOMA %.2f ER %.1f" % (r[4], *r[:4]) if r else "no solution")
for f in (.8, .65, .5): q = max((x for x in R if x[1] and x[0][0] == f), key=lambda x: x[1][0])[0]; json.dump(mk(*q), open(f"../results/E_f{int(100*f)}.json", "w"), indent=1); print(f, q)
