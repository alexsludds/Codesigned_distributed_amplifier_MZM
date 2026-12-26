"""Line tables with the EIC above: tables.py NAME... -> data/env_NAME.json (list over rail width: L, C0, Ctop, Cstem, Rdc, R30, Ce, Le)"""
from gap import *; f0 = 30e9
CF = dict(  # gap, ground slot, undercut, relative permittivity of the EIC substrate
 old_span=(40., (40., 97.), True, 11.7), old_span_si=(40., (40., 97.), False, 11.7), old_head=(40., (68., 68.01), False, 11.7),
 head=(15., (68., 68.01), False, 11.7), headu=(15., (68., 68.01), True, 11.7), headv=(15., (45., 95.), False, 11.7), headvu=(15., (45., 95.), True, 11.7),
 span=(15., (15., 150.), True, 1.), span_si=(15., (15., 150.), False, 1.), spans=(15., (15., 150.), True, 11.7), spans_si=(15., (15., 150.), False, 11.7))
def one(j):
    n, w = j; g, slot, uc, esi = CF[n]; k = dict(uc=uc, w=w, esi=esi); r = (68-w/2, 68+w/2, *M2); T, P = (13.5, 16., *M1), (14., 68., *M2); d = 1e6/np.sqrt(np.pi*f0*MU0*SIG)
    C0 = sol([r], BUS, g, slot, **k); L = MU0*E0/sol([r], BUS, g, slot, air=True, w=w); L2 = MU0*E0/sol([r], BUS, g, slot, air=True, w=w, inset=d/2); Cb = sol([r, T], BUS, g, slot, **k); Cc = sol([r, T, P], BUS, g, slot, **k)
    return n, dict(w=w, yp=68., L=L, C0=C0, Ctop=Cb-C0, Cstem=Cc-Cb, Rdc=1/(SIG*w*2.8e-12), R30=2*np.pi*f0*(L2-L), Ce=sol([r], BUS, g, slot, odd=False, **k), Le=MU0*E0/sol([r], BUS, g, slot, air=True, w=w, odd=False))
if __name__ == "__main__":
    N = sys.argv[1:] or list(CF); O = {n: [] for n in N}
    with ThreadPoolExecutor(5) as ex:
        for n, q in ex.map(one, [(n, w) for n in N for w in (8, 14, 24, 42)]):
            O[n].append(q)
            if len(O[n]) == 4: json.dump(O[n], open(f"{H}/../data/env_{n}.json", "w"), indent=1); print("%-12s" % n, " | ".join("w %d L %.3f C0 %.1f top %.1f stem %.1f R30 %.2f Z %.0f" % (q["w"], q["L"]*1e6, q["C0"]*1e12, q["Ctop"]*1e12, q["Cstem"]*1e12, q["R30"]/1e3, (q["L"]/q["C0"])**.5) for q in O[n]), flush=True)
