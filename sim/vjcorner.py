"""Lowest junction voltage with data in the corners that swing most, and power -> stdout"""
import sys; sys.argv = sys.argv[:1]
from tapscan0 import *; from abt import *; import final
D = asbuilt(); IQ = sum(dc(D)["I"][:D["NS"]]); C = {"typ": {}, "fast": final.CORN["fast"], "cold": final.CORN["cold"], "hbt_bcs": final.CORN["hbt_bcs"]}
def go(a):
    n, va, s = a; k = dict(C[n]); d = {**D, "Va": va}; d = biasab(d, IQ, **k) if k else d; r = tran(d, dt=.4e-12, scale=s, **k); q = o3(r["P"]); return a, r["vj"][0]-va, r["vj"][1]-va, q["oma_dB"]-q["tdecq"]
G = [("typ", D["Va"], 1.), ("fast", D["Va"], 1.), ("fast", D["Va"], .85), ("cold", D["Va"], 1.), ("hbt_bcs", D["Va"], 1.), ("typ", 1.9, 1.)]
with ThreadPoolExecutor(6) as ex:
    for (n, va, s), a, b, q in ex.map(go, G): print("%-8s VA %.2f drive x%.2f: junction %.2f .. %.2f V, relOMA-TDECQ %.2f" % (n, va, s, a, b, q))
m = final.meas(D, {}); print("power %.0f mW quiescent" % (m["PW"]*1e3))
