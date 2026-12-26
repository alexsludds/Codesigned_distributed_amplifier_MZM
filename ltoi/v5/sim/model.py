"""Joint frequency-domain model of the co-designed driver + modulator (differential half circuit, per side), with the large-signal transconductance of every cell.

SerDes -> pillar -> EIC base line (tapered TM2) -> N gain cells (weight m[k], own emitter peaking) -> riser + pad + copper pillar -> tapered PIC electrode with junction -> light.
kind "co":   the PIC electrode is the only collector line; one pillar per cell and side.
kind "conv": reference. Same cells on an on-chip TM2 collector line with back termination, one pillar pair, then an end-fed modulator.
All free parameters are in the dict p (see P0)."""
import json, os, numpy as np
from rx import *; from scipy.linalg import get_lapack_funcs
GBTRF, GBTRS = get_lapack_funcs(("gbtrf", "gbtrs"), (np.zeros((2, 2), complex),))
H = os.path.dirname(os.path.abspath(__file__)); C0L = 2.998e8
F = np.r_[.05, np.arange(2.5, 160.1, 2.5)]*1e9; W = 2*np.pi*F
_h = np.load(H+"/../data/hbt.npz"); _ix = [np.argmin(abs(_h["f"]-f)) for f in F]; HV, HY = _h["v"], _h["Y"][:, _ix]
PL, EL, BL = [json.load(open(H+f"/../data/{n}_line.json")) for n in ("pic", "eic", "picbare")]
tab = lambda T, k, w: np.interp(w, [q["w"] for q in T], [q[k] for q in T])
# junction: measured 300 mm O-band MZM, arXiv 2611.35453 (VpiL 1.50 V cm at -3 V; C, Rs, loss from its TCAD)
NG, CJ0, VBI, MJ, RSJ, LOSS, LPAS = 3.9, 325e-15, .9, .304, 2.1, 16.4, float(os.environ.get('LPAS', .5))      # fF/mm, ohm mm, dB/cm (doped, undoped)
_vv = np.array([0, 1, 2, 3, 4, 5, 6.]); _vp = np.array([.75, 1.02, 1.26, 1.56, 1.78, 1.88, 1.90])*1.50/1.56
vpil = lambda v: np.interp(v, _vv, _vp); cj = lambda v: CJ0*(1+v/VBI)**-MJ
_FJ = os.environ.get("JFAM", H+"/../junction/family5.json"); FAM = json.load(open(_FJ))["fam"] if os.path.exists(_FJ) else None; UL = json.load(open(H+"/../data/picuc_line.json")) if os.path.exists(H+"/../data/picuc_line.json") else None
def jt(js, V=None):
    """simulated junction family (junction/family.py), body dose scale js: tables phi(V) rad/mm, C(V) F/mm, Rs ohm mm, doped loss dB/cm"""
    x = np.log(js); S = [np.log(q["s"]) for q in FAM]; g = lambda k: np.exp([np.interp(x, S, np.log(np.maximum(1e-9, [q[k][i] for q in FAM]))) for i in range(len(FAM[0]["V"]))]); v = np.array(FAM[0]["V"]); t = dict(V=v, phi=g("phi"), C=g("C")*1e-15, Rs=g("Rs"), loss=g("loss")); t["phi"][0] = 0
    return t if V is None else dict(C=np.interp(V, v, t["C"]), Rs=np.interp(V, v, t["Rs"]), loss=np.interp(V, v, t["loss"]), k=(np.interp(V+.7, v, t["phi"])-np.interp(max(V-.7, 0), v, t["phi"]))/(V+.7-max(V-.7, 0)))
def mixl(uc): return [{k: uc*a[k]+(1-uc)*b[k] if k in ("C0", "Ctop", "Cstem", "L", "Rdc", "R30", "Ce", "Le") else b[k] for k in b} for a, b in zip(UL, BL)]
# coupling between the doped silicon plates on either side of the rib, through the oxide (em/tstub.py: 78 against 58 fF/mm); added to the stub top, so it scales with the junction fill
CSI = float(os.environ.get("CSI", 20))*1e-12
for _T in (PL, BL, UL or []):
    for _q in _T: _q["Ctop"] += CSI
