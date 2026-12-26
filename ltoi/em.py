"""Quasi-static line parameters and electro-optic efficiency of the lithium tantalate electrode with the flipped EIC above it. um, S/m.
Cross-section (PIC frame, y across): ground | far gap G | rail S+ (-68) | gap g with arm 1 | centre ground | G | rail S- (+68) | g with arm 2 | ground. Both rails are the same shape shifted by 136 um,
so opposite rail voltages give opposite fields in the two arms (push-pull). z = 0 is the top of the buried oxide.
Stack: 7 um oxide on silicon; LT slab .12, ridge .18 (ltoi300 kit). Assumed, not in the kit: .9 um gold as in lnoi400, M1 on the slab level (this height reproduces the V pi L and the index match of the kit), M2 1 um above M1."""
import sys, os, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/v4/em"); from ms2d import grid
E0, MU0, C0 = 8.854e-12, 4e-7*np.pi, 2.998e8
ZM1, ZM2, ZTOP, SIG, YR, YE = (.12, 1.02), (2., 2.9), 3.2, 4.1e7, 68., 13.5          # YE: rail edge on the light side, measured from the pillar centre
ERLT, WR, YOUT = 42., 2.5, 400.
def shapes(w, g, G, d, strap=True, tops=True, ts=2.):
    """rail width w, light gap g between the stub tops, far gap G, stub depth d on both sides of the gap (0 = plain edges). returns [S+, S-], grounds, arm centres"""
    Z = (ZM1, ZM2) if strap else (ZM1,); S, A = [], []; r = [(c+YE-w, c+YE) for c in (-YR, YR)]; ge = [(-YOUT, -YR+YE-w-G), (-YR+YE+g+2*d, YR+YE-w-G), (YR+YE+g+2*d, YOUT)]; gr = [(a, b, *z) for a, b in ge for z in Z]
    for k, (a, b) in enumerate(r):
        q = [(a, b, *z) for z in Z]; A.append(b+d+g/2)
        if d and tops: q.append((b+d-ts, b+d, *ZM1)); gr.append((b+d+g, b+d+g+ts, *ZM1))
        S.append(q)
    return S, gr, A
def field(S, gr, A, env="span", air=False, inset=0., pads=(), V=((1, -1), (1, 1)), hmin=.18, gap=15.):
    """env: span (EIC silicon etched away, ground slot 15..150), head (solid EIC ground), slot (ground slot 45..95), open (no EIC). returns per drive vector (C per rail, field along y in each arm)"""
    sh = lambda q: (q[0]+inset, q[1]-inset, q[2]+inset, q[3]-inset); zt = ZTOP+gap; zg, zs = zt+10., zt+15.6; sl = dict(span=(15., 150.), slot=(45., 95.), spans=(15., 150.)).get(env)
    R = [(sh(q), k+1) for k, s in enumerate(S) for q in s]+[(sh(q), 0) for q in gr]
    if env != "open": R += [((-YOUT, YOUT, zg, zg+1.), 0)] if sl is None else [((a, b, zg, zg+1.), 0) for a, b in ((-YOUT, -sl[1]), (-sl[0], sl[0]), (sl[1], YOUT))]
    ap = [v for a in A for v in (a-WR/2, a, a+WR/2)]; x = grid([-YOUT, YOUT]+[v for r, _ in R for v in r[:2]]+ap, hmin, 12.); z = grid([-157., -7., 0., .12, .3, ZTOP, zt, zs, zs+200.]+[v for r, _ in R for v in r[2:]], hmin, 12.)
    xc, zc = (x[1:]+x[:-1])/2, (z[1:]+z[:-1])/2
    if air: er = np.ones((len(xc), len(zc)))
    else:
        er = np.repeat(np.select([zc < -7, zc < 0, zc < .12, zc < ZTOP], [11.7, 3.9, ERLT, 3.9], 1.)[None], len(xc), 0); er[np.ix_(np.any([abs(xc-a) < WR/2 for a in A], 0), (zc > .12) & (zc < .3))] = ERLT
        if env != "open": er[:, (zc > ZTOP) & (zc < zt)] = 3.6; er[:, (zc > zt) & (zc < zs)] = 4.1; er[:, zc > zs] = 11.7
        if env == "span": er[np.ix_(abs(xc) < 115., zc > zs)] = 1.
    nx, nz = len(x), len(z); dx, dz = np.diff(x), np.diff(z); gx = np.zeros((nx-1, nz)); gx[:, :-1] += er*dz/2/dx[:, None]; gx[:, 1:] += er*dz/2/dx[:, None]; gz = np.zeros((nx, nz-1)); gz[:-1] += er*dx[:, None]/2/dz; gz[1:] += er*dx[:, None]/2/dz
    ix = np.arange(nx*nz).reshape(nx, nz); a = np.r_[ix[:-1].ravel(), ix[:, :-1].ravel()]; b = np.r_[ix[1:].ravel(), ix[:, 1:].ravel()]; q = np.r_[gx.ravel(), gz.ravel()]; M = sp.coo_matrix((np.r_[q, q, -q, -q], (np.r_[a, b, a, b], np.r_[a, b, b, a])), shape=(nx*nz,)*2).tocsr()
    t = -np.ones((nx, nz), int)
    for r, v in R: t[np.ix_((x >= r[0]-1e-6) & (x <= r[1]+1e-6), (z >= r[2]-1e-6) & (z <= r[3]+1e-6))] = v
    t = t.ravel(); fr, fx = np.flatnonzero(t < 0), np.flatnonzero(t >= 0); lu = sla.splu(M[fr][:, fr].tocsc(), permc_spec="COLAMD"); o = []; iz = np.argmin(abs(z-.21))
    for v1, v2 in V:
        v = np.where(t == 1, v1, np.where(t == 2, v2, 0.)).astype(float); v[fr] = lu.solve(-(M[fr][:, fx]@v[fx])); c = M@v; u = v.reshape(nx, nz)[:, iz]
        o.append(((c[t == 1].sum()/v1*E0, c[t == 2].sum()/v2*E0), [-(np.interp(a+WR/2, x, u)-np.interp(a-WR/2, x, u))/WR for a in A]))
    return o
