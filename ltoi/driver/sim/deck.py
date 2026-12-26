"""Transistor-level netlist of the whole assembly (EIC + copper pillars + PIC), both sides explicit so that differential and common mode are covered.
Node order: side "p" / "n" is the input polarity; half cell p pulls rail cp. PIC rails at y = +/-68 um over / under the anode bus (ground).
design(p): optimiser dictionary -> quantised, drawable cells. core(D, **k): netlist. ac(), tran(), dc() run ngspice."""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H+"/../em"]
from ng import run, lib
from functools import lru_cache
from scipy.optimize import least_squares
import model as M, rx
from model import CJ0, VBI, MJ, RSJ, LOSS, LPAS, NG, C0L, vpil
_vg = np.linspace(-.6, 9, 961); _ph = np.concatenate([[0], np.cumsum((1/vpil(_vg[1:])+1/vpil(_vg[:-1]))/2*np.diff(_vg))])*np.pi/10     # rad per mm of one arm against reverse bias, NJ = 1
HP = json.load(open(H+"/../data/pic_modes.json")) if os.path.exists(H+"/../data/pic_modes.json") else None
q25 = lambda w: max(2., round(4*w)/4)


def junc(D):
    """junction of this design: (C0 F/mm, Vbi, m, Rs ohm mm, phase table rad/mm on _vg, doped loss dB/cm, local slope rad/V/mm)"""
    if "js" not in D: s = D["NJ"]**.5; return CJ0*s, VBI, MJ, RSJ/D["NJ"], _ph*s, (LOSS-LPAS)*D["NJ"], np.pi/(vpil(D["Vc"]-D["Va"])*10)*s
    return _junc(D["js"], round(D["Vc"]-D["Va"], 3))
@lru_cache(None)
def _junc(js, vb):
    t = M.jt(js); i = t["V"] <= 4.; r = least_squares(lambda q: q[0]*(1+t["V"][i]/q[1])**-q[2]/(t["C"][i]*1e15)-1, [t["C"][0]*1e15, .9, .4], bounds=([10, .3, .1], [900, 4, 1.2])).x; b = M.jt(js, vb); ph = np.interp(_vg, t["V"], t["phi"]); ph = np.where(_vg < 0, _vg*(t["phi"][1]/t["V"][1]), ph); return r[0]*1e-15, r[1], r[2], b["Rs"], ph, b["loss"], b["k"]


def design(p):
    p = {**M.P0, **p}; N = p["N"]; m = M.weights(p); nx = np.clip(np.round(6*m), 4, 10).astype(int); u = np.linspace(-.5, .5, N); U = np.linspace(0, 1, N+1); dk = [1+p["gp"]*((k-1)/max(N-2, 1)-.5) if 0 < k < N else 1 for k in range(N+1)]
    D = dict(N=N, nx1=nx.tolist(), nx2=[int(np.clip(round(n*2/3), 2, 8)) for n in nx], I=[float(12.5e-3*n/6) for n in nx], RE=float(p["RE"]), Rz=float(p["Rz"]), Cz=[float(p["Cz"]*max(.02, 1+p["cz1"]*v)) for v in u],
             wi=[q25(p["wi0"]+(p["wi1"]-p["wi0"])*v) for v in U], pitch=[round(p["pitch"]*d) for d in dk[1:N]], lx=float(p["lx"]), Rti=float(p["Rti"]), ext=float(p["ext"]*p["pitch"]), exh=float(p["exh"]*p["pitch"]),
             w0=float(p["w0"]), w1=float(p["w1"]), w2=float(p["w2"]), w3=float(p["w3"]), xe=float(p["xe"]), F0=float(p["F0"]), F1=float(p["F1"]), F2=float(p["F2"]), Ltail=float(p["Ltail"]), Rt=float(p["Rt"]), Lt=float(p["Lt"]), Rh=float(p["Rh"]) if p["Rh"] < 700 else 1e6,
             NJ=float(p["NJ"]), off=float(p["off"]), mx=float(p["mx"]), c=[float(v) for v in p["c"]], Vc=float(p["Vc"]), Va=round(float(p["Va"]), 2), cov=float(p["cov"]))
    D["VTT"] = round(D["Vc"]+sum(D["I"])/2/(1/D["Rt"]+1/D["Rh"]), 2); return D


