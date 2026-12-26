"""As-drawn design, independent TDECQ solver, against the Tx main pre-cursor tap (nothing drawn changes); then CTLE bias off and no undercut -> results/tapscan.json"""
from tapscan0 import *
D = asbuilt(); c = D["c"]; t = lambda b, lv=None: ({**D, "c": [c[0], b, c[2], c[3]], "lvp": D["lvp"] if lv is None else lv}, {}); L = np.array(D["lut"]); t = lambda b, a=1.: ({**D, "c": [c[0], b, c[2], c[3]], "lut": (a*L).tolist()}, {}); V = {"c-1 -.16": t(-.16), "c-1 %.3f" % c[1]: t(c[1]), "c-1 -.24": t(-.24), "c-1 -.28": t(-.28, .7), "c-1 -.32": t(-.32, .5), "CTLE off": (D, dict(boost=.02)), "no undercut": ({**D, "uc": 0.}, {})}; R = {}
with ThreadPoolExecutor(int(os.environ.get('NP', 4))) as ex:
    for n, P in zip(V, ex.map(lambda v: tran(v[0], dt=.4e-12, **v[1])["P"], V.values())):
        q = o3(P)
        if q is None: print(n, "no solution"); continue
        R[n] = [float(q[a]) for a in ("tdecq", "oma_dB", "er")]; print("%-12s TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (n, *R[n], R[n][1]-R[n][0]), flush=True)
json.dump(R, open("../results/tapscan.json", "w"), indent=1)
