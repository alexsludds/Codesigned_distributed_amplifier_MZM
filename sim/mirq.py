"""the three remaining eyes with the drawn bias mirror at fixed IREF; a corner whose operating point does not converge is retried with IREF nudged by a fraction of a percent"""
import sys; sys.argv = ["v4chk.py", "asbuilt", "mirror"]; from v4chk import *
R4 = 4*sum(D["REl"][1:D["NS"]])/(D["NS"]-1)/(8/6); m = 2.11e-3
def g(a):
    n, k = a
    for e in (0, .003, -.003, .008, -.008, .015, -.015):
        try: return n, e, fmt(f(D, REP=m*(1+e), RTH=R4, **k))
        except Exception: pass
    return n, None, "no convergence"
with ThreadPoolExecutor(3) as ex:
    for n, e, t in ex.map(g, (("slow", CORN["slow"]), ("fast", CORN["fast"]), ("nominal", {}))): print("eye, fixed IREF, %-8s (IREF nudge %s)" % (n, e), t, flush=True)