def design2(p):
    """head cells + line-sensing CTLE cells (ctle.py result) -> quantised, drawable cells. RE, Rz, Cz stay per 12.5 mA unit"""
    p = {**M.P0, **p}; N, NS = p["N"], p["NS"]; m = M.weights(p); nx = np.round(6*m).astype(int); nx[:NS] = np.clip(nx[:NS], 3, 10 if NS < 8 else 8); nx[NS:] = np.clip(nx[NS:], 1, 6); n2 = [int(np.clip(round(n*(.75 if NS > 7 and k < NS else 2/3)), 2, 8)) for k, n in enumerate(nx)]          # wide cascode: margin against the base-loop oscillation
    D = dict(N=N, NS=NS, nx1=nx.tolist(), nx2=n2, I=[float(12.5e-3*n/6) for n in nx], REl=[float(v) for v in p["REl"]], Rz=max(20., float(p["Rz"])), Cz=[float(v) for v in p["Czl"]], Cc=float(p["Cc"]) if N > NS else 0., wi=[q25(v) for v in np.linspace(p["wi0"], p["wi1"], NS+1)], pitch=[round(v) for v in p["pl"]], lx=0., Rti=float(p["Rti"]), exh=float(p["exh"]*100), ext=0.,
             wk=[float(v) for v in p["wk"]], xj=float(p["xj"]), F2=float(p["F2"]), Ltail=float(p["Ltail"]), Rt=float(p["Rt"]), Lt=float(p["Lt"]), Rh=float(p["Rh"]), NJ=float(p["NJ"]), off=float(p["off"]), mx=0., xe=0., c=[float(v) for v in p["c"]], Vc=float(p["Vc"]), Va=round(float(p["Va"]), 2), cov=130., gst=float(p.get("gst", 0.)), cst=M.CST, **(dict(js=float(p["js"]), uc=float(p["uc"]), lvp=float(p.get("lvp", 0.)), Rbs=float(os.environ.get("RBS", 14)), Rbk=20.) if "js" in p else {}))
    D["VTT"] = round(D["Vc"]+sum(D["I"])/2*(M.CHK["Rdc"] if p.get("chk") else 1/(1/D["Rt"]+1/D["Rh"])), 2); D.update({k: p[k] for k in ("chk", "lut") if k in p})
    if float(os.environ.get("CXF", 0)): D["CXF"] = float(os.environ["CXF"])
    if p.get("ff"): D.update(ff=1, sg=[float(v) for v in p["sg"]], Cc=0., wi=D["wi"][:NS]+[q25(p["wp"])]*(N-NS+1), lxs=[0.]*(NS-1)+[round(v) for v in p["lxl"][NS-1:]], nx2=[max(2, int(round(n*.75))) for n in D["nx1"]])          # stations fed forward by the pilot line
    return D


K0 = dict(CXN='r', VCAS=2.35, VBB=1.6, T=60, corner="typ", k_r=1., k_c=1., k_i=1., Lcb=5e-12, Rcb=1., Ccb=.9e-12, Rsn=13., Csn=400e-15, Lsn=8e-12, Vdeg=.15, nxt=10, Cwt=33e-15, Cwm=5e-15, Cwe=8e-15, CWO=5e-15, CWB=5.5e-15, LBT=12.4e-12, LRISE=15e-12, CIO=1.6e-15, LPIL=16e-12, CPADE=10e-15,
          CPADP=6e-15, k_cj=1., k_lp=1., k_cp=1., Lsup=0., Ligx=0., Ctt=0., dV=0., Lx=45e-12, Cx=8e-15, boost=1., Lpin=16e-12, Cpin=20e-15, Lgnd=0., Lcbk=5e-12, Rcbk=1., Rgc=1e-3, CXF=0., RXF=5., LXF=0., CXW=0., Lge=2e-12)          # CXF: cross capacitor from each head base to the opposite rail (passive feed-forward peaking, cancels CIO), RXF in series

if M.ENVT == "new": K0.update(LPIL=8e-12, CPADE=4e-15, CPADP=2.5e-15, Lpin=8e-12, Cpin=8e-15, Lcb=2.8e-12, Rcb=.6, Ccb=1.35e-12, LBT=8e-12, Lgnd=1.2e-12)          # 20 um pillars, 15 um gap; cascode-base capacitor on both sides of the head cells


@lru_cache(None)
def skin(Rdc, R30):
    """two parallel R-L sections in series with Rdc: conductor loss from dc to 160 GHz"""
    f = np.logspace(8, 11.2, 40); w = 2j*np.pi*f; T = np.hypot(Rdc, R30*np.sqrt(f/30e9)); z = lambda p: Rdc+sum(r*w*l/(r+w*l) for r, l in zip(np.exp(p[::2]), np.exp(p[1::2])))
    return np.exp(least_squares(lambda p: np.log(z(p).real/T), np.log([R30*.7, R30*.7/5e10, R30*2, R30*2/5e11])).x)


