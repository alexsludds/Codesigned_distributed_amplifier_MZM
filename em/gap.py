"""Electrode with the EIC really above it: chip gap g, EIC dielectric 15.6 um, EIC silicon (11.7), ground mesh with a slot y0..y1 over the rail. Odd mode, per side. Undercut below."""
from pic2d import *; from concurrent.futures import ThreadPoolExecutor
def sol(rects, zero, g, slot, air=False, uc=True, w=30., esi=11.7, hsi=200., inset=0., odd=True):
    zt = 6.8+g; zg = zt+10.; zs = zt+15.6; ztop = zs+hsi; sh = lambda q: (q[0]+inset if q[0] > 0 else q[0], q[1]-inset, q[2]+inset, q[3]-inset); xm = 400.
    G0 = [sh(q) for q in zero]+([(0, slot[0], zg, zg+1.), (slot[1], xm, zg, zg+1.)] if slot else []); R = [sh(q) for q in rects]; a = 68+w/2+4.5; holes = [(24., 40.), (a, a+12.)]
    x = grid([0, xm]+[v for r in R+G0 for v in r[:2]], .3, 14.); z = grid([-152., -2., 0., 6.2, 6.8, zt, zs, ztop]+[v for r in R+G0 for v in r[2:]], .3, 12.); xc = (x[1:]+x[:-1])/2; zc = (z[1:]+z[:-1])/2
    er = np.ones(len(zc)) if air else np.select([zc < -2, zc < 0, zc < 6.2, zc < 6.8, zc < zt, zc < zs], [11.7, 3.9, 4., 5.5, 3.6, 4.1], esi); er = np.repeat(er[None], len(xc), 0)
    if esi == 1. and not air: er[np.ix_(xc > 115., zc > zs)] = 11.7          # backside-etched window is 230 um wide
    if uc and not air: d = np.minimum.reduce([np.hypot(np.maximum(0, np.maximum(p-xc[:, None], xc[:, None]-q)), np.maximum(0, -2-zc[None])) for p, q in holes]); er[(d < 40) & (zc[None] < -2)] = 1.
    nx, nz = len(x), len(z); dx, dz = np.diff(x), np.diff(z); gx = np.zeros((nx-1, nz)); gx[:, :-1] += er*dz/2/dx[:, None]; gx[:, 1:] += er*dz/2/dx[:, None]; gz = np.zeros((nx, nz-1)); gz[:-1] += er*dx[:, None]/2/dz; gz[1:] += er*dx[:, None]/2/dz
    ix = np.arange(nx*nz).reshape(nx, nz); a = np.r_[ix[:-1].ravel(), ix[:, :-1].ravel()]; b = np.r_[ix[1:].ravel(), ix[:, 1:].ravel()]; q = np.r_[gx.ravel(), gz.ravel()]; G = sp.coo_matrix((np.r_[q, q, -q, -q], (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(nx*nz,)*2).tocsr()
    t = -np.ones((nx, nz), int); t[0] = 0 if odd else -1
    for r, v in [(r, 0) for r in G0]+[(r, 1) for r in R]: t[np.ix_((x >= r[0]-1e-6) & (x <= r[1]+1e-6), (z >= r[2]-1e-6) & (z <= r[3]+1e-6))] = v
    t = t.ravel(); fr = np.flatnonzero(t < 0); fx = np.flatnonzero(t >= 0); v = np.where(t == 1, 1., 0.); v[fr] = sla.spsolve(G[fr][:, fr].tocsc(), -(G[fr][:, fx]@v[fx])); return (G@v)[t == 1].sum()*E0
def job(j):
    n, g, slot, uc, esi = j; w = 20.; r = [(68-w/2, 68+w/2, *M2)]; C = sol(r, BUS, g, slot, uc=uc, w=w, esi=esi); L = MU0*E0/sol(r, BUS, g, slot, air=True, w=w); return n, L*1e6, C*1e12
if __name__ == "__main__":
    J = [("model used so far, undercut (no EIC)", 253., None, True, 1.), ("gap 40, slot 40-96", 40., (40., 96.), True, 11.7), ("gap 40, slot 20-150", 40., (20., 150.), True, 11.7), ("gap 15, slot 40-96", 15., (40., 96.), True, 11.7), ("gap 15, slot 20-150", 15., (20., 150.), True, 11.7), ("gap 15, slot 20-150, EIC silicon removed", 15., (20., 150.), True, 1.), ("gap 15, no slot", 15., (68., 68.01), False, 11.7), ("gap 40, no slot", 40., (68., 68.01), False, 11.7)]
    with ThreadPoolExecutor(4) as ex:
        for n, L, C in ex.map(job, J): print("%-42s L %.3f nH/mm  C0 %.1f fF/mm" % (n, L, C), flush=True)
