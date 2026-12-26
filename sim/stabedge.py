"""How much crossed capacitor the as-drawn design tolerates: fast corner re-biased, base loops x1.3 and x1.6, differential kick; also without re-bias (hotter). stabedge.py -> stdout"""
import sys; sys.argv = ["stabab.py", "asbuilt"]; from stabab import *
def g(a):
    m, l, rb = a; k = dict(FAST, **(L13 if l == 1.3 else LP)); d = dict(D); d["CXF"] = D["CXF"]*m; d = biasab(d, IQ, **k) if rb else d; q, f, v = kick(d, "dm", 1.2e-9, **k); return a, q, f, v
if __name__ == "__main__":
    print("nominal CXF %.2f fF, tie %s, wire %s" % (D["CXF"]*1e15, D["dk"]["CXN"], D["dk"]), flush=True); X = [(m, 1.3, True) for m in (1., 1.3, 1.6, 1.9)]+[(1., 1.6, True), (1.3, 1.6, True), (1.6, 1.6, True), (1.15, 1.3, False), (1.4, 1.3, False)]
    with ThreadPoolExecutor(5) as ex:
        for (m, l, rb), q, f, v in ex.map(g, X): print("cross x%.2f (%.2f fF) loops x%.1f %s: 0.8 ns %.4f mV, end %.4f mV, %.0f GHz" % (m, D["CXF"]*m*1e15, l, "re-biased" if rb else "bias not corrected", q[1]*1e3, q[3]*1e3, f), flush=True)