def pair_seg(n, A, B, l, q):
    """one section (l in m) of a symmetric coupled pair; q: Lo, Le, Co, Ce, Rdc, R30 per metre and side"""
    o = []; r1, l1, r2, l2 = skin(round(q["Rdc"], 3), round(q["R30"], 3)); Ls, Lm = (q["Lo"]+q["Le"])/2, (q["Le"]-q["Lo"])/2; Cg, Cm = q["Ce"], (q["Co"]-q["Ce"])/2
    for s, a, b in zip("pn", A, B):
        x = f"{n}{s}"; o += [f"C{x}a {a} 0 {Cg*l/2:.5g}", f"C{x}b {b} 0 {Cg*l/2:.5g}", f"L{x} {a} {x}1 {Ls*l:.5g}", f"R{x} {x}1 {x}2 {q['Rdc']*l:.5g}", f"R{x}s {x}2 {x}3 {r1*l:.5g}", f"L{x}s {x}2 {x}3 {l1*l:.5g}", f"R{x}t {x}3 {b} {r2*l:.5g}", f"L{x}t {x}3 {b} {l2*l:.5g}"]
    if abs(Cm) > 1e-16: o += [f"C{n}ma {A[0]} {A[1]} {Cm*l/2:.5g}", f"C{n}mb {B[0]} {B[1]} {Cm*l/2:.5g}"]
    if abs(Lm/Ls) > 1e-4: o.append(f"K{n} L{n}p L{n}n {Lm/Ls:.5f}")
    return "\n".join(o)


T1 = lambda T, k, w: float(np.interp(w, [q["w"] for q in T], [q[k] for q in T]))
def eicq(w): L, C = T1(M.EL, "L", w), T1(M.EL, "C", w); return dict(Lo=L, Le=L*1.02, Co=C, Ce=C*.985, Rdc=T1(M.EL, "Rdc", w), R30=T1(M.EL, "R30", w))      # the two input lines are nearly uncoupled (60 um apart, 11 um above ground)
def picq(w, fill, bare, k_c=1., uc=0.):
    T = (M.mixl(uc) if uc else M.BL) if bare else M.PL; E = T if "Ce" in T[0] else HP["bare" if bare else "eic"]; leg = "Ce" not in T[0]; st = M.P0["veff"]*0+fill*(T1(T, "Ctop", w)+.2*T1(T, "Cstem", w)); return dict(Lo=T1(T, "L", w), Le=T1(E, "Le", w), Co=(T1(T, "C0", w)+st)*k_c, Ce=(T1(E, "Ce", w)*(T1(T, "C0", w)/T1(M.BL, "C0", w) if bare and uc and leg else 1)+st*.9)*k_c, Rdc=T1(T, "Rdc", w), R30=T1(T, "R30", w))


def segs(D, d=75.):
    """electrode sections: list of (length um, width um, fill, bare, tap index or None at the far end of the section)"""
    N = D["N"]; ls = [D["exh"]]+list(D["pitch"])+[D["ext"]]; lh = sum(ls); x = 0; o = []
    if "wk" in D:                                         # free electrode: widths at equidistant knots, junction from xj on; EIC metal only near the CTLE stations
        ls = ls[:-1]+[D["Ltail"]]; lt = sum(ls); kn = np.linspace(0, lt, len(D["wk"])); T = np.cumsum(ls[:-1]); lh = T[D["NS"]-1]+D["cov"]
        for k, l in enumerate(ls):
            n = max(1, int(np.ceil(l/(d if D.get("gst", 0.) == 0 and not D.get("wst") else D.get("dseg", 50.)))))
            for i in range(n): xc = x+l/n/2; near = D.get("wst") and D["NS"] < N and min(abs(xc-T[D["NS"]:])) < D["Lst"]/2; o.append([l/n, float(D["wst"]) if near else float(np.interp(xc, kn, D["wk"])), D["F2"]*(xc >= D["xj"] and (D["NS"] == N or min(abs(xc-T[D["NS"]:])) > D.get("gst", 0.)/2)), bool(xc > lh and (D["NS"] == N or min(abs(xc-T[D["NS"]:])) > D.get("cst", 110.))), k if i == n-1 and k < N else None]); x += l/n
        return o
    for k, l in enumerate(ls):
        n = max(1, int(np.ceil(l/d)))
        for i in range(n): t = (x+l/n/2)/lh; o.append([l/n, D["w0"]+(D["w1"]-D["w0"])*t, (D["F0"]+(D["F1"]-D["F0"])*t)*(t >= D["xe"]), False, k if i == n-1 and k < N else None]); x += l/n
    n = int(np.ceil(D["Ltail"]/d)); o += [[D["Ltail"]/n, D["w2"]+(D["w3"]-D["w2"])*(i+.5)/n, D["F2"], (i+.5)*D["Ltail"]/n > D.get("cov", 0.), None] for i in range(n)]; return o


