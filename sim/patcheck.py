"""does the level table hold on data it was not trained on? run with PATSEED=n: independent TDECQ with and without the table (same drawn design)"""
from tapscan0 import *; D = asbuilt()
def f(n):
    q = json.load(open(f"../results/{n}.json")); E = {**D, **{k: q.get(k) for k in ("c", "off", "lvp", "lut")}}; E["lvp"] = E["lvp"] or 0.; r = o3(tran(E, dt=.4e-12)["P"]); return n, "TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (r["tdecq"], r["oma_dB"], r["er"], r["oma_dB"]-r["tdecq"]) if r else "no solution"
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(f, ("L_as", "L_nolut")): print("pattern", rx.PS, *r, flush=True)
