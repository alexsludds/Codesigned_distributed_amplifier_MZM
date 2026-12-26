"""Verification of a class-AB head design (independent 802.3dj TDECQ solver). linkchk.py asbuilt|FILE.json nominal | corners [SHARD OF] | pattern (with PATSEED=n) | mirror
every corner is re-biased by the replica mirror to the nominal quiescent head current; wiring of the crossed capacitors comes from the design file ("dk")"""
import sys; A = sys.argv[:]; sys.argv = sys.argv[:1]
from abt import *
D = asbuilt() if A[1] == "asbuilt" else json.load(open(A[1])); W = json.loads(os.environ.get("KW", "{}")); IQ = sum(dc(D, **W)["I"][:D["NS"]]); OUT = "../results/si_" if A[1] == "asbuilt" else A[1].replace(".json", "_")
def corner(k): k = dict(k); s = k.pop("scale", 1.); return f(biasab(D, IQ, **{**W, **k}) if k and D.get("VBH") else D, **{**W, **k, "scale": s})
def safe(k):
    try: return corner(k)
    except Exception as e: return "FAILED "+str(e)[-120:]
def mirror():
    """the mirror as drawn (2-finger replica, beta helper, 1 kohm bleeder) in place of the ideal base-bias source: reference current for the design head current, then the full eye"""
    R4 = 4*sum(D["REl"][1:D["NS"]])/(D["NS"]-1)/(8/6); lo, hi = 1e-3, 4e-3
    for _ in range(8): m = (lo+hi)/2; c = sum(dc(D, **W, REP=m, RTH=R4)["I"][:D["NS"]]); lo, hi = (m, hi) if c < IQ else (lo, m)
    print("replica resistor %.1f ohm, IREF %.2f mA for %.0f mA in the head" % (R4, 1e3*m, 1e3*IQ), flush=True)
    for n, k in (("fixed IREF, 0 C", dict(T=0)), ("fixed IREF, 100 C", dict(T=100)), ("fixed IREF, fast HBT", dict(corner="bcs")), ("fixed IREF, slow HBT", dict(corner="wcs")), ("fixed IREF, R +10 %", dict(k_r=1.1)), ("fixed IREF, R -10 %", dict(k_r=.9))): print("%-22s head current %.0f mA" % (n, 1e3*sum(dc(D, **W, REP=m, RTH=R4, **k)["I"][:D["NS"]])), flush=True)
    for n, k in (("eye, fixed IREF, 0 C", dict(T=0)), ("eye, fixed IREF, 100 C", dict(T=100)), ("eye, fixed IREF, slow", CORN["slow"]), ("eye, fixed IREF, fast", CORN["fast"])): print("%-22s" % n, fmt(f(D, **W, REP=m, RTH=R4, **k)), flush=True)
    print("eye with the mirror  ", fmt(f(D, **W, REP=m, RTH=R4)), flush=True)
if __name__ == "__main__":
    if A[2] == "mirror": mirror(); sys.exit()
    if A[2] == "nominal": V = {"typ": {}, "emitter ground L x3": dict(Lge=6e-12), "wire 40 pH, 8 fF": dict(LXF=40e-12, CXW=8e-15), "stations off": dict(boost=.02)}
    if A[2] == "corners":
        V = {n: k for n, k in CORN.items() if n != "typ"}; V.update({"fast, drive x0.85": dict(CORN["fast"], scale=.85), "fast, drive x0.75": dict(CORN["fast"], scale=.75)})
        if len(A) > 3: V = dict(list(V.items())[int(A[3])::int(A[4])]); A[2] += "_"+A[3]
    if A[2] == "pattern": V = {"pattern %s" % rx.PS: {}}; A[2] += str(rx.PS)
    print("head quiescent %.0f mA, VBH %.3f, CXF %.2f fF, Rbs %.1f" % (1e3*IQ, D.get("VBH") or 0, D.get("CXF", 0)*1e15, D["Rbs"]), flush=True); R = {}
    with ThreadPoolExecutor(int(os.environ.get("NP", 3))) as ex:
        for n, q in zip(V, ex.map(safe, V.values())): print("%-20s" % n, fmt(q), flush=True); R[n] = {a: float(b) for a, b in q.items()} if isinstance(q, dict) else q
    json.dump(R, open(OUT+A[2]+".json", "w"), indent=1)
