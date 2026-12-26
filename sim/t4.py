import json, sys, time; from deck import *
D = design2(json.load(open(f"../results/ck_{sys.argv[1]}.json"))["p"]); t = time.time(); D, r = calib(D); print({k: np.round(v, 4) for k, v in r.items()}, "VTT", D["VTT"], D["nx1"]); json.dump(D, open(f"../results/D_{sys.argv[1]}.json", "w"), indent=1)
for b in (1., .02) if D["N"] > D["NS"] else (1.,):
    f, e, s, _, _ = ac(D, boost=b); g = 20*np.log10(abs(e)/abs(e[0])); print("boost", b, "E/O", dict(zip((f[[4, 12, 25, 32, 39, 52, 69]]/1e9).astype(int).tolist(), g[[4, 12, 25, 32, 39, 52, 69]].round(1).tolist())), "S11 %.1f" % (20*np.log10(abs(s[f < 53.5e9]).max()))); q = tran(D, boost=b); print("   ", {k: round(float(v), 2) for k, v in score(q["P"]).items()}, "s", round(time.time()-t))
