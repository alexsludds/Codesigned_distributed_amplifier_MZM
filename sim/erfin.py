"""Independent TDECQ solver on optimiser results, main tap swept. erfin.py FILE.json ..."""
import json, os, sys; F = sys.argv[1:]; sys.argv = sys.argv[:1]
from tapscan0 import *; import deck
def go(a):
    f, b = a; D = json.load(open(f)); D["c"][1] += b
    r = o3(tran(D, dt=.4e-12)["P"]); return [r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], sum(s[0]*s[2] for s in deck.segs(D))/1e3, D["c"][1]] if r else None
G = [(f, b) for f in F for b in (-.02, 0., .02)]
with ThreadPoolExecutor(int(os.environ.get("NP", 7))) as ex:
    for a, r in zip(G, ex.map(go, G)): print("%-24s" % os.path.basename(a[0]), "tap %.3f  relOMA-TDECQ %.3f TDECQ %.2f relOMA %.2f ER %.1f junction %.2f mm" % (r[5], *r[:5]) if r else "none", flush=True)