# interconnect
LRISE, LRISC, LPIL, CPADE, CPADP, CWO, CWB, LBT = 27.7e-12, 15e-12, 16e-12, 10e-15, 6e-15, 5e-15, 5.5e-15, 12.4e-12
# surroundings of the electrode and packaging. legacy: no EIC over the line between the stations; old: 40 um gap, 35 um pillars, EIC as drawn before; new: 15 um gap, 20 um pillars, wide ground slot, EIC substrate etched away between the stations, undercut also under the head (em/tables.py)
ENVT = os.environ.get("ENVT", "new")
if ENVT != "legacy":
    _E = lambda n: json.load(open(H+f"/../data/env_{n}.json")); _mx = lambda *a: [{k: sum(f*T[i][k] for f, T in a) for k in a[0][1][i]} for i in range(4)]
    PL, BL, UL = (_E("old_head"), _E("old_span_si"), _E("old_span")) if ENVT == "old" else (_mx((.37, _E("headv")), (.18, _E("headvu")), (.45, _E("headu"))), _E("span_si"), _E("span"))
    for _T in (PL, BL, UL):
        for _q in _T: _q["Ctop"] += CSI
if ENVT == "new": LPIL, CPADE, CPADP = 8e-12, 4e-15, 2.5e-15
CST = dict(legacy=60., old=110., new=115.)[ENVT]          # EIC metal over the electrode within this distance of a station
CHK = dict(k=3, C=45e-15, L=.3e-9, Lc=1e-6, Rc=1000., Cc=8e-15, Rdc=.7)          # collector feed: line and bond pad, bond lead, broadband coil (L, parallel R and C), dc resistance; connected at head cell k
def ychk(): w = 1j*W; return w*CHK["C"]+1/(CHK["Rdc"]+w*CHK["L"]+1/(1/(w*CHK["Lc"])+1/CHK["Rc"]+w*CHK["Cc"]))
PASSIVE = dict(guides=.10, split1x2=.10, comb2x2=.10, rib_strip=.04); FIBRE = 1.0          # approved passive losses, dB: on-chip routing in total, each coupler, both transitions; fibre edge coupler, each
LGAP = LPAS          # the guide stays an undoped partial-etch rib in the junction-free station gaps
P0 = dict(kind="co", N=8, Itot=.1, pitch=200., m1=0., m2=0., RE=32., Rz=45., Cz=200e-15, cz1=0., wi0=3., wi1=3., Rti=50., w0=14., w1=30., F0=.9, F1=.9, Rh=60., Rt=35., Lt=0., ext=.5, exh=.3, Ltail=600., w2=20., w3=20., F2=.93, Vc=3.1, off=10.,
          c=(0., -.1, 0., 0.), veff=.9, NJ=1., lx=0., Lm=1.25, dd=0, mx=0., gp=0., kst=2.2, kcs=.92, wo0=2.5, wo1=5., Rb=60., wm=20., T=60., xe=0., Va=0., re1=0., uc=0., cov=0.)     # cov: length of the tail still under the EIC      # xe: light joins the electrode at this fraction of the tap region (no junction before it)


def weights(p):
    if "ml" in p: m = np.array(p["ml"], float); return m/m.sum()*p["Itot"]/12.5e-3
    u = np.linspace(-.5, .5, p["N"]); m = np.maximum(1+p["m1"]*u+p["m2"]*(u*u-1/12)*4, .15); return m/m.sum()*p["Itot"]/12.5e-3     # in unit cells of 12.5 mA tail current


CORR = np.ones(len(F), complex)          # space mapping: transistor deck / this model, total E/O response (sim/smap.py)


def cells(p):
    """per cell: input admittance, transfer admittance, output admittance (emitter network folded in), pair parameters"""
    m = weights(p); Y = HY[0]+0; i = np.clip(np.searchsorted(HV, p["Vc"])-1, 0, len(HV)-2); a = np.clip((p["Vc"]-HV[i])/(HV[i+1]-HV[i]), 0, 1); Y = (1-a)*HY[i]+a*HY[i+1]; o = []
    u = np.linspace(-.5, .5, p["N"])
    for k in range(p["N"]):
        cz = p["Cz"]*max(.02, 1+p["cz1"]*u[k]); re = p["RE"]*max(.3, 1+p["re1"]*u[k]) if "REl" not in p else p["REl"][k]; cz = p["Czl"][k] if "Czl" in p else cz; ye = 1/re+1/(p["Rz"]+1/(1j*W*cz))+1j*W*8e-15; d = Y[:, 1, 1]+ye; q = lambda a, b: (Y[:, a, b]-Y[:, a, 1]*Y[:, 1, b]/d)*m[k]
        o.append((q(0, 0), q(2, 0), q(2, 2), (6.25e-3*m[k], re/m[k], cz*m[k], p["Rz"]/m[k])))
    return m, o


