import json; from deck import *; from concurrent.futures import ThreadPoolExecutor
p = json.load(open("../results/ck_v4.json"))["p"]; r = M.metrics(p); D = json.load(open("../results/D_v4.json")); g = lambda e: 20*np.log10(abs(e)/abs(e[0])); ix = [4, 12, 19, 25, 29, 34, 39, 44, 52, 59, 69]
print("GHz       ", [i+1 for i in ix]); eo = r["eo"]; print("fast      ", [round(float(np.interp(i+1, M.F/1e9, eo)), 1) for i in ix])
V = dict(deck={}, noLx=dict(Lx=1e-13, Cx=0.), ideal_sup=dict(Rcb=.1, Lcb=1e-14), CIO0=dict(CIO=1e-18), rise=dict(LRISE=15e-12))
def f(n): f_, e, s, _, _ = ac({**D, **({"off": 0} if 0 else {})}, **V[n]); return g(e)
with ThreadPoolExecutor(5) as ex:
    for n, e in zip(V, ex.map(f, V)): print("%-10s" % n, [round(float(e[i]), 1) for i in ix])
# quantised copy back in the fast model
q = dict(p); q["ml"] = [n/6 for n in D["nx1"]]; q["Itot"] = sum(D["I"]); q["pl"] = D["pitch"]; q["lxl"] = [0]*(D["NS"]-1); r = M.metrics(q); print("fast quant", [round(float(np.interp(i+1, M.F/1e9, r["eo"])), 1) for i in ix])
