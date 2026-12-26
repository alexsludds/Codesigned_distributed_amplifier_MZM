import json; from stab import *
D = json.load(open("../results/D_geoA.json")); NS = D["NS"]; D["REl"] = [min(r, 45.) if k < NS else r for k, r in enumerate(D["REl"])]; S = dict(FAST, Rcb=2., Lcb=8e-12, Lgnd=5e-12)
V = {"as is": {}, "Rbs 4": dict(Rbs=4., Rbk=20.), "Rz 24, Rbs 4": dict(Rz=24., Rbs=4., Rbk=20.), "Rz 24, Rbs 6": dict(Rz=24., Rbs=6., Rbk=20.), "Rz 30, Rbs 4": dict(Rz=30., Rbs=4., Rbk=20.)}
X = [(v, w) for v in V for w in ("stress dm", "stress cm", "boost 1.4 cm", "nominal")]
def f(x):
    E = {**D, **V[x[0]]}
    if x[1] == "nominal": m = score(tran(E, dt=.4e-12)["P"]); fr, e, s, _, _ = ac(E, fmax=100e9, n=100); g = 20*np.log10(abs(e/e[0])); return "TD %.2f OMA %.2f ER %.2f OMA-TD %.2f S11 %.1f rip %.1f at 53 %.1f 70 %.1f" % (m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"], 20*np.log10(abs(s[fr < 53.5e9]).max()), np.ptp(g[4:53]), g[52], g[69])
    q, fr, n = kick(E, x[1][-2:], 2e-9, **(S if x[1][:2] == "st" else dict(FAST, boost=1.4))); return "1ns %.3f end %.4f mV %.0f GHz %s" % (q[1]*1e3, q[3]*1e3, fr, n)
with ThreadPoolExecutor(8) as ex:
    for x, r in zip(X, ex.map(f, X)): print("%-14s %-13s" % x, r, flush=True)