def ztl(T, w, d):
    s = np.sqrt(1j*F/30e9); return (tab(T, "Rdc", w)+tab(T, "R30", w)*s*np.sqrt(2)*.7071+1j*W*tab(T, "L", w))*d


class Net:
    """nodal admittance matrix over all frequencies"""
    def __init__(s): s.e = []; s.g = []; s.n = 0
    def node(s): s.n += 1; return s.n-1
    def y(s, a, b, y): s.e.append((a, b, np.broadcast_to(np.asarray(y, complex), F.shape)))
    def raw(s, i, j, y): s.g.append((i, j, np.broadcast_to(np.asarray(y, complex), F.shape)))
    def mat(s, k=1.):
        Y = np.zeros((len(F), s.n, s.n), complex)
        for a, b, y in s.e:
            Y[:, a, a] += y
            if b is not None: Y[:, b, b] += y; Y[:, a, b] -= y; Y[:, b, a] -= y
        for i, j, y in s.g: Y[:, i, j] += k*y
        return Y
    def solve(s, R, scale=None):
        """banded solve (the network is a ladder): x of shape (freq, nodes, rhs); scale {index in s.g: factor} -> also the phase of det of each scaled variant"""
        kb = max([abs(a-b) for a, b, _ in s.e if b is not None]+[abs(i-j) for i, j, _ in s.g]+[1]); n = s.n; nf = len(F); top = 2*kb; A = np.zeros((nf, n, 3*kb+1), complex)          # A[f, col, row-col+2kb]
        for a, b, y in s.e:
            A[:, a, top] += y
            if b is not None: A[:, b, top] += y; A[:, b, a-b+top] -= y; A[:, a, b-a+top] -= y
        for i, j, y in s.g: A[:, j, i-j+top] += y
        X = np.empty((nf, n, R.shape[1]), complex); D = []
        for q in range(nf): lu, pv, _ = GBTRF(np.asfortranarray(A[q].T), kb, kb); X[q] = GBTRS(lu, kb, kb, R.astype(complex), pv)[0]
        for sc in (scale or []):
            B = A.copy(); d = np.empty(nf, complex)
            for g, m in sc.items(): i, j, y = s.g[g]; B[:, j, i-j+top] += (m-1)*y
            for q in range(nf): lu, pv, _ = GBTRF(np.asfortranarray(B[q].T), kb, kb); u = lu[top]; d[q] = np.prod(u/abs(u))*(-1)**np.sum(pv != np.arange(n))
            D.append(d)
        return X, D