def line(w=20., g=5.5, G=30., d=0., strap=True, duty=.9, stem=.2, env="span", f0=30e9):
    """per rail and metre: odd (differential) and even mode C and L, conductor loss; ex: field in the ridge per volt times the gap; stub tops carry charge but no axial current"""
    S0, g0, A = shapes(w, g, G, d, strap, False); C = field(S0, g0, A, env); La = field(S0, g0, A, env, air=True); dl = 1e6/np.sqrt(np.pi*f0*MU0*SIG); Li = field(S0, g0, A, env, air=True, inset=dl/2)
    if d: S, gr, A = shapes(w, g, G, d, strap, True); T = field(S, gr, A, env); k = min(1., duty+.0*stem)
    else: T, k = C, 0.
    m = lambda q, i: np.mean(q[i][0]); cap = lambda i: m(C, i)+k*(m(T, i)-m(C, i)); ind = lambda q, i: MU0*E0/m(q, i); hs = 2 if strap else 1
    return dict(w=w, g=g, G=G, d=d, strap=strap, env=env, Lo=ind(La, 0), Le=ind(La, 1), Co=cap(0), Ce=cap(1), Rdc=1/(SIG*w*.9e-12*hs), R30=2*np.pi*f0*(ind(Li, 0)-ind(La, 0)), ex=[float(e*g*(k if d else 1)) for e in T[0][1]], dC=float(C[0][0][0]/C[0][0][1]-1))
def show(q): Z, n = (q["Lo"]/q["Co"])**.5, C0*(q["Lo"]*q["Co"])**.5; a30 = 4.343*q["R30"]/Z/100; return "%-5s w %4.0f g %.1f G %4.0f d %.0f strap %d | Z %.1f n %.3f (even %.1f, %.3f) | C %.0f fF/mm L %.3f nH/mm | R30 %.2f ohm/mm, loss at 30/53 GHz %.2f/%.2f dB/mm | field x gap %.3f %.3f" % (q["env"], q["w"], q["g"], q["G"], q["d"], q["strap"], Z, n, (q["Le"]/q["Ce"])**.5, C0*(q["Le"]*q["Ce"])**.5, q["Co"]*1e12, q["Lo"]*1e6, q["R30"]/1e3, a30/10, a30/10*(53/30)**.5, *q["ex"])
if __name__ == "__main__":
    import time
    for k in (dict(strap=False, G=5.5, env="open"), dict(strap=False), dict(), dict(d=8.), dict(w=30., d=8.), dict(d=15.), dict(d=8., env="slot"), dict(d=8., env="head")): t = time.time(); print(show(line(**k)), "%.0f s" % (time.time()-t), flush=True)