def core(D, **k):
    p = {**K0, **D.get("dk", {}), **k}; N = D["N"]; NS = D.get("NS", N); NS = N if D.get("ff") else NS; NH_ = D.get("NS", N); X_ = D.get("lxs", [0.]*(N-1)); REl = D.get("REl", [D.get("RE")]*N); o = [lib(p["corner"]), f".temp {p['T']}"]; kr, kc = p["k_r"], p["k_c"]; NJ = D["NJ"]
    # ---- input line
    A = ("ip", "in"); o += [f"Lpin{s} {s}0 i{s} {p['Lpin']}\nCpa{s} {s}0 0 22f\nCpb{s} i{s} 0 {p['Cpin']}" for s in "pn"]
    ls = [D["pitch"][0]/2]+[a+b for a, b in zip(D["pitch"][:NS-1], X_)]+[D["pitch"][NH_-2]/2]; j = 0
    for i in range(NS+1):
        l = (ls[i]+D["lx"]*(.5 if i in (0, NS) else 1))*1e-6; ns = max(2, int(np.ceil(l*1e6/70)))
        for _ in range(ns): j += 1; B = (f"ip{j}", f"in{j}"); o.append(pair_seg(f"i{j}x", A, B, l/ns, eicq(D["wi"][i]))); A = B
        if i < NS: o += [f"Lbt{s}{i} {a} b{s}{i} {p['LBT']}\nCwb{s}{i} b{s}{i} 0 {p['CWB']*(D['nx1'][i]/6)**.5}\nCio{s}{i} b{s}{i} r{s}{i} {p['CIO']}" for s, a in zip("pn", A)]
        if i < NS and D.get("CXF", p["CXF"]): o += [f"Cxf{s}{i} b{s}{i} xf{s}{i} {D.get('CXF', p['CXF'])*(D['nx1'][i]/8)*p['k_c']:.4g}\nRxf{s}{i} xf{s}{i} xg{s}{i} {p['RXF']}\nLxf{s}{i} xg{s}{i} {p['CXN']}{z}{i} {p['LXF']+1e-16}\nCxw{s}{i} xg{s}{i} 0 {p['CXW']+1e-19}\nCxg{s}{i} xf{s}{i} 0 {.06*D.get('CXF', p['CXF'])*(D['nx1'][i]/8):.4g}" for s, z in zip("pn", "np")]
    o += [f"Rti{s} {a} {'vbh' if D.get('VBH') else 'vbb'} {D['Rti']*kr}" for s, a in zip("pn", A)]
    if D.get("VBH"): o.append((f"Irefh vcas irh {p['REP']}\nXTRh irh vbhr eth 0 npn13G2 Nx=2\nRTRh eth 0 {p['RTH']*kr}\nXBHh vcas irh vbh 0 npn13G2 Nx=2\nRBTh vbh vbhr 100\nRBHh vbh 0 {1000*kr}\nCirh irh 0 .5p\nCvbh vbh 0 4p" if p.get("REP") else f"Vbh vbh 0 {D['VBH']}")+f"\nVch vch 0 {D.get('VCH', p['VCAS'])*p['VCAS']/K0['VCAS']}")          # class-AB head: base bias from a replica mirror (REP = its reference current: the mirror as drawn, else an ideal source), own cascode rail
    # ---- cells
    for i in range(NS, N):                                # line-sensing CTLE: base of half p from the pad of rail n and vice versa, coupled by Cc; two tails, emitters joined only through Rz - Cz
        m = D["nx1"][i]/6
        for s, z in zip("pn", "np"):
            o += [f"Lx{s}{i} {'la%s%d' % (z, i) if D.get('LA') else 'q%s%d' % (z, i)} y{s}{i} {p['Lx']}\nCx{s}{i} y{s}{i} 0 {p['Cx']}\nCc{s}{i} y{s}{i} b{s}{i} {D['Cc']*kc}\nCcg{s}{i} b{s}{i} 0 {p['CWB']*m**.5+.04*D['Cc']:.4g}\nRbb{s}{i} b{s}{i} vbb {3000*kr}",
                  f"XQ{s}{i} m{s}{i} bi{s}{i} e{s}{i} 0 npn13G2 Nx={D['nx1'][i]}", f"XC{s}{i} c{s}{i} vb{s}{i} m{s}{i} 0 npn13G2v Nx={D['nx2'][i]} le=5e-6", f"Rbs{s}{i} b{s}{i} bi{s}{i} {max(D.get('Rbk', 0.)*kr, 1e-3)}", f"RZ{s}{i} e{s}{i} z{s}{i} {D['Rz']/m*kr}", f"Rcb{s}{i} vb{s}{i} vl{s}{i} {p['Rcbk']}\nLcb{s}{i} vl{s}{i} vx{s}{i} {p['Lcbk']}\nCcb{s}{i} vx{s}{i} 0 {.9e-12*kc}\nRvc{s}{i} vx{s}{i} vcas {20*kr}",
                  f"Cwm{s}{i} m{s}{i} 0 {p['Cwm']/2}\nCwe{s}{i} e{s}{i} 0 {p['Cwe']}\nCwo{s}{i} c{s}{i} 0 {p['CWO']}\nLri{s}{i} c{s}{i} q{s}{i} {p['LRISE']}\nCpe{s}{i} q{s}{i} 0 {p['CPADE']}\nLpi{s}{i} q{s}{i} r{s}{i} {p['LPIL']}\nCpp{s}{i} r{s}{i} 0 {p['CPADP']}",
                  f"XT{s}{i} e{s}{i} vbt{i} et{s}{i} 0 npn13G2 Nx=2\nRT{s}{i} et{s}{i} {'0' if s == 'n' else '0'} {(2*D['RT'][i] if 'RT' in D else 2*p['Vdeg']/D['I'][i])*kr}"]
        o += [f"CZ{i} zp{i} zn{i} {D['Cz'][i]*m*kc/2}\nCZg{i} zp{i} 0 4f\nCZh{i} zn{i} 0 4f\nRbt{i} vbt{i} vbk 100\nCbt{i} vbt{i} 0 500f"]
    if N > NS: o.append(f"Irefk vcas irefk {2.5e-3*p['boost']*p['k_i']}\nXTRk irefk vbtk etk 0 npn13G2 Nx=2\nRTRk etk 0 {p['Vdeg']/2.5e-3*kr}\nXBHk vcas irefk vbk 0 npn13G2 Nx=2\nRBTk vbk vbtk 100\nRBHk vbk 0 {1000*kr}\nCbtk vbk 0 2p\nCirk irefk 0 2p")
    for i in range(NS):
        m = D["nx1"][i]/6; ts = 1. if i < NH_ else max(.2, D["nx1"][i]/8); inv = i >= NH_ and D["sg"][i-NH_] < 0; to = dict(p="n", n="p") if inv else dict(p="p", n="n")
        for s in "pn":
            o += [f"XQ{s}{i} m{s}{i} bi{s}{i} e{s}{i} 0 npn13G2 Nx={D['nx1'][i]}", f"XC{s}{i} c{s}{i} vb{s}{i} m{s}{i} 0 npn13G2v Nx={D['nx2'][i]} le=5e-6", f"Rbs{s}{i} b{s}{i} bi{s}{i} {max(D.get('Rbs', 0.)/m*kr, 1e-3)}", f"RE{s}{i} e{s}{i} t{i} {REl[i]/m*kr}", f"RZ{s}{i} e{s}{i} z{s}{i} {D['Rz']/m*kr}", f"CZ{s}{i} z{s}{i} t{i} {D['Cz'][i]*m*kc}\nCZg{s}{i} z{s}{i} 0 4f",
                  f"Rcb{s}{i} vb{s}{i} vl{s}{i} {p['Rcb']}\nLcb{s}{i} vl{s}{i} vx{s}{i} {p['Lcb']+1e-16}\nCcb{s}{i} vx{s}{i} {'gc%d' % i if p['Lgnd'] else 0} {p['Ccb']*kc}\nRvc{s}{i} vx{s}{i} {'vch' if D.get('VBH') else 'vcas'} {20*kr}", f"Cwm{s}{i} m{s}{i} 0 {p['Cwm']}\nCwe{s}{i} e{s}{i} 0 {p['Cwe']}\nCwo{s}{i} c{s}{i} 0 {p['CWO']}",
                  f"Lri{s}{i} c{s}{i} q{s}{i} {p['LRISE']}\nCpe{s}{i} q{s}{i} 0 {p['CPADE']}\nLpi{s}{i} q{s}{i} r{to[s]}{i} {p['LPIL']}\nCpp{s}{i} r{to[s]}{i} 0 {p['CPADP']}"]
        if p["Lgnd"]: o.append(f"Lgc{i} gc{i} gd{i} {p['Lgnd']}\nRgc{i} gd{i} 0 {p['Rgc']}")
        if D.get("VBH") and i < NH_: o.append(f"Lte{i} t{i} 0 {p['Lge']}"); continue          # no tail source: both emitter networks go to ground (inductance Lge)
        o += [f"XT{i} t{i} vbt{i} et{i} 0 npn13G2 Nx={max(2, round(p['nxt']*ts))}", f"RT{i} et{i} 0 {(D['RT'][i] if 'RT' in D else p['Vdeg']/D['I'][i])*kr}", f"Rbt{i} vbt{i} vbt 100\nCbt{i} vbt{i} 0 500f\nCwt{i} t{i} 0 {p['Cwt']*ts:.4g}"]
        if p["Csn"]: o.append(f"Rsn{i} t{i} sn{i} {p['Rsn']*kr}\nCsn{i} sn{i} sl{i} {p['Csn']*kc*ts:.4g}\nLsn{i} sl{i} 0 {p['Lsn']}")
    o += [f"Iref vcas iref {2.5e-3*p['k_i']}", f"XTR iref vbtr etr 0 npn13G2 Nx=2\nRTR etr 0 {p['Vdeg']/2.5e-3*kr}\nXBH vcas iref vbt 0 npn13G2 Nx=2\nRBTr vbt vbtr 100\nRBHd vbt 0 {1000*kr}\nCbt vbt 0 2p\nCiref iref 0 2p"]
    if D.get("chk"): q = M.CHK; o += [f"Cchk{s} r{s}{q['k']} 0 {q['C']}\nLchk{s} r{s}{q['k']} k{s}1 {q['L']}\nLcoil{s} k{s}1 k{s}2 {q['Lc']}\nRcoil{s} k{s}1 k{s}2 {q['Rc']}\nCcoil{s} k{s}1 k{s}2 {q['Cc']}\nRdcc{s} k{s}2 vtt {q['Rdc']}" for s in "pn"]
    # ---- PIC electrode with voltage-dependent junctions
    A = ("hp", "hn"); o += [f"Rh{s} {a} vtt {D['Rh']}\nCh{s} {a} 0 10f" for s, a in zip("pn", A)]; J = []; z = 0.; C0_, VB_, MJ_, Rj, _, _, _ = junc(D); Q0 = C0_*p["k_cj"]
    S = segs(D)
    for i, (l, w, fill, bare, tap) in enumerate(S):
        qh = picq(w, fill, bare, p["k_cp"], D.get("uc", 0.)); qh = {**qh, "Lo": qh["Lo"]*p["k_lp"], "Le": qh["Le"]*p["k_lp"]}; X = (f"xp{i}", f"xn{i}"); B = (f"rp{tap}", f"rn{tap}") if tap is not None else (f"pp{i}", f"pn{i}")
        o += [pair_seg(f"y{i}a", A, X, l*5e-7, qh), pair_seg(f"y{i}b", X, B, l*5e-7, qh)]; h = fill*l*1e-3
        if h > 0:
            for s, a in zip("pn", X): o += [f"Rj{s}{i} {a} j{s}{i} {Rj/h:.5g}", f"Cj{s}{i} j{s}{i} 0 Q='{Q0*h*VB_/(1-MJ_):.6g}*(max(1+(v(j{s}{i})-{D.get("Va", 0.)})/{VB_:.5g},0.05)^{1-MJ_:.5g}-1)'"]
            J.append((i, h, z+l/2))
        z += l; A = B
    if D.get("LA"):                                          # look-ahead stations: the line is sensed LA um upstream (own pillar) and the signal takes the faster line on the EIC
        E_ = np.cumsum([q[0] for q in S]); T_ = [E_[i] for i, q in enumerate(S) if q[4] is not None]; nm = lambda i: tuple(f"r{c}{S[i][4]}" for c in "pn") if S[i][4] is not None else (f"pp{i}", f"pn{i}")
        for i in range(NS, N):
            la = D["LA"][i-NS] if np.ndim(D["LA"]) else D["LA"]; j_ = int(np.argmin(abs(E_-(T_[i]-la)))); d_ = max(20., T_[i]-E_[j_]); A_ = (f"lbp{i}", f"lbn{i}")
            for s, x in zip("pn", nm(j_)): o += [f"Lla{s}{i} {x} lb{s}{i} {p['LPIL']+4e-12}\nCla{s}{i} {x} 0 {p['CPADP']}\nClb{s}{i} lb{s}{i} 0 {p['CPADE']}"]
            n_ = max(1, int(np.ceil(d_/70)))
            for m_ in range(n_): B_ = (f"lp{i}x{m_}", f"ln{i}x{m_}") if m_ < n_-1 else (f"lap{i}", f"lan{i}"); o.append(pair_seg(f"la{i}s{m_}", A_, B_, d_*1e-6/n_, eicq(D.get("wla", 2.5)))); A_ = B_
    o += [f"Lt{s} {a} y{s}t {D['Lt']+1e-15}\nRt{s} y{s}t vtt {D['Rt']*kr if p.get('rt_kr') else D['Rt']}" for s, a in zip("pn", A)]
    for r, v, c in (("cas", p["VCAS"], 30e-12), ("tt", D["VTT"]+p["dV"], p["Ctt"]), ("bb", p["VBB"], 13e-12)):
        if p["Lsup"]: o += [f"V{r} v{r}x 0 {v}\nLs{r} v{r}x v{r}y {p['Lsup']}\nRs{r} v{r}y v{r} 0.1"]+([f"Rd{r} v{r} v{r}d 0.3\nCd{r} v{r}d 0 {c}"] if c else [])
        else: o.append(f"V{r} v{r} 0 {v}")
    return "\n".join(o), p, J, z