def solve(p):
    p = {**P0, **p}; N, d = p["N"], p["pitch"]*1e-6; m, c = cells(p); u = np.linspace(0, 1, N+1)
    NS = p.get("NS", N); G = "pl" in p; pl = p.get("pl"); lxl = p.get("lxl"); kx = p.get("wk")          # G: free geometry. pl: tap spacings, lxl: extra input-line length per spacing, wk: rail widths at equidistant knots, xj: start of the junction (um from the head), all in um
    FF = bool(p.get('ff')); NI = N if FF else NS; SG = np.r_[np.ones(NS), p.get('sg', [1.]*(N-NS))] if FF else np.ones(NS)          # ff: the stations are fed by a pilot line, the continuation of the input line (index 1.84, faster than the light); sg: their polarity
    # ---- input line
    n = Net(); src = n.node(); a = n.node(); n.y(src, None, 1/50); n.y(src, None, 1j*W*22e-15); n.y(src, a, 1/(1j*W*LPIL)); n.y(a, None, 1j*W*20e-15); base = []; dk = lambda k: (1 if k in (0, N) or p['kind'] != 'co' else 1+p['gp']*((k-1)/max(N-2, 1)-.5))
    for k in range(NI+1):
        w = p["wi0"]+(p["wi1"]-p["wi0"])*u[k*N//NS] if k < NS or not FF else p['wp']; ns = 2 if k in (0, NI) else 3 if not G else max(2, int(np.ceil((pl[k-1]+lxl[k-1])/120))); l = (d*dk(k)+p['lx']*1e-6)*(.5 if k in (0, N) else 1)/ns if not G else 1e-6*(60 if k in (0, NI) else pl[k-1]+lxl[k-1])/ns
        for _ in range(ns):
            b = n.node(); y = 1j*W*tab(EL, "C", w)*l/2; n.y(a, None, y); n.y(b, None, y); n.y(a, b, 1/ztl(EL, w, l)); a = b
        if k < NI: b = n.node(); n.y(a, b, 1/(1j*W*LBT)); n.y(b, None, 1j*W*CWB*m[k]**.5+c[k][0]); base.append(b)
    n.y(a, None, 1/p["Rti"]); r = np.zeros((n.n, 1)); r[src] = 2/50.      # 1 V matched incident wave per side
    Vb = n.solve(r)[0][:, :, 0]; s11 = Vb[:, src]-1; vb = Vb[:, base].T
    # ---- collector side
    n = Net(); V = p["Vc"]-p["Va"]; NJ = p["NJ"]; Cj = cj(V)*NJ**.5; Rj = RSJ/NJ; w8 = []; pos = []; taps = []; dd = p['dd']; kph = np.pi/(vpil(V)*10)*NJ**.5*(1+dd*p['kcs']); JX = jt(p['js'], V) if 'js' in p else None; Cj, Rj, kph = (JX['C'], JX['Rs'], JX['k']) if JX else (Cj, Rj, kph); BLU = mixl(p['uc']) if p['uc'] else BL; ks = 1+dd*(p['kst']-1); kj = 1+dd*(4*p['kcs']-1)       # rad per V and mm of one arm
    lam = lambda f: (p.get("lam0", 0.)+(p.get("lam1", 0.)-p.get("lam0", 0.))*f)*1e-12; den = []
    def seg(a, w, l, fill, eic=False, bare=False, u=0.):
        """one line segment, junction at its centre; returns end node"""
        T = EL if eic else BLU if bare else PL; b = n.node(); mid = n.node(); z = ztl(T, w, l*1e-6/2); n.y(a, mid, 1/z); n.y(mid, b, 1/z); l3 = l*1e-3
        if eic: n.y(mid, None, 1j*W*tab(T, "C", w)*l*1e-6)
        else:
            j = 1j*W*Cj*l3*fill*kj; q = 1+1j*W*Rj*Cj-W*W*lam(u)*(Cj+(tab(T, "Ctop", w)*1e-3 if lam(u) else 0)); ct = tab(T, "Ctop", w)*fill*l*1e-6; n.y(mid, None, 1j*W*(tab(T, "C0", w)+ks*fill*(tab(T, "Ctop", w)+(.2 if not lam(u) else .06)*tab(T, "Cstem", w)))*l*1e-6+j/q if not lam(u) else 1j*W*(tab(T, "C0", w)+.06*fill*tab(T, "Cstem", w))*l*1e-6+(j+1j*W*ct)/q); den.append(q); w8.append((mid, fill*l3)); pos.append(l)
        return b
    a = n.node(); L = 0.
    def cell(a, k, pad):
        ch = n.node(); n.y(ch, None, 1j*W*CWO+c[k][2])
        if pad: q = n.node(); n.y(ch, q, 1/(1j*W*LRISC)); n.y(q, None, 1j*W*CPADE); n.y(q, a, 1/(1j*W*LPIL)); n.y(a, None, 1j*W*CPADP)
        else: n.y(ch, a, 1/(1j*W*LRISE)); n.y(a, None, 1j*W*9e-15)
        taps.append(ch)
    act = []
    if G:
        n.y(a, None, 1/p["Rh"]+1j*W*10e-15); ls = [p["exh"]*100]+list(pl)+[p["Ltail"]]; lt = sum(ls); lp = min(p["xj"], lt); x = 0.; xt = lt-p["Ltail"]+p["cov"]; kn = np.linspace(0, lt, len(kx))
        for k in range(N+1):
            ns = max(1, int(np.ceil(ls[k]/90))); hl = ls[k]/ns/2; TS_ = np.cumsum(ls[:-1])[NS:]; fr = lambda x: 1-min(1, sum(max(0, min(x+hl, q+p.get('gst', 0.)/2)-max(x-hl, q-p.get('gst', 0.)/2)) for q in TS_)/(2*hl))
            for _ in range(ns): xc = x+ls[k]/ns/2; a = seg(a, np.interp(xc, kn, kx), ls[k]/ns, p["F2"]*(xc >= p["xj"])*fr(xc), bare=xc > xt and (NS == N or min(abs(xc-q) for q in np.cumsum(ls[:-1])[NS:]) > p.get("cst", 110.)), u=np.clip((xc-p["xj"])/(lt-p["xj"]), 0, 1)); x += ls[k]/ns
            if k < N:
                cell(a, k, True)
                if p.get('chk') and k == CHK['k']: n.y(a, None, ychk())
                if k >= NI: b = n.node(); y = 1j*W*p["Cc"]; n.y(a, None, 1j*W*13e-15); n.y(b, None, c[k][0]+1j*W*CWB*m[k]**.5+1j*W*.04*p["Cc"]+1/3000.); [n.raw(i, j, y) for i in (a, b) for j in (a, b)]; n.g.append((taps[-1], b, c[k][1])); act.append((len(n.g)-1, b, k))
        n.y(a, None, 1/(p["Rt"]+1j*W*p["Lt"])); head = p["Rh"]
    elif p["kind"] == "co":
        n.y(a, None, 1/p["Rh"]+1j*W*10e-15); lp = p["xe"]*p["pitch"]*(N-1+p["exh"]+p["ext"]); lt = lh = p["pitch"]*(N-1+p["exh"]+p["ext"]); lt += p["Ltail"]; x = 0.
        for k in range(N+1):
            ls = p["pitch"]*(p["exh"] if k == 0 else p["ext"] if k == N else 1+p['gp']*((k-1)/max(N-2, 1)-.5)); ns = max(1, int(np.ceil(ls/75)))
            for _ in range(ns):
                t = (x+ls/ns/2)/lh; a = seg(a, p["w0"]+(p["w1"]-p["w0"])*t, ls/ns, (p["F0"]+(p["F1"]-p["F0"])*t)*(t >= p["xe"])); x += ls/ns
            if k < N: cell(a, k, True)
        ns = int(np.ceil(p["Ltail"]/75))
        for i in range(ns): a = seg(a, p["w2"]+(p["w3"]-p["w2"])*(i+.5)/ns, p["Ltail"]/ns, p["F2"], bare=(i+.5)*p["Ltail"]/ns > p["cov"])
        n.y(a, None, 1/(p["Rt"]+1j*W*p["Lt"])); head = p["Rh"]      # far-end resistor on the PIC
    else:
        n.y(a, None, 1/p["Rb"]+1j*W*30e-15); lp = 0.
        for k in range(N+1):
            ls = p["pitch"]*(.5 if k in (0, N) else 1); w = p["wo0"]+(p["wo1"]-p["wo0"])*u[k]
            for _ in range(3): a = seg(a, w, ls/3, 0, True)
            if k < N: cell(a, k, False)
        q = n.node(); n.y(a, None, 1j*W*CPADE); n.y(a, q, 1/(1j*W*LPIL)); n.y(q, None, 1j*W*CPADP); a = q; lt = p["Lm"]*1e3; ns = int(np.ceil(lt/75))
        for i in range(ns): a = seg(a, p["w0"]+(p["w1"]-p["w0"])*(i+.5)/ns, lt/ns, p["F0"], bare=True)
        n.y(a, None, 1/(p["Rt"]+1j*W*p["Lt"])); head = p["Rb"]
    r = np.zeros((n.n, NI)); r[taps[:NI], range(NI)] = -SG; Z, dz = n.solve(r, [{i: 1.4 for i, _, _ in act}, {i: 0. for i, _, _ in act}] if act else None); wind = 0.
    if act:
        d = dz[0]/dz[1]; wind = np.unwrap(np.angle(d)); wind = max(abs(wind[-1]-wind[0]), np.ptp(wind)*.7)          # stability: no encirclement with 1.4 x the gain of the line-sensing cells
    z = np.cumsum(pos)-np.array(pos)/2; wt = np.array([b for _, b in w8])[:, None]*np.exp(-1j*W*(lt-z)[:, None]*1e-6*NG*(1+p['mx'])/C0L)/(np.array(den) if den else 1.)*kph; mids = [a for a, _ in w8]
    Tph = np.einsum("fmk,mf->kf", Z[:, mids], wt)*np.array([q[1] for q in c[:NI]]); Tv = Z[:, taps].transpose(2, 1, 0)*np.array([q[1] for q in c[:NI]])[:, None]       # phase and collector voltages per volt at base k
    fill = sum(b for _, b in w8)*1e-1; loss = (LPAS+((LOSS-LPAS)*NJ if not JX else JX['loss']))*fill+LPAS*((lt-lp)*1e-4*(1+p['mx'])-fill)-(LPAS-LGAP)*(N-NS)*p.get('gst', 0.)*1e-4+.02*np.ceil(p['mx']*lt/200); RT = 1/(1/head+1/p["Rt"]); VTT = p["Vc"]+p["Itot"]/2*(RT if not p.get("chk") else CHK["Rdc"])
    return dict(p=p, m=m, c=c, s11=s11, vb=vb, Tph=Tph, Tv=Tv, loss=loss, VTT=VTT, power=VTT*p["Itot"]*1.0+.012*2.35, L=lt, Vj=Z[:, mids], NS=NI, wind=wind, Ib=np.array([Z[:, b].T*c[k][1]*np.array([q[1] for q in c[:NI]]) for _, b, k in act]), Ibias=[c[k][3][0] for _, _, k in act])      # Ib: signal current of the line-sensing cells


def up(H):
    """interpolate a response to the FFT grid (bulk delay removed first)"""
    k = np.arange(1, 22); t = -np.polyfit(W[k], np.unwrap(np.angle(H[k])), 1)[0]; g = H*np.exp(1j*W*t); f = np.r_[0, F]; g = np.r_[g[0].real, g]; o = np.interp(FR, f, g.real)+1j*np.interp(FR, f, g.imag); return np.where(FR > F[-1], 0, o*np.exp(-2j*np.pi*FR*t))


def waves(s, volts=False, scale=1.):
    """PAM4 light (relative to the on-chip laser power) and collector voltages (deviation from bias, per side). 5-tap Tx FFE inside the 0.9 Vppd peak limit"""
    p = s["p"]; c = np.array(p["c"]); tx = np.r_[c[:2], 1-abs(c).sum(), c[2:]]; X = txspec(tx, p.get('lvp', 0.), p.get('lut'))*p["veff"]/2*scale; ph = 0; vc = np.zeros((p["N"], N)) if volts else None; VT = .0287*(273+p["T"])/333; I = []; NS = s["NS"]; ib = np.zeros((len(s["Ibias"]), N))
    for k in range(NS):
        I0, RE, C, RS = s["c"][k][3]; vb = np.fft.irfft(X*up(s["vb"][k]), N); G = 1/(2*(VT/I0+1/(1/RE+1/(RS+1/(1j*W*C)))));  fn = pairab if p.get("ab") and k >= p["N"]-len(p["sg"]) else pair; i = np.fft.rfft(fn(vb, I0, RE, C, RS, VT)/scale)        # vb: differential base voltage (2 x half, incident wave is half)
        ph = ph+i*up(s["Tph"][k]/G)
        for b in range(len(ib)): ib[b] += np.fft.irfft(i*up(s["Ib"][b][k]/G), N)/2
        if volts:
            for j in range(p["N"]): vc[j] += np.fft.irfft(i*up(s["Tv"][k][j]/G), N)/2
    ph = ph*up(CORR) if np.any(CORR != 1) else ph; dphi = -np.fft.irfft(ph, N); P = 10**(-s["loss"]/10)*.5*(1+np.sin(dphi-np.radians(p["off"]))); s["ibpk"] = [float(abs(b).max()/q) for b, q in zip(ib, s["Ibias"])]; return (P, dphi, vc) if volts else P


def metrics(p, full=False, **k):
    s = solve(p); P, ph, vc = waves(s, True)
    v, o, w = (rxtrue if full else rxfast)(P); z = np.fft.irfft(np.fft.rfft(P)*BE, N); er_ = 10*np.log10(max(1e-3, settled(z, True))) if o > 1e-3 else 0; e = s["Tph"].sum(0); eo = 20*np.log10(abs((s["Tph"]*s["vb"]).sum(0)*CORR)+1e-12); eo -= eo[0]; b = F[np.argmax(eo < -3)]/1e9 if eo.min() < -3 else 160.
    f = (F > 1e9) & (F < 54e9); return dict(TD=v, OMA=10*np.log10(max(o, 1e-4)), ER=er_, S11=20*np.log10(abs(s["s11"][f]).max()), BW=b, pk=eo.max(), vmax=s["p"]["Vc"]+vc.max(), vmin=s["p"]["Vc"]+vc.min(), phpp=float(np.ptp(ph)), loss=s["loss"], VTT=s["VTT"], PW=s["power"], L=s["L"], s=s, P=P, eo=eo, vc=vc)


if __name__ == "__main__":
    import time
    for p in (dict(), dict(kind="conv", pitch=220.)):
        t = time.time(); r = metrics(p); print({k: round(float(v), 2) for k, v in r.items() if np.ndim(v) == 0 and k != "s"}, round(time.time()-t, 2), "s")
