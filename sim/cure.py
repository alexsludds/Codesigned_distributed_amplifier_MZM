import sys; from stab import *; D = get("opt_f1"); V = [dict(), dict(Rbs=3.), dict(Rbs=6.), dict(Rbs=10.), dict(Rz=27.), dict(Rz=36.), dict(lx=0.), dict(lx=60.), dict(Rbs=4., Rz=27.), dict(Rbs=6., lx=60.)]     # Rbs in ohm of a 12.5 mA cell
X = [(v, m) for v in V for m in ("dm", "cm")]
def f(x): return kick({**D, **x[0]}, x[1], 2.5e-9, **FAST), (tran({**D, **x[0]}) if x[1] == "dm" else None), (ac({**D, **x[0]}) if x[1] == "dm" else None)
with ThreadPoolExecutor(6) as ex:
    for (v, m), ((q, fr, n), r, a) in zip(X, ex.map(f, X)): print(v, m, "1 ns %.3f  end-1 %.4f  end %.4f mV" % (q[1]*1e3, q[2]*1e3, q[3]*1e3), round(fr), "GHz", {k: round(float(z), 2) for k, z in score(r["P"]).items()} if r else "", "S11 %.1f" % (20*np.log10(abs(a[2][a[0] < 54e9]).max())) if a else "", flush=True)
