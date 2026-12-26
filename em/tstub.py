"""What the T-stubs buy, and how much stub-top capacitance depends on where the contact strips sit. Undercut substrate, no EIC, odd mode, per side"""
from pic2d import *; from concurrent.futures import ThreadPoolExecutor
UK = dict(eic=False, holes=[(24., 40.), (87.5, 99.5)]); f0 = 30e9
def L(r, bus): return MU0*E0/solve([r], bus, air=True, eic=False)
def R30(r, bus): d = 1e6/np.sqrt(np.pi*f0*MU0*SIG); return 2*np.pi*f0*(MU0*E0/solve([r], bus, air=True, eic=False, inset=d/2)-L(r, bus))
def top(job):
    d, si, bw = job; arm = 12.; rail = (53., 83., *M2); bus = [(0, bw, *M2), (max(.5, arm-d-2.5), arm-d, *M1)]; T = [(arm+d, arm+d+2.5, *M1)]
    if si: bus = bus+[(arm-d-2.5, arm-.95, 0., .22)]; T = T+[(arm+.95, arm+d+2.5, 0., .22)]
    return solve([rail]+T, bus, **UK)-solve([rail], bus, **UK)
J = [(d, si, bw) for si in (0, 1) for d, bw in ((1.5, 5.), (2.5, 5.), (4., 5.), (6., 5.), (4., 3.))]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(top, J))
for j, c in zip(J, R): print("contact strip %.1f um from the rib, silicon plates %d, bus half width %.0f: stub-top C %.1f fF/mm" % (*j, c*1e12))
for n, a, w in (("T-stubs, rail 53-83", 53., 30.), ("no T, rail 13.5-43.5", 13.5, 30.), ("no T, rail 13.5-23.5", 13.5, 10.)): r = (a, a+w, *M2); print("%-22s L %.3f nH/mm  R30 %.2f ohm/mm" % (n, L(r, BUS)*1e6, R30(r, BUS)/1e3))
