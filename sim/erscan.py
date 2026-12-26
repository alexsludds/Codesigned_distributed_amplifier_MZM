"""What does extinction ratio cost? Version 5 driver chip kept, junction shortened (light joins later, or lower fill) and main tap swept, nothing else re-tuned. erscan.py -> results/erscan.json"""
import json, os, sys; sys.argv = sys.argv[:1]
from tapscan0 import *; import deck
D0 = json.load(open("../results/P8d_g16.json")); G = [(dx, f, b) for dx, f in ((0, .907), (400, .907), (800, .907), (1200, .907), (1600, .907), (0, .75), (0, .6)) for b in (-.13, -.165, -.2)]
def go(q):
    dx, f, b = q; D = json.loads(json.dumps(D0)); D["xj"] += dx; D["F2"] = f; D["c"][1] = b
    try: r = o3(tran(D, dt=.4e-12)["P"]); return q, [r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], sum(s[0]*s[2] for s in deck.segs(D))/1e3]
    except Exception as e: return q, None
with ThreadPoolExecutor(int(os.environ.get("NP", 7))) as ex: R = list(ex.map(go, G))
json.dump(R, open("../results/erscan.json", "w"))
for q, r in R: print("light joins +%d um, fill %.2f, tap %.3f:" % q, "junction %.2f mm  relOMA-TDECQ %.2f  TDECQ %.2f relOMA %.2f ER %.1f" % (r[4], *r[:4]) if r else "no solution")
