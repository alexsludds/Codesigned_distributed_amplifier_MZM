"""Lowest and highest junction voltage with data, and relOMA-TDECQ, against the anode voltage. vjscan.py FILE.json"""
import json, os, sys; F = sys.argv[1]; sys.argv = sys.argv[:1]
from tapscan0 import *
def go(v): D = json.load(open(F)); D["Va"] = v; r = tran(D, dt=.4e-12); q = o3(r["P"]); return v, r["vj"][0]-v, r["vj"][1]-v, q["oma_dB"]-q["tdecq"], q["er"]
D = json.load(open(F)); print("Vc", D["Vc"])
with ThreadPoolExecutor(7) as ex:
    for r in ex.map(go, (1.7, 1.85, 2., 2.1, 2.2, D["Va"], 2.4)): print("VA %.2f: junction %.2f .. %.2f V reverse, relOMA-TDECQ %.3f, ER %.1f" % r)
