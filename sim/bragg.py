"""Dense tiny stations: stop-band against number, junction gap and station metal; ac only. bragg.py"""
from nst import *
fq = (30, 40, 50, 53, 56, 60, 65, 70, 75, 80, 85)
C = [(nb, g, c) for nb in (12, 16, 20) for g, c in ((25, 60), (50, 60), (75, 60), (50, 115))]
def h(a):
    nb, gst, cst = a; D = mk(nb, 1, 8e-15, 40e-15, gst, cst); D["dseg"] = 25.; _, e, s, _, _ = ac(D, fmax=90e9, n=45); g = 20*np.log10(abs(e)); return g, 20*np.log10(abs(s[:27]).max()), sum(q[0]*q[2] for q in segs(D))*1e-3
if __name__ == "__main__":
    print(fq)
    with ThreadPoolExecutor(5) as ex:
        for a, (g, s, mm) in zip(C, ex.map(h, C)): print("%d stations, junction gap %d, metal +-%d um:"%a, "LF %.1f"%g[0], np.interp(fq, np.arange(2, 91, 2), g-g[0]).round(1), "S11 %.1f, junction %.2f mm"%(s, mm), flush=True)
