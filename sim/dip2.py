import json; from deck import *; from concurrent.futures import ThreadPoolExecutor
D = json.load(open("../results/D_v4.json")); g = lambda e: 20*np.log10(abs(e)/abs(e[0])); ix = [4, 12, 25, 29, 31, 32, 33, 34, 35, 37, 39, 44, 52]
NS = D["NS"]; H_ = {**D, "N": NS, **{k: D[k][:NS] for k in ("nx1", "nx2", "I", "REl", "Cz", "RT")}, "pitch": D["pitch"][:NS-1], "Ltail": D["Ltail"]+sum(D["pitch"][NS-1:])}
print("GHz    ", [i+1 for i in ix])
for n, d, k in (("deck", D, {}), ("no boosters at all", H_, {}), ("no snubber", H_, dict(Csn=0))):
    f, e, s, _, V = ac(d, **k); print("%-20s" % n, [round(float(g(e)[i]), 1) for i in ix]); print("     drive 33 GHz per junction", abs((V[32, :, 1]-V[32, :, 0])).round(2)[::4], " 28 GHz", abs((V[27, :, 1]-V[27, :, 0])).round(2)[::4])