def arrive(D, J, z): return [(z-x)*1e-6*NG*(1+D["mx"])/C0L for _, _, x in J]
def loss(D):
    if "wk" in D: S = segs(D); f = sum(q[0]*q[2] for q in S)*1e-4; L = (sum(q[0] for q in S)-D["xj"])*1e-4; g = (D["N"]-D["NS"])*D.get("gst", 0.)*1e-4; return (LPAS+junc(D)[5])*f+LPAS*max(0, L-g-f)+M.LGAP*g      # light joins at xj; wide low-loss guide in the junction-free station gaps
    S = segs(D); f = sum(s[0]*s[2] for s in S)*1e-4; lh = D["exh"]+sum(D["pitch"])+D["ext"]; return (LPAS+(LOSS-LPAS)*D["NJ"])*f+LPAS*((lh*(1-D["xe"])+D["Ltail"])*1e-4*(1+D["mx"])-f)


def ac(D, mode="d", fmax=160e9, n=160, extra=(), **k):
    """small signal from a 2 x 50 ohm source of 1 V per side (matched incident wave 0.5): f, E/O (rad per V), S11, extra vectors"""
    net, p, J, z = core(D, **k); g = 1 if mode == "d" else -1; net += f"\nVsp sp 0 dc {D.get('VBH', p['VBB'])} ac 1\nVsn sn 0 dc {D.get('VBH', p['VBB'])} ac {-g}\nRsp sp p0 50\nRsn sn n0 50"; v = [f"{q}(j{s}{i})" for i, _, _ in J for s in "pn" for q in ("real", "imag")]+["real(v(p0))", "imag(v(p0))"]
    v = [x.replace("(j", "(v(j", 1)+")" if x[5:6] == "j" else x for x in v]; d = run(net, f"ac lin {n} {fmax/n} {fmax}", v+list(extra)); f = d[:, 0]; V = d[:, 1:1+4*len(J)]; V = V.reshape(len(f), len(J), 2, 2); V = V[..., 0]+1j*V[..., 1]
    dl = np.array(arrive(D, J, z)); h = np.array([a[1] for a in J]); kp = junc(D)[6]; q = 1+4*len(J); return f, ((V[:, :, 1]-V[:, :, 0]*(1 if mode == "d" else 1))*h*np.exp(-2j*np.pi*f[:, None]*dl)).sum(1)*kp, 2*(d[:, q]+1j*d[:, q+1])/1.-1, d[:, q+2:], V


