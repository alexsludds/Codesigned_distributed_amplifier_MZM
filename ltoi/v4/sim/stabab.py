"""Stability of the class-AB design by kick test, each corner re-biased by the replica mirror, crossing wires included. stabab.py FILE.json [SHARD OF]"""
import sys; A = sys.argv[:]; sys.argv = sys.argv[:1]
from stab import *; import multiprocessing as mp
D = __import__("final").asbuilt() if A[1] == "asbuilt" else json.load(open(A[1])); W = {} if D.get("dk") else dict(LXF=25e-12, CXW=5e-15); LP = dict(Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=2.5e-12, LBT=10e-12); L13 = dict(Rcb=.85, Lcb=3.64e-12, Lcbk=6.5e-12, Rcbk=1.5, Lgnd=1.85e-12, LBT=9e-12)          # x1.3: the rule for sign-off in the fast corner; x1.6 is the rule in the typical corner
IQ = float(os.environ.get("IQ", 0)) or sum(dc(D)["I"][:D["NS"]])
C = {"typ": {}, "fast": FAST, "fast, CTLE x1.4": dict(FAST, boost=1.4), "fast, base loops x1.6": dict(FAST, **LP), "typ, base loops x1.6": LP, "fast, emitter ground L x4": dict(FAST, Lge=8e-12), "fast, cross C x1.4": dict(FAST, CX_=1.4), "fast, supply 100 pH": dict(FAST, Lsup=100e-12), "fast, base loops x1.3": dict(FAST, **L13), "fast, loops x1.3, cross x1.15": dict(FAST, CX_=1.15, **L13)}
def go(a):
    n, m = a; k = dict(C[n]); d = dict(D); d["CXF"] = D["CXF"]*k.pop("CX_", 1.); d = biasab(d, IQ, **{**W, **k})
    try: q, f, v = kick(d, m, 1.6e-9, **{**W, **k})
    except Exception as e: return a, None, str(e)[-150:]
    return a, q, f"{f:.0f} GHz at {v}"
if __name__ == "__main__":
    X = [(n, m) for n in C for m in ("cm", "dm", "alt")]; X = X[int(A[2])::int(A[3])] if len(A) > 3 else X
    with ThreadPoolExecutor(int(os.environ.get("NP", 6))) as ex:
        for (n, m), q, t in ex.map(go, X): print(f"{n:30s} {m:3s}", f"ptp mV first {q[0]*1e3:7.1f}, 0.8 ns {q[1]*1e3:8.3f}, end {q[3]*1e3:9.4f} {'NOT DECAYED' if q[3] > 1e-5 else 'decays'}" if q else "failed", f"({t})", flush=True)
