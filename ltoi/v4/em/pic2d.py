"""2-D quasi-static line parameters of the PIC electrode WITH the flipped EIC above it. Odd (differential) mode: x = 0 is a 0 V wall, one rail in the half plane; results are per side.
z = 0 is the top of the BOX. Stack (generic 220 nm SOI, two metals): HR-Si substrate | 2 um BOX | oxide to 6.2 | M1 1.1-1.6 | M2 3.4-6.2 (2.8 um AlCu) | 0.6 um passivation | underfill | flipped EIC.
Slow-wave electrode: the rail is continuous; T-stubs reach the junction and are cut every 50 um, so they add C but carry no axial current (L unchanged)."""
import sys, os, json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from ms2d import grid
E0, MU0 = 8.854e-12, 4e-7*np.pi
M1, M2 = (1.1, 1.6), (3.4, 6.2)
GAP, EICG = 40., 14.7          # chip-to-chip gap after reflow; EIC passivation surface to EIC Metal1
YP, SIG = 68., 3.3e7
BUS = [(0, 5., *M2), (8., 10.5, *M1)]           # shared anode bus and anode contact strip, a virtual ground


def solve(rects, zero, gap=GAP, air=False, odd=True, inset=0., eic=True, sub=150., xmax=400., uc=0., ucd=45., holes=None, reach=40.):
    """rects at 1 V, zero at 0 V, each (x0, x1, z0, z1). returns C (F/m) per side"""
    ztop = 6.8+gap+EICG if eic else 260.
    sh = lambda q: (q[0]+inset if q[0] > 0 else q[0], q[1]-inset, q[2]+inset, q[3]-inset)
    R, G0 = [sh(q) for q in rects], [sh(q) for q in zero]
    x = grid([0, xmax]+[v for r in R+G0 for v in r[:2]], .3, 14.)
    z = grid([-2-sub, -2., 0., 6.2, 6.8, 6.8+gap, ztop]+[v for r in R+G0 for v in r[2:]], .3, 12.)
    nx, nz = len(x), len(z); zc = (z[1:]+z[:-1])/2
    er = np.ones(nz-1) if air else np.select([zc < -2, zc < 0, zc < 6.2, zc < 6.8, zc < 6.8+gap], [11.7, 3.9, 4.0, 5.5, 3.6], 4.1 if eic else 1.)
    er = np.repeat(er[None], nx-1, 0); xc = (x[1:]+x[:-1])/2
    if uc and not air: er[np.ix_(xc < uc, (zc < -2) & (zc > -2-ucd))] = 1.          # silicon removed below the BOX: half width uc, depth ucd
    if holes and not air: d = np.minimum.reduce([np.hypot(np.maximum(0, np.maximum(a-xc[:, None], xc[:, None]-b)), np.maximum(0, -2-zc[None])) for a, b in holes]); er[(d < reach) & (zc[None] < -2)] = 1.          # isotropic etch front from the drawn openings
    dx, dz = np.diff(x), np.diff(z)
    gx = np.zeros((nx-1, nz)); gx[:, :-1] += er*dz/2/dx[:, None]; gx[:, 1:] += er*dz/2/dx[:, None]
    gz = np.zeros((nx, nz-1)); gz[:-1] += er*dx[:, None]/2/dz; gz[1:] += er*dx[:, None]/2/dz
    ix = np.arange(nx*nz).reshape(nx, nz)
    a = np.r_[ix[:-1].ravel(), ix[:, :-1].ravel()]; b = np.r_[ix[1:].ravel(), ix[:, 1:].ravel()]; g = np.r_[gx.ravel(), gz.ravel()]
    G = sp.coo_matrix((np.r_[g, g, -g, -g], (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(nx*nz,)*2).tocsr()
    t = -np.ones((nx, nz), int); t[0] = 0 if odd else -1
    if eic: t[:, -1] = 0
    for q, v in [(r, 0) for r in G0]+[(r, 1) for r in R]:
        t[np.ix_((x >= q[0]-1e-6) & (x <= q[1]+1e-6), (z >= q[2]-1e-6) & (z <= q[3]+1e-6))] = v
    t = t.ravel(); fr = np.flatnonzero(t < 0); fx = np.flatnonzero(t >= 0); v = np.where(t == 1, 1., 0.)
    v[fr] = sla.spsolve(G[fr][:, fr].tocsc(), -(G[fr][:, fx]@v[fx]))
    return (G@v)[t == 1].sum()*E0


def line(w, yp=YP, xj=12., f0=30e9, **k):
    """rail of width w centred at yp: bare C, stub C, L, conductor losses. Cathode contact strip starts at xj + 1.5"""
    r = (yp-w/2, yp+w/2, *M2); C0 = solve([r], BUS, **k); L = MU0*E0/solve([r], BUS, air=True, **k)
    d = 1e6/np.sqrt(np.pi*f0*MU0*SIG); L2 = MU0*E0/solve([r], BUS, air=True, inset=d/2, **k)
    T = (xj+1.5, xj+4., *M1); P = (xj+2., yp, *M2); bus1 = BUS
    Cb = solve([r, T], bus1, **k); Cc = solve([r, T, P], bus1, **k)
    return dict(w=w, yp=yp, L=L, C0=C0, Ctop=Cb-C0, Cstem=Cc-Cb, Rdc=1/(SIG*w*2.8e-12), R30=2*np.pi*f0*(L2-L))


if __name__ == "__main__":
    out = []
    for w in (8, 12, 16, 22, 30, 42, 56):
        q = line(w); out.append(q); n = 2.998e8*np.sqrt(q["L"]*q["C0"])
        print("w %2d  L %.3f nH/mm  C0 %.1f  stub top %.1f  stem %.1f fF/mm  Rdc %.2f  R30 %.2f ohm/mm  bare Z %.0f n %.2f" % (w, q["L"]*1e6, q["C0"]*1e12, q["Ctop"]*1e12, q["Cstem"]*1e12, q["Rdc"]/1e3, q["R30"]/1e3, np.sqrt(q["L"]/q["C0"]), n))
    for name, k in (("no EIC", dict(eic=False)), ("gap 25 um", dict(gap=25.)), ("gap 60 um", dict(gap=60.))):
        q = line(16, **k); print("w 16,", name, ": L %.3f nH/mm  C0 %.1f fF/mm" % (q["L"]*1e6, q["C0"]*1e12))
    json.dump(out, open(H+"/../data/pic_line.json", "w"), indent=1)
    json.dump([line(w, eic=False) for w in (8, 12, 16, 22, 30, 42, 56)], open(H+"/../data/picbare_line.json", "w"), indent=1)      # beyond the EIC edge