def tran(D, lv=None, scale=1., probes=(), lead=56, dt=.3e-12, keep=None, c=None, **k):
    """one period of the PAM4 pattern through the 55 GHz SerDes and Tx taps, with `lead` symbols of lead-in. returns dict: P (light relative to the on-chip laser, on the receiver grid), dphi, J, probes"""
    net, p, J, z = core(D, **k); p_vb = D.get('VBH', p['VBB']); c = np.array(D["c"] if c is None else c); tx = np.r_[c[:2], 1-abs(c).sum(), c[2:]]; v = np.fft.irfft(rx.txspec(tx, D.get('lvp', 0.), D.get('lut')), rx.N)*M.P0["veff"]/2*scale
    st = 4; w = np.r_[v[-lead*rx.OS::st], v[::st]]; h = rx.TS/rx.OS*st; t = np.arange(len(w))*h+10e-12; pw = lambda s: "\n+ ".join(" ".join(f"{a:.5g} {p_vb+s*b:.5g}" for a, b in zip(t[i:i+40], w[i:i+40])) for i in range(0, len(t), 40))
    net += f"\nVsp sp 0 PWL(0 {p_vb:.5g} {pw(1)})\nVsn sn 0 PWL(0 {p_vb:.5g} {pw(-1)})\nRsp sp p0 50\nRsn sn n0 50"
    d = run(net, f"tran {dt} {t[-1]:.6g}", [f"v(j{s}{i})" for i, _, _ in J for s in "pn"]+list(probes), post="linearize", keep=keep, timeout=900); T = d[:, 0]; assert T[-1] > t[-1]-2e-12, f"transient stopped at {T[-1]:.3g} s"; V = d[:, 1:1+2*len(J)].reshape(len(T), len(J), 2); dl = arrive(D, J, z)
    d0 = min(dl); g = np.arange(rx.N)*rx.TS/rx.OS+10e-12+lead*rx.TS; ph = np.zeros(rx.N); pt = junc(D)[4]; fj = lambda u: np.interp(u-D["Va"], _vg, pt)
    for (_, h_, _), dd, q in zip(J, dl, range(len(J))): ph += h_*(fj(np.interp(g-(dd-d0), T, V[:, q, 1]))-fj(np.interp(g-(dd-d0), T, V[:, q, 0])))
    ph -= 0; P = 10**(-loss(D)/10)*.5*(1+np.sin(ph-np.radians(D["off"]))); i = T > 300e-12; return dict(P=P, dphi=ph, t=T, J=V, x=d[:, 1+2*len(J):], vj=(V[i].min(), V[i].max()))


