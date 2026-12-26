"""Version 6 starting point: 6 dB/cm junction (family6.json, dose x2). Scan of station spacing, tail length, junction start and main tap. v6start.py -> results/v6start.json"""
import os, sys, json, numpy as np, multiprocessing as mp; os.environ.setdefault("JFAM", os.path.abspath("../junction/family6.json"))
def mk(q):
    from tapscan0 import asbuilt; f, lt, dx, b = q; D = asbuilt(); D["js"] = 2.; n = D["NS"]-1; s0 = sum([D["exh"]]+list(D["pitch"])); xk = np.linspace(0, s0+D["Ltail"], len(D["wk"])); w = D["wk"]; D["pitch"] = D["pitch"][:n]+[max(380, round(p*f)) for p in D["pitch"][n:]]; s1 = sum([D["exh"]]+list(D["pitch"])); hd = D["exh"]+sum(D["pitch"][:n])
    x1 = np.linspace(0, s1+lt, len(w)); D["wk"] = [float(np.interp(x if x < hd else hd+(x-hd)*(s0+D["Ltail"]-hd)/(s1+lt-hd), xk, w)) for x in x1]; D["Ltail"] = float(lt); D["xj"] += dx; D["c"][1] = b; return D
def one(q):
    from tapscan0 import tran, o3; import deck; D = mk(q)
    try: r = o3(tran(D, dt=.4e-12)["P"]); return q, [r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], sum(s[0]*s[2] for s in deck.segs(D))/1e3]
    except Exception as e: return q, str(e)[-60:]
if __name__ == "__main__":
    G = [(f, lt, dx, b) for f, lt in ((1., 500), (1., 1200), (.7, 500), (.7, 1200), (.45, 500), (.45, 1200), (.45, 2000), (.7, 2000)) for dx in (0, -600) for b in (-.16, -.21)]
    with mp.get_context("spawn").Pool(int(os.environ.get("NP", 7))) as p: R = p.map(one, G, 1)
    json.dump(R, open("../results/v6start.json", "w")); [print(q, r if isinstance(r, str) else np.round(r, 2)) for q, r in sorted(R, key=lambda a: -a[1][0] if not isinstance(a[1], str) else 99)]
