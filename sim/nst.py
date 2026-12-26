"""Transistor level: more, smaller line-sensing stations on the drawn design (with cross capacitors), evenly spread; same Tx. nst.py"""
from tapscan0 import *
B = json.load(open("../results/P1.json")) if os.path.exists("../results/P1.json") else {**asbuilt(), "CXF": 3e-15}; NS = B["NS"]; fs = (30, 40, 45, 50, 53, 56, 60, 65, 70, 80)
def mk(nb, nx, cc, cz, gst=60., cst=115.):
    D = json.loads(json.dumps(B)); L = sum(B["pitch"][NS-1:])+B["Ltail"]; s = L/(nb+1); D["N"] = NS+nb; i0 = NS
    for k, v in (("nx1", nx), ("nx2", 2), ("I", 12.5e-3*nx/6), ("REl", 1e6), ("Cz", cz)): D[k] = B[k][:NS]+[v]*nb
    D["RT"] = B["RT"][:NS]+[B["RT"][NS]*2/nx]*nb; D["pitch"] = B["pitch"][:NS-1]+[round(s)]*nb; D["Ltail"] = s; D["Cc"] = cc; D["gst"] = gst; D["cst"] = cst; return D
V = {"4 as optimised": B, **{f"{nb} x {nx} finger, Cc {cc:.0f} fF, Cz {cz:.0f} fF": mk(nb, nx, cc*1e-15, cz*1e-15) for nb, nx, cc, cz in ((6, 2, 10, 40), (8, 1, 8, 40), (8, 2, 8, 40), (12, 1, 6, 40), (12, 1, 9, 40))}, "12 x 1 finger, narrow station metal": mk(12, 1, 9e-15, 40e-15, 60., 60.)}
def f(n):
    D = V[n]; _, e, s, _, _ = ac(D, fmax=90e9, n=90); g = 20*np.log10(abs(e)); q = o3(tran(D, dt=.4e-12)["P"]); return g, 20*np.log10(abs(s[:54]).max()), q, 1e3*sum(D["I"])
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        for n, (g, s, q, i) in zip(V, ex.map(f, V)): print("%-42s"%n, "%.0f mA"%i, (g-g[0])[[x-1 for x in fs]].round(1), "S11 %.1f"%s, "TDECQ %.2f OMA %.2f sum %.2f"%(q["tdecq"], q["oma_dB"], q["oma_dB"]-q["tdecq"]) if q else q, flush=True)