def score(P, full=True):
    v, o, w = (rx.rxdense if full else rx.rxfast)(P); z = np.fft.irfft(np.fft.rfft(P)*rx.BE, rx.N); return dict(TD=v, OMA=10*np.log10(max(o, 1e-4)), ER=10*np.log10(max(1.001, rx.settled(z, True))))
def dc(D, **k):
    net, p, J, z = core(D, **k); N = D["N"]; vb = D.get("VBH", p["VBB"]); net += f"\nVsp sp 0 {vb}\nVsn sn 0 {vb}\nRsp sp p0 50\nRsn sn n0 50"; ab = D.get("NS", N) if D.get("VBH") else 0
    NS = N if D.get("ff") else D.get("NS", N); v = [f"(v(ep{i})+v(en{i})-2*v(t{i}))/{D['REl'][i]/D['nx1'][i]*6*p['k_r']}" if i < ab else f"(v(et{i}))/{(D['RT'][i] if 'RT' in D else p['Vdeg']/D['I'][i])*p['k_r']}" if i < NS else f"(v(etp{i}))/{(D['RT'][i] if 'RT' in D else p['Vdeg']/D['I'][i])*p['k_r']}" for i in range(N)]+[f"v(cp{i})" for i in range(N)]+[f"v(mp{i})" for i in range(N)]+[f"v(t{i})" if i < NS else f"v(ep{i})" for i in range(N)]+["abs(i(vtt))", "abs(i(vcas))", "abs(i(vbb))"]
    d = np.atleast_1d(run(net, "dc vsp %g %g 0.1" % (vb, vb), v)).ravel()[1:]; return dict(I=d[:N], vc=d[N:2*N], vm=d[2*N:3*N], vt=d[3*N:4*N], itt=d[-3], icas=d[-2], ibb=d[-1])
