"""Transmitter settings only (taps, inner-level spacing, optical bias) at transistor level: quick receiver to rank, independent solver on the best. txtune.py D.json OUT N"""
import json, sys; sys.argv, A = [sys.argv[0]], sys.argv; from tapscan0 import *
D = __import__("final").asbuilt() if A[1] == "asbuilt" else json.load(open(A[1])); D = D.get("D", D); D.update({k: v for k, v in dict(Rbs=4., Rbk=20.).items() if k not in D}); D["Rz"] = max(D["Rz"], 20.); g = np.random.default_rng(4); sg = np.array([.012, .025, .012, .006, 1.5, .014]); x = np.array(D["c"]+[D["off"], D.get("lvp", 0.)]); st = 1.; P = []
def E_(v): return {**D, "c": list(map(float, v[:4])), "off": float(np.clip(v[4], 0, 10)), "lvp": float(np.clip(v[5], -.15, .05))}
with ThreadPoolExecutor(6) as ex:
    X = [x]+[x+sg*g.normal(size=6) for _ in range(11)]
    for t in range(int(A[3])):
        for v, r in zip(X, ex.map(lambda v: tran(E_(v), dt=.4e-12)["P"], X)): m = score(r, False); P.append((m["TD"]-m["OMA"]+3*max(0, 3.5-m["ER"])+.5*max(0, m["TD"]-2.6), v, r, m))
        P = sorted(P, key=lambda q: q[0])[:6]; c = np.average([q[1] for q in P], 0, weights=[4, 3, 2.5, 2, 1.5, 1]); st *= .75; X = [c]+[c+st*sg*g.normal(size=6) for _ in range(11)]; print(t, {k: round(float(a), 2) for k, a in P[0][3].items()}, P[0][1].round(3), flush=True)
b = None
for q in P[:4]:
    r = o3(q[2])
    if r and (b is None or r["oma_dB"]-r["tdecq"] > b[0]): b = (r["oma_dB"]-r["tdecq"], r, q[1])
print("INDEPENDENT: TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (b[1]["tdecq"], b[1]["oma_dB"], b[1]["er"], b[0]), b[2].round(3)); json.dump(E_(b[2]), open(A[2], "w"), indent=1)
