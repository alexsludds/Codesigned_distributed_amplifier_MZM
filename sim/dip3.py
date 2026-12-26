import json; import deck; from deck import *; from concurrent.futures import ThreadPoolExecutor
D = json.load(open("../results/D_v4.json")); g = lambda e: 20*np.log10(abs(e)/abs(e[0])); ix = [4, 12, 25, 29, 32, 34, 37, 39, 44, 52, 59]; NS = D["NS"]; P = D["pitch"]; h = P[:NS-1]; b = P[NS-1]; sm = 4*b+D["Ltail"]
def sp(a): d = np.array(a, float); d = d/d.sum()*sm; return {**D, "pitch": h+[round(v) for v in d[:4]], "Ltail": float(d[4])}
V = {"as is": (D, {}), "metal +-60": ({**D, "cst": 60.}, {})}
for g_ in (100., 200., 300., 400.): V[f"skip {g_:.0f} um, +-60"] = ({**D, "gst": g_, "cst": 60.}, {})
V["skip 300, unequal"] = ({**sp((3, 6, 4, 7, 2)), "gst": 300., "cst": 60.}, {})
def f(n): d, k = V[n]; _, e, s, _, _ = ac(d, **k); return g(e)
print("GHz".ljust(20), [i+1 for i in ix])
with ThreadPoolExecutor(5) as ex:
    for n, e in zip(V, ex.map(f, V)): print(n.ljust(20), [round(float(e[i]), 1) for i in ix])

print("fast model")
p = json.load(open("../results/ck_v4.json"))["p"]
for g_ in (0, 100., 200., 300., 400.): e = M.metrics({**p, "gst": g_, "cst": 60.})["eo"]; print(str(g_).ljust(20), [round(float(np.interp(i+1, M.F/1e9, e)), 1) for i in ix])
M.CWO += 0; M.CPADE += 13e-15
for g_ in (0, 200.): e = M.metrics({**p, "gst": g_, "cst": 60.})["eo"]; print("+13 fF", str(g_).ljust(20), [round(float(np.interp(i+1, M.F/1e9, e)), 1) for i in ix])