def biasab(D, I, **k):
    """replica bias of the class-AB head: base voltage for a total quiescent head current I (two sides)"""
    D = dict(D); lo, hi = .85, 1.35
    for _ in range(9):
        for d in (0., 1.3e-3, -1.7e-3, 2.9e-3):          # the DC solver can fail at an isolated bias value: move the trial point by 1 to 3 mV
            D["VBH"] = (lo+hi)/2+d
            try: c = sum(dc(D, **k)["I"][:D["NS"]]); break
            except Exception: c = None
        if c is None: raise RuntimeError("no DC solution near VBH = %.3f" % D["VBH"])
        lo, hi = (D["VBH"], hi) if c < I else (lo, D["VBH"])
    return D


def calib(D, it=4, **k):
    """tail degeneration of every cell so that the mirror delivers its design current"""
    D = dict(D); D["RT"] = [K0["Vdeg"]/i for i in D["I"]]
    for _ in range(it): r = dc(D, **k); D["RT"] = [float(np.clip(a+.0287*np.log(i/w)/w*1.0+a*(i/w-1), 1, 60)) for a, i, w in zip(D["RT"], r["I"], D["I"])]
    return D, dc(D, **k)


def even():
    """even-mode PIC line constants (return through the anode bus and, under the chip, the EIC ground) -> data/pic_modes.json"""
    import pic2d as Q; out = {}
    for n, e in (("eic", True), ("bare", False)): out[n] = [dict(w=w, Ce=Q.solve([(68-w/2, 68+w/2, *Q.M2)], Q.BUS, eic=e, odd=False), Le=Q.MU0*Q.E0/Q.solve([(68-w/2, 68+w/2, *Q.M2)], Q.BUS, eic=e, air=True, odd=False)) for w in (8, 16, 30, 56)]
    json.dump(out, open(H+"/../data/pic_modes.json", "w"), indent=1); print(out)


if __name__ == "__main__":
    if sys.argv[1] == "even": even(); sys.exit()
    import time; D = design(json.load(open(H+f"/../results/opt_{sys.argv[1]}.json"))["p"]); t = time.time(); D, r = calib(D); print(D); print({k: np.round(v, 4) for k, v in r.items()}, "dc s", round(time.time()-t, 1))
    f, e, s, _, _ = ac(D); g = 20*np.log10(abs(e)/abs(e[0])); print("EO dB", dict(zip(f[4::10]/1e9, g[4::10].round(1))), "S11 max <54G", 20*np.log10(abs(s[f < 54e9]).max()).round(1), "s", round(time.time()-t, 1)); r = tran(D); print("tran", score(r["P"]), r["vj"], "s", round(time.time()-t, 1))
