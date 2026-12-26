"""EIC: SG13G2 distributed amplifier (head cells) followed by small line-sensing CTLE cells spread along the modulator; one copper pillar per cell and side, the collector line is on the photonic chip.
KLayout Python + IHP PCells. Geometry follows layout/design.json (written by sim/final.py). Writes out/eic.gds, out/eic.cdl (netlist from the schematic, for LVS) and out/eic.json (pillar map, as-drawn line lengths)."""
import sys, os, json, math
K = os.environ.get("PDK_ROOT_IHP", os.path.expanduser("~/eda/IHP-Open-PDK")) + "/ihp-sg13g2/libs.tech/klayout"
sys.path[:0] = [K+"/python", K+"/python/pycell4klayout-api/source/python"]
import klayout.db as db
_t = db.Technology.create_technology("sg13g2"); _t.load(K+"/tech/sg13g2.lyt")
_o = os.dup(1); os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
import sg13g2_pycell_lib
os.dup2(_o, 1)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+"/out"; os.makedirs(OUT, exist_ok=True); TOP = "codesign_da_eic"
D = json.load(open(HERE+"/design.json")); N = D["N"]; NS = D.get("NS", N); REl = D.get("REl", [D.get("RE")]*N); AB = bool(D.get("VBH"))          # AB: class-AB head, emitters to ground, bases biased by a replica mirror through the input termination
L = dict(Activ=1, GatPoly=5, Cont=6, M1=8, M2=10, M3=30, M4=50, M5=67, TM1=126, TM2=134, V1=19, V2=29, V3=49, V4=66, TV1=125, TV2=133, pSD=14, MIM=36, Vmim=129, Passiv=9)
ORDER = ["M1", "M2", "M3", "M4", "M5", "TM1", "TM2"]
VIA = {("M1", "M2"): ("V1", .19, .29, .06), ("M2", "M3"): ("V2", .19, .29, .06), ("M3", "M4"): ("V3", .19, .29, .06), ("M4", "M5"): ("V4", .19, .29, .06),
       ("M5", "TM1"): ("TV1", .42, .42, .43), ("TM1", "TM2"): ("TV2", .90, 1.06, .5)}
YI, YP, YD, YVB, YKB = 28., 68., 182., 97., 152.      # input line, RF pillar row, DC pillar row, tail-bias rails (head, stations)
RPAD, RPIL = 13., 10.                                 # 20 um copper pillar on a 26 um TopMetal2 octagon
ly = db.Layout(); ly.dbu = .001; ly.technology_name = "sg13g2"; li = {k: ly.layer(v, 0) for k, v in L.items()}
g5 = lambda v: round(v*200)/200
def box(x0, y0, x1, y1): return db.DBox(g5(min(x0, x1)), g5(min(y0, y1)), g5(max(x0, x1)), g5(max(y0, y1)))
class C:
    def __init__(s, name): s.c = ly.create_cell(name); s.gnd = db.Region()   # gnd: M1 shapes allowed to touch the plane
    def r(s, lay, x0, y0, x1, y1, gnd=False):
        b = box(x0, y0, x1, y1)
        if gnd and lay == "M1": s.gnd.insert(b.to_itype(.001))
        s.c.shapes(li[lay]).insert(b)
    def poly(s, lay, pts, w):
        """horizontal - 45deg - horizontal trace with all vertices on the 5 nm grid"""
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts; k = g5(w/2*.41421)*(1 if y2 < y1 else -1); h = w/2
        s.c.shapes(li[lay]).insert(db.DPolygon([db.DPoint(g5(x), g5(y)) for x, y in [(x0, y0+h), (x1+k, y1+h), (x2+k, y2+h), (x3, y3+h), (x3, y3-h), (x2-k, y2-h), (x1-k, y1-h), (x0, y0-h)]]))
    def vias(s, a, b, x0, y0, x1, y1):
        v, sz, sp, enc = VIA[(a, b)]
        x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)
        nx, ny = [int((d-2*enc+sp+1e-6)//(sz+sp)) for d in (x1-x0, y1-y0)]
        assert nx > 0 and ny > 0, (a, b, x0, y0, x1, y1)
        px = py = sz+sp; ox = g5((x0+x1)/2-(nx*sz+(nx-1)*sp)/2); oy = g5((y0+y1)/2-(ny*sz+(ny-1)*sp)/2)
        for i in range(nx):
            for j in range(ny): s.r(v, ox+i*px, oy+j*py, ox+i*px+sz, oy+j*py+sz)
        return nx*ny
    def stack(s, a, b, x0, y0, x1, y1, gnd=False):
        i, j = ORDER.index(a), ORDER.index(b)
        for k in range(i, j+1): s.r(ORDER[k], x0, y0, x1, y1, gnd)
        for k in range(i, j): s.vias(ORDER[k], ORDER[k+1], x0, y0, x1, y1)
    def inst(s, name, p, x, y, rot=0, mir=False):
        c = ly.create_cell(name, "SG13_dev", p); assert c, name
        s.c.insert(db.DCellInstArray(c.cell_index(), db.DTrans(rot, mir, g5(x), g5(y)))); return c
    def res(s, x, y, t, w, l, rot=0): return s.inst(t, dict(w=f"{w}u", l=f"{l}u", Calculate="R"), x, y, rot)
    def mim(s, x, y, w, l): return s.inst("cmim", dict(w=f"{w}u", l=f"{l}u", Calculate="C"), x, y)
    def ring(s, x0, x1, y0, y1):
        """substrate-ring contacts on a vertical Activ strip x0..x1, with ground M1"""
        s.r("M1", x0-.1, y0, x1+.1, y1, True); xc = (x0+x1)/2; n = int((y1-y0-.3)//.4)
        for i in range(n): s.r("Cont", xc-.08, y0+.15+i*.4, xc+.08, y0+.31+i*.4)
    def oct(s, lay, x, y, r):
        a = g5(r*math.tan(math.pi/8)); s.c.shapes(li[lay]).insert(db.DPolygon([db.DPoint(g5(x+u), g5(y+v)) for u, v in ((r, a), (a, r), (-a, r), (-r, a), (-r, -a), (-a, -r), (a, -r), (r, -a))]))
# ---- sizes: rppd 260 ohm/sq + 70 ohm um, rsil 7 ohm/sq + 9 ohm um, MIM 1.5 fF/um2 + 40 aF/um
g2 = lambda v: round(round(v/.01)*.01, 2)
rp = lambda w, r: ("rppd", w, round(g5((r*w-70)/260), 3)); rs = lambda w, r: ("rsil", w, round(g5((r*w-9)/7), 3))
def rauto(r, wmax): w = g2(math.ceil(201/r*10)/10); return rp(max(w, 4.), r) if w <= wmax else rs(5., r)
def rval(k): t, w, l = k; return (260*l+70)/w if t == "rppd" else (7*l+9)/w
def mimh(c, h): c *= 1e15; return (round((c-.08*h)/(1.5*h+.08)*20)/20, h)
cval = lambda k: (1.5*k[0]*k[1]+.08*(k[0]+k[1]))*1e-15
R = dict(RSN=("rppd", 12., .5), RCC=("rppd", 8., .5), RBT=("rppd", 2., .5), RI=rp(20., D["Rti"]), RTR=("rppd", 4., .655), RBH=("rppd", 2., 7.42), RBB=("rppd", .5, 5.5), RBK=("rsil", 1., round(g5((D.get("Rbk", 20.)*1.-9)/7), 3))); M = dict(CB=(50., 12.), CBL=(27., 12.), CSN=(16.3, 16.3), CT=(18.3, 18.3), CZ=(88., 32.), CV=(18., 18.))
CA34, EDGE = .0672, .3          # Metal3 - Metal4 overlap: fF/um2 and effective widening per edge (um), from sim/cx2d.py
CELL = []
if AB: _r = 4*sum(REl[1:NS])/(NS-1)/(8/6); R["RTH"] = rp(max(4.7, g2(math.ceil(201/_r*20)/20)), _r)          # emitter resistor of the 2-finger replica: 4 x that of an 8-finger head transistor; wide enough for the 0.5 um minimum length
def reab(r): w = min(g2(math.ceil(201/r*20)/20), 24.); return rp(w, r) if 201/r <= 24 else rs(24., r)
def cq(c): w, h = mimh(c, 4.); return (w, h) if w >= 1.8 else (max(1.5, mimh(c, 2.5)[0]), 2.5)          # small station capacitors: narrower plate, 1.5 um minimum
CCW = round(round((-.16+math.sqrt(.16**2+6*D.get('Cc', 2e-14)*1e15))/3*20)/20, 2)
for k in range(N):
    n1, m = D["nx1"][k], D["nx1"][k]/6; hw1 = .925*(n1-1); wre = g2(2*(hw1+1.375)); wt = g2(max(20., math.ceil(D["I"][k]*1e3/.8)))
    CELL.append(dict(RBS=("rsil", 5., round(g5((max(D.get("Rbs", 4.)/m, 2.6)*5-9)/7), 3)), CC=(CCW, CCW), n1=n1, n2=D["nx2"][k], RE=(reab(REl[k]/m) if AB else rp(min(wre, g2(math.floor(690/(REl[k]/m)*20)/20)), REl[k]/m)) if k < NS else None, RZ=rauto(D["Rz"]/m, 8.2), CZ=mimh(D["Cz"][k]*m, 7.6) if k < NS else cq(D["Cz"][k]*m), RT=rp(5., 2*D["RT"][k]) if k >= NS else None if AB else rp(20., D["RT"][k]) if D["RT"][k] > 10.1 else rs(wt, D["RT"][k])))


for q in CELL:
    if q["RE"] and 1.44 < q["RE"][2] < 1.76: q["RE"] = (*q["RE"][:2], 1.44)          # pSD.b: the resistor's pSD must clear or merge with the HBT ring


def halfcell(k):
    """upper half cell: input at +YI, collector pillar at (0, YP)"""
    q = CELL[k]; n1, n2 = q["n1"], q["n2"]; h1 = .925*(n1-1); h2 = (7.74+2.34*(n2-1))/2; d = max(0., g5(h2-8.55)); h = C(f"half{k}")
    _, wre, lre = q["RE"]; hw = g5(wre/2-.02); h.res(-wre/2, 1.9, *q["RE"]); rt = 1.9+lre
    h.r("M1", -hw, 0, hw, 1.83, AB); h.r("M2", -hw, 0, hw, 1.8); h.vias("M1", "M2", -hw, .1, hw, 1.7)                    # tail node
    h.r("M1", -hw, rt+.07, hw, rt+1.); h.vias("M1", "M2", -hw, rt+.07, hw, rt+1.)
    qy = 7.6; h.inst("npn13G2", dict(Nx=n1), -h1, qy)
    h.r("M2", -hw, rt+.05, hw, rt+1.05 if AB else 4.9); h.r("M2", -h1-.745, rt+.05 if AB else 4., h1+.745, qy+.77)                                        # emitter
    h.ring(-h1-3.05, -h1-2.55, qy-2.9, qy+3.2); h.ring(h1+2.55, h1+3.05, qy-2.9, qy+3.2)
    # base tap: M1 strip -> M5 riser -> input line
    xb = -g5(h2+.4+3.4+.8+4.); h.r("M1", -h1-2.175, qy-2., h1+.95, qy-1.02); h.stack("M1", "M5", -h1-2.175, qy-2.1, -h1-1.175, qy-1.02)
    _, wb, lb = q["RBS"]; xc = xb+2.; y1 = 13.2; y2 = g5(y1+lb); [(h.r(m, xb, 3.5, -h1-1.175, qy-1.), h.r(m, xb, 3.5, xb+4., y1-.1), h.r(m, xb, y2+.1, xb+4., YI+1)) for m in ("M4", "M5")]; h.vias("M4", "M5", xb+4.2, 3.6, -h1-2.5, qy-1.1); h.vias("M4", "M5", xb, 3.6, xb+4., y1-1.6); h.stack("M1", "M5", xb, y1-1.2, xb+4., y1-.1); h.res(xc-wb/2, y1, *q["RBS"]); h.stack("M1", "M5", xb, y2+.1, xb+4., y2+1.2); h.vias("M4", "M5", xb, y2+1.6, xb+4., YI-1.5); h.stack("M5", "TM2", xb+.5, YI-1.2, xb+3.5, YI+1.2); q["xtap"] = xb+2.
    # Q1 collector -> cascode emitter
    w = h1+.925; h.r("M1", -w, qy+1.02, w, qy+2.1); w2 = min(w, 5.55+d); h.r("M2", -w, qy+1.4, w, 10.2); h.r("M2", -w2, qy+1.4, w2, 14.); h.vias("M1", "M2", -w, qy+1.4, w, qy+2.1)
    cy = 10.9; h.inst("npn13G2V", dict(Nx=n2, le="5u"), -h2, cy); h.ring(-h2+.3, -h2+.8, cy+3., cy+10.7); h.ring(h2-.8, h2-.3, cy+3., cy+10.7)
    # cascode base -> 0.9 pF MIM (M5 plate = ground). short, wide: loop inductance sets stability
    h.r("M1", h2-3.5, cy+1.45, 7.+d, cy+2.1); xq = g5(h2+.4); h.r("M1", 6.2+d, cy+.3, xq+1., cy+2.4); h.stack("M1", "TM1", xq, cy+.3, xq+3.4, cy+12.6); h.r("TM1", xq, cy+.6, xq+6.5, cy+12.6)      # via column along the whole capacitor edge: 0.4 ohm, low inductance
    bx, by = g5(h2+5.05), 11.5; bw, bh = M["CB"]; h.mim(bx, by, bw, bh)
    h.r("M5", bx-.6, by-.6, bx+bw+.6, by+bh+2.); h.r("M5", bx+3, by-2., bx+bw+.6, by)
    for y0, y1, xa in ((by+bh+.9, by+bh+2., bx), (by-2., by-.9, bx+3)): h.stack("M1", "M5", xa, y0, bx+bw, y1, True)
    # second capacitor on the left, with its own ground tie: halves the loop inductance and removes the shared part of it
    h.r("M1", -7.-d, cy+1.45, 3.5-h2, cy+2.1); h.r("M1", -xq-1., cy+.3, -6.2-d, cy+2.4); h.stack("M1", "TM1", -xq-3.4, cy+.3, -xq, cy+12.6); bw2, bh2 = M["CBL"]; bl = g5(xb-1.4-bw2); h.r("TM1", bl+bw2-3., cy+.6, -xq, cy+12.6); h.mim(bl, by, bw2, bh2)
    h.r("M5", bl-.6, by-.6, bl+bw2+.6, by+bh2+2.); h.stack("M1", "M5", bl, by+bh2+.9, bl+bw2, by+bh2+2., True)
    # bias feed resistor to the VCAS rail (M3, y 49..52)
    rx = bx+bw+3.; h.r("TM1", bx+bw-3, by+3, rx+1.4, by+5.4); h.stack("M3", "TM1", rx-1., by+3, rx+1.4, by+5.4)
    h.r("M3", rx-.8, by+3, rx+.8, 45.); h.res(rx-4, 46., *R["RCC"]); h.stack("M1", "M3", rx-2, 44.6, rx+2, 45.92); h.stack("M1", "M3", rx-2, 46.58, rx+2, 50.5)
    # collector -> pillar pad: short TopMetal1 riser under the input line
    wc = h2-2.7; xs_ = g5(-wc+3.) if AB and D.get("CXF") else -wc; h.stack("M1", "M4", -wc, cy+9.1, wc, cy+10.9); h.stack("M4", "TM1", xs_, cy+9.1, wc, cy+10.9); h.r("TM1", -1.5, cy+9.2, 1.5, YP-9); h.stack("TM1", "TM2", -4., YP-15.5, 4., YP-9)          # Metal5 slot on the left for the crossed-capacitor wires
    # emitter peaking network Rz - Cz (emitter -> R -> top plate, bottom plate = tail)
    _, wq, lq = q["RZ"]; e1 = h1+.745; x0 = g5(max(e1+4., hw+1.5) if AB else e1+4.); x1 = g5(x0+lq); yz = 4.9; a, b = yz-wq/2+.1, yz+wq/2-.1; ya, yb = max(3.4, a), min(5.6, b); h.r("M2", x0-1.15, a, x0-.1, b)
    h.res(x1, yz-wq/2, *q["RZ"], 1); h.r("M2", h1+.5, 3.4, x0-.1, 5.6); h.r("M1", x0-1.15, a, x0-.07, b); h.vias("M1", "M2", x0-1.15, ya, x0-.1, yb)
    cw, ch = q["CZ"]; cx = g5(x1+3.6); cb = g5(4.7-ch/2); h.r("M1", x1+.07, a, x1+1., b); h.stack("M1", "TM1", x1+.2, 3.4, x1+2.2, 5.6); h.r("TM1", x1+.2, 3.4, cx+cw/2, 5.6); h.mim(cx, cb, cw, ch); h.r("M5", cx-.6, 0, cx+cw+.6, 4.7)
    q["cz0"], q["cz1"], q["d"], q["rx"] = cx, cx+cw, d, rx; q["wc"], q["xb"] = wc, xb; return h


def abaxis(u, q, h1):
    """class-AB cell axis: both emitter networks end on a ground strap; metal crossed capacitors base p - rail n and base n - rail p, tied at the pillar pad; 0.5 pF on the base-bias rail"""
    hw = g5(q["RE"][1]/2-.02); xs = q["cz0"]; tx = -38.; q["tx"] = tx; o = 0.
    [u.r(m, -hw, -1.2, xs+4, 1.2, True) for m in ("M1", "M2", "M3", "M4")]; u.stack("M2", "M4", -hw, -1.2, hw, 1.2); u.stack("M1", "M4", g5(hw+.6), -1.2, xs+4, 1.2, True); u.stack("M4", "M5", xs, -1.2, xs+4, 1.2)          # Via1 below the resistors is already in the half cells
    if D.get("CXF"):
        a = D["CXF"]*1e15*q["n1"]/8; hp = 2.7; lp = g5(max(.4, a/(CA34*(hp+2*EDGE))-2*EDGE)); xr = g5(-h1-2.65); xl = g5(xr-lp); assert xl > q["xb"]+.2, ("cross capacitor too long", xl, q["xb"]); q["cxl"] = lp
        for sg, xw in ((1, g5(-q["wc"]+.6)), (-1, g5(-q["wc"]+1.9))):          # Metal5 over the transistors from the pillar pad of the other rail, Metal3 row, Metal3 plate below the Metal4 base strap
            yt = YP-14.9; ya, yb = sorted((-sg*(yt+1.8), -sg*yt)); u.r("M5", xw-.3, -sg*yt, xw+.3, sg*2.6); u.r("M5", min(xw-.3, -3.9), ya, max(xw+.3, -1.6), yb); u.r("TM1", -3.9, ya, 0, yb); u.vias("M5", "TM1", -3.9, ya, -1.6, yb); u.stack("M3", "M5", xw-.5, sg*1.75, xw+.5, sg*2.5); u.r("M3", xl, sg*1.8, xw+.5, sg*2.4); u.r("M3", xl, sg*1.8, xl+min(lp, .8), sg*4.); u.r("M3", xl, sg*3.7, xr, sg*(3.7+hp))
    u.stack("M1", "M4", -50.4+o, 1.57, -48.6+o, 3.5); u.r("M1", -50.4+o, -.9, -48.6+o, 1.7); u.r("M4", -50.2+o, 2., -48.8+o, YVB+3); u.stack("M3", "M4", -50.5+o, YVB, -48.5+o, YVB+3)
    cw, ch = M["CT"]; cx = -72.+o; u.mim(cx, -20., cw, ch); u.stack("M1", "TM1", -51.+o, -3.6, -48.+o, -.7); u.r("TM1", -56.+o, -3.6, -48.+o, -1.6)
    u.r("M5", cx-.6, -22., cx+cw+.6, -19.); u.stack("M1", "M5", cx, -22., cx+cw, -20.9, True)
    q["ext"] = (cx-3., max(q["cz1"]+3., q["rx"]+5.)); return u


def gaincell(k):
    h = halfcell(k); q = CELL[k]; u = C(f"gaincell{k}"); u.h = h
    u.c.insert(db.DCellInstArray(h.c.cell_index(), db.DTrans())); u.c.insert(db.DCellInstArray(h.c.cell_index(), db.DTrans(db.DTrans.M0)))
    h1 = .925*(q["n1"]-1)
    if AB: return abaxis(u, q, h1)
    tx = -38.-max(0., g5(h1-6.5)); u.inst("npn13G2", dict(Nx=10), tx, 0); q["tx"] = tx; hw = h1+1.355
    u.ring(tx-3.05, tx-2.55, .5, 3.); u.ring(tx-3.05, tx-2.55, -2.9, -1.6); u.ring(tx+19.2, tx+19.7, -2.9, 3.)
    u.r("M1", tx-.9, 1.02, tx+17.5, 2.9); u.stack("M1", "M4", tx-.9, 1.75, tx+17.5, 2.9); xs = q["cz0"]
    for m in ("M3", "M4"): u.r(m, tx-.9, -2.4, 6., 2.9); u.r(m, 5., -1.2, xs+4, 1.2)
    u.stack("M2", "M4", -hw, -1.2, hw, 1.2); u.stack("M4", "M5", xs, -1.2, xs+4, 1.2)
    _, rw, rl = q["RT"]; ry = g5(-5.54-rl); rc = tx+7.3; u.res(rc-rw/2, ry, *q["RT"])                                    # tail degeneration
    u.r("M2", tx-.9, ry+rl+.07, tx+17.5, .7); wm = max(rw/2-.1, 10.4); u.r("M1", rc-wm, ry+rl+.07, rc+wm, ry+rl+1.2); u.vias("M1", "M2", tx-.9, ry+rl+.1, tx+17.5, ry+rl+1.2)
    u.r("M1", rc-rw/2+.1, ry-2.5, rc+rw/2-.1, ry-.1, True)
    # tail base: 100 ohm + 0.5 pF to the VBT rail (M3)
    o = tx+38.; u.r("M1", -51.+o, -1.7, -48.+o, -.7); u.r("M1", -49.+o, -1.26, tx-.9, -1.02); u.res(-50.5+o, 1., *R["RBT"])
    u.r("M1", -50.4+o, -1., -48.6+o, .93); u.stack("M1", "M4", -50.4+o, 1.57, -48.6+o, 3.5); u.r("M4", -50.2+o, 2., -48.8+o, YVB+3); u.stack("M3", "M4", -50.5+o, YVB, -48.5+o, YVB+3)
    cw, ch = M["CT"]; cx = -72.+o; u.mim(cx, -20., cw, ch); u.stack("M1", "TM1", -51.+o, -3.6, -48.+o, -.7); u.r("TM1", -56.+o, -3.6, -48.+o, -1.6)
    u.r("M5", cx-.6, -22., cx+cw+.6, -19.); u.stack("M1", "M5", cx, -22., cx+cw, -20.9, True)
    # common-mode snubber: tail -> 13 ohm -> 0.4 pF -> ground
    sx = max(0., g5(q["cz1"]+.6-48.)); _, sw, sl = R["RSN"]; u.res(51.+sx, -sw/2, *R["RSN"], 1); u.r("M5", min(46.+sx, q["cz1"]), -1.3, 50.4+sx, 1.3); u.stack("M1", "M5", 48.6+sx, -sw/2+.1, 51.+sx-sl-.08, sw/2-.1)
    u.stack("M1", "TM1", 51.08+sx, -sw/2+.1, 53.+sx, sw/2-.1); u.r("TM1", 51.08+sx, -sw/2+.1, 57.+sx, sw/2-.1); cs = M["CSN"][0]; u.mim(54.2+sx, -cs/2, cs, cs)
    u.r("M5", 53.6+sx, -cs/2-.6, 54.2+sx+cs+2., cs/2+.6); u.stack("M1", "M5", 54.2+sx+cs+.75, -cs/2, 54.2+sx+cs+2., cs/2, True)
    q["ext"] = (cx-3., max(54.2+sx+cs+3., q["rx"]+5.)); return u


def ctlecell(k):
    """line-sensing CTLE: base of each half is AC-coupled (MIM on the TopMetal1 crossing) to the pillar pad of the OTHER rail; split tail; emitters joined only through Rz - Cz"""
    q = CELL[k]; n1, n2 = q["n1"], q["n2"]; h1 = .925*(n1-1); h2 = (7.74+2.34*(n2-1))/2; u = C(f"ctle{k}"); H = []; ccl = q["CC"][0]
    for name, xm in (("p", -13.), ("n", -20.)):                          # xm: x of the crossing and its coupling capacitor
        h = C(f"ctle{k}{name}"); H.append(h); qy = 7.6; h.inst("npn13G2", dict(Nx=n1), -h1, qy); h.ring(-h1-3.05, -h1-2.55, qy-2.9, qy+3.2); h.ring(h1+2.55, h1+3.05, qy-2.9, qy+3.2)
        h.r("M2", -h1-.745, 3.4, h1+.745, qy+.77)                                                                    # emitter
        ex = -h1-6.2; [h.r(m, ex, 3.2, h1+.7, 4.9) for m in ("M3", "M4")]; h.stack("M2", "M4", -h1-.7, 3.2, h1+.7, 4.9)                  # to the tail (M3 upper half, M4 lower half)
        h.r("M1", -h1-2.175, qy-2., h1+.95, qy-1.02); h.stack("M1", "M5", -h1-2.175, qy-2.1, -h1-1.175, qy-1.02)     # base
        yc = 7.; h.mim(xm-ccl/2, yc-ccl/2, ccl, ccl); xr = -31.; xk1 = g5(-h1-5.5); _, wb, lb = R["RBK"]; xk0 = g5(xk1-lb); h.r("M5", xk1+.1, qy-2.1, -h1-1.175, qy-1.); h.stack("M1", "M5", xk1+.1, qy-2.1, xk1+1.2, qy-1.); h.res(xk1, qy-1.55-wb/2, *R["RBK"], 1); h.stack("M1", "M5", xk0-1.2, qy-2.1, xk0-.1, qy-1.); h.r("M5", xr-1., qy-2.1, xk0-.1, qy-1.); h.r("M5", xm-ccl/2-.6, yc-ccl/2-.6, xm+ccl/2+.6, yc+ccl/2+.6)
        h.r("TM1", xm-1.1, -61., xm+1.1, yc+max(1.1, ccl/2-.2)); h.stack("TM1", "TM2", xm-1.6, -64., xm+1.6, -60.4); h.r("TM2", xm-1.6, -64., -6., -60.4)                               # crossing to the other pad
        h.stack("M1", "M5", xr-1., qy-2.1, xr+1., qy-1.); h.r("M1", xr-1., qy-2.1, xr+1., 8.93); h.res(xr-.25, 9., *R["RBB"]); yt = 9.+R["RBB"][2]; h.r("M1", xr-1., yt+.07, xr+1., yt+1.6); h.stack("M1", "M4", xr-1., yt+.3, xr+1., yt+1.6); h.r("M4", xr-1., yt+.3, xr+1., YKB+6.5); h.stack("M3", "M4", xr-1.2, YKB+3.5, xr+1.2, YKB+6.5)      # 3 kohm to VBB
        w = h1+.925; w2 = max(w, 1.17*(n2-1)+1.); h.r("M1", -w, qy+1.02, w, qy+2.1); h.r("M2", -w2, qy+1.4, w2, 14.); h.vias("M1", "M2", -w, qy+1.4, w, qy+2.1)
        cy = 10.9; h.inst("npn13G2V", dict(Nx=n2, le="5u"), -h2, cy); h.ring(-h2+.3, -h2+.8, cy+.5, cy+10.7); h.ring(h2-.8, h2-.3, cy+3., cy+10.7)
        xq = g5(h2+.4); h.r("M1", h2-3.6, cy+1.45, xq+1., cy+2.1); h.r("M1", h2-.3, cy+.3, xq+1., cy+2.4); h.stack("M1", "TM1", xq, cy+.3, xq+3.4, cy+12.6); h.r("TM1", xq, cy+.6, xq+6.5, cy+12.6)
        bx, by = g5(h2+5.05), 11.5; bw, bh = M["CB"]; h.mim(bx, by, bw, bh); h.r("M5", bx-.6, by-.6, bx+bw+.6, by+bh+2.); h.r("M5", bx+3, by-2., bx+bw+.6, by)
        for y0, y1, xa in ((by+bh+.9, by+bh+2., bx), (by-2., by-.9, bx+3)): h.stack("M1", "M5", xa, y0, bx+bw, y1, True)
        rx = bx+bw+3.; h.r("TM1", bx+bw-3, by+3, rx+1.4, by+5.4); h.stack("M3", "TM1", rx-1., by+3, rx+1.4, by+5.4); h.r("M3", rx-.8, by+3, rx+.8, 45.); h.res(rx-4, 46., *R["RCC"]); h.stack("M1", "M3", rx-2, 44.6, rx+2, 45.92); h.stack("M1", "M4", rx-2, 46.58, rx+2, 50.5); h.r("M4", rx-2, 46.58, rx+2, YKB+10.); h.stack("M3", "M4", rx-2, YKB+7., rx+2, YKB+10.)
        wc = max(h2-2.7, 1.5); h.stack("M1", "TM1", -wc, cy+9.1, wc, cy+10.9); h.r("TM1", -1.5, cy+9.2, 1.5, YP-9); h.stack("TM1", "TM2", -4., YP-15.5, 4., YP-9)
        _, wq, lq = q["RZ"]; e1 = h1+.745; x0 = g5(e1+4.); x1 = g5(x0+lq); yz = 4.9; a, b = yz-wq/2+.1, yz+wq/2-.1; ya, yb = max(3.4, a), min(5.6, b)
        h.res(x1, yz-wq/2, *q["RZ"], 1); h.r("M2", h1+.5, 3.4, x0-.1, 5.6); h.r("M1", x0-1.15, a, x0-.07, b); h.vias("M1", "M2", x0-1.15, ya, x0-.1, yb)
        cw, ch = q["CZ"]; cx = g5(x1+3.6); h.r("M1", x1+.07, a, x1+1., b); h.stack("M1", "TM1", x1+.2, 3.4, x1+2.2, 5.6); h.r("TM1", x1+.2, 3.4, cx+cw-.2, 5.6); h.mim(cx, 4.5-ch/2, cw, ch); h.r("M5", cx-.6, 0, cx+cw+.6, 4.5)
        q["rx"] = rx
    u.c.insert(db.DCellInstArray(H[0].c.cell_index(), db.DTrans())); u.c.insert(db.DCellInstArray(H[1].c.cell_index(), db.DTrans(db.DTrans.M0))); u.hs = H
    # two tails on the axis, common base line, 100 ohm + 0.5 pF to the CTLE bias rail
    ex = -h1-6.2; _, rw, rl = q["RT"]; ry = g5(-5.54-rl); txp, txn = -46., -58.; q["tx"] = txn
    for tx, m, sg in ((txp, "M3", 1), (txn, "M4", -1)):
        u.inst("npn13G2", dict(Nx=2), tx, 0); u.ring(tx-3.05, tx-2.55, .5, 3.); u.ring(tx-3.05, tx-2.55, -2.9, -1.6); u.ring(tx+4.4, tx+4.9, .5 if sg < 0 else -2.9, 3.)
        if sg < 0: u.ring(tx+4.4, tx+4.9, -2.9, -1.6)
        u.r("M1", tx-.9, 1.02, tx+2.75, 2.9); u.stack("M1", m, tx-.9, 1.4, tx+2.75, 2.9); y0, y1 = (1.4, 4.9) if sg > 0 else (-4.9, 2.9); u.r(m, tx-.9, y0, tx+2.75, y1); u.r(m, tx-.9, sg*3.2, ex+2, sg*4.9)
        rc = tx+.925; u.res(rc-rw/2, ry, *q["RT"]); u.r("M2", tx-.9, ry+rl+.07, tx+2.75, .7); u.r("M1", rc-rw/2+.1, ry+rl+.07, rc+rw/2-.1, ry+rl+1.2); u.vias("M1", "M2", tx-.9, ry+rl+.1, tx+2.75, ry+rl+1.2); u.r("M1", rc-rw/2+.1, ry-2.5, rc+rw/2-.1, ry-.1, True)
    u.r("M1", txn-9., -1.26, txp+2.7, -1.02); o = txn-3.+41.; o = txn+38.
    u.r("M1", -51.+o, -1.7, -48.+o, -.7); u.r("M1", -49.+o, -1.26, txn-.9, -1.02); u.res(-50.5+o, 1., *R["RBT"]); u.r("M1", -50.4+o, -1., -48.6+o, .93); u.stack("M1", "M4", -50.4+o, 1.57, -48.6+o, 3.5); u.r("M4", -50.2+o, 2., -48.8+o, YKB+3); u.stack("M3", "M4", -50.5+o, YKB, -48.5+o, YKB+3)
    cw, ch = M["CT"]; cx = -72.+o; u.mim(cx, -20., cw, ch); u.stack("M1", "TM1", -51.+o, -3.6, -48.+o, -.7); u.r("TM1", -56.+o, -3.6, -48.+o, -1.6); u.r("M5", cx-.6, -22., cx+cw+.6, -19.); u.stack("M1", "M5", cx, -22., cx+cw, -20.9, True)
    q["ext"] = (cx-3., q["rx"]+5.); return u


# ================================================================ top
t = C(TOP); U = [gaincell(k) if k < NS else ctlecell(k) for k in range(N)]; EXT = [q["ext"] for q in CELL]
XIN = -100.; LBE = []
XC = [max(90., 5.*round((XIN+118.+D['exh'])/5))] if D['Rh'] < 5e3 else [90.]; [XC.append(round(XC[-1]+p)) for p in D["pitch"]]
for k in range(N-1): assert XC[k]+EXT[k][1] <= XC[k+1]+EXT[k+1][0], ("cells overlap", k, EXT)
XR = XC[NS-1]+95.; XE = XC[-1]+(95. if N == NS else 160.); YIN = 40.; Pil = []
for x, u in zip(XC, U): t.c.insert(db.DCellInstArray(u.c.cell_index(), db.DTrans(g5(x), 0.)))
def pillar(net, x, y):
    """20 um copper micro-pillar (smaller than the standard Padc 35 um: foundry waiver)"""
    t.oct("TM2", x, y, RPAD); c = db.DPolygon.ellipse(db.DBox(x-RPIL-.05, y-RPIL-.05, x+RPIL+.05, y+RPIL+.05), 128)
    for l, dt in ((9, 35), (41, 35)): t.c.shapes(ly.layer(l, dt)).insert(c)
    Pil.append((net, x, y))
def label(net, lay, x, y): t.c.shapes(ly.layer(L[lay], 25)).insert(db.DText(net, x, y)); t.c.shapes(ly.layer(L[lay], 2)).insert(box(x-5, y-5, x+5, y+5))
def gpillar(x, y):
    pillar("GND", x, y); t.r("TM2", x-37, y-7, x+37, y+7); [t.stack("M1", "TM2", x+a-4, y-7, x+a+4, y+7, True) for a in (-33, 33)]
# ---- input line: one width per section, meanders between the pillars when the electrode is slower than the line
TAP = [x+q["xtap"] for x, q in zip(XC[:NS], CELL)]; LEN = []; HUMP = db.Region()
for s in (1, -1):
    w0 = D["wi"][0]; t.poly("TM2", [(XIN, s*YIN), (XIN+45, s*YIN), (XIN+45+YIN-YI, s*YI), (TAP[0], s*YI)], w0); pillar("INP" if s > 0 else "INN", XIN, s*YIN)
    for k in range(NS):
        w = D["wi"][k+1]; a = TAP[k]; b = TAP[k+1] if k < NS-1 else XR+2; h = w/2; lx = D["lx"] if k < NS-1 else 0.
        t.r("TM2", a-max(h, 1.), s*YI-max(h, 1.), a+max(h, 1.), s*YI+max(h, 1.))
        if lx < 12: t.r("TM2", a, s*YI-h, b, s*YI+h); s > 0 and LEN.append(b-a); continue
        l0, l1 = XC[k]+RPAD+12+h, XC[k+1]-RPAD-12-h; nh = max(1, math.ceil(lx/2/62.)); ht = g5(lx/2/nh); st = (l1-l0)/(2*nh-1); assert st > w+12, ("meander too tight", k, st, w); xs = [g5(l0+i*st) for i in range(2*nh)]; y = YI; x = a
        for i, xx in enumerate(xs): t.r("TM2", x-h, s*y-h, xx+h, s*y+h); y2 = YI+ht if i % 2 == 0 else YI; t.r("TM2", xx-h, s*y-h if s*y < s*y2 else s*y+h, xx+h, s*y2+h if s*y2 > s*y else s*y2-h); x, y = xx, y2
        t.r("TM2", x-h, s*YI-h, b, s*YI+h); HUMP.insert(box(l0-h-8, s*(YI-10), l1+h+8, s*(YI+ht+h+8)).to_itype(.001)); s > 0 and LEN.append(b-a+2*nh*ht-1.1*w*2*nh*.45)
    for x, net in zip(XC, range(N)): pillar(f"{'CP' if s > 0 else 'CN'}{net+1}", x, s*YP)
    # input termination
    _, w, l = R["RI"]; xi = XR+3.; t.res(xi+l, s*YI-w/2, *R["RI"], 1)
    t.stack("M1", "TM1", xi-3.5, s*YI-6, xi-.08, s*YI+6); t.stack("TM1", "TM2", xi-3.5, s*YI-1., xi-.6, s*YI+1.); t.r("M1", xi-1.5, s*YI-w/2+.1, xi-.08, s*YI+w/2-.1)
    t.stack("M1", "M4", xi+l+.08, s*YI-w/2+.1, xi+l+4, s*YI+w/2-.1)
    t.r("M3", XC[0]-60, s*50.5-1.5, XC[NS-1]+CELL[NS-1]["rx"]+3, s*50.5+1.5)                 # VCAS rail
xj = XC[NS-1]+EXT[NS-1][1]+1.; t.r("M3", xj, -52, xj+3, 52); [t.r("M3", XC[NS-1], s*50.5-1.5, xj+3, s*50.5+1.5) for s in (1, -1)]
xv = xi+l
if AB:                                                   # termination node = base bias VBH (M4, fed by the replica rail); VBB strap moved 7.5 um out
    t.r("M4", xv+.5, -YI-6, xv+4, YVB+3); t.r("M4", XC[NS-1]+58, YVB, xv+4, YVB+3); t.stack("M3", "M4", XC[NS-1]+58, YVB, XC[NS-1]+62, YVB+3)
    for s in (1, -1): t.r("M4", xv+.5, s*106, xv+4, s*125); t.r("M4", xv+.5, s*106, xv+11.5, s*110)
    t.r("M4", xv+8, -110, xv+11.5, 110)
else: t.r("M4", xv+.5, -125, xv+4, 125)                                              # VBB
VT = [x+q["tx"]-11.5 for x, q in zip(XC, CELL)]; t.r("M3", VT[0]-2, YVB, XC[NS-1]+62 if AB else VT[NS-1]+2, YVB+3)     # VBT rail (top side); the base bias VBH with a class-AB head
# ---- DC pillars, 110 um pitch, last column on the VBB drop
nc = int((xv+2-XC[0]-30)//110)+1; xk = lambda k: g5(xv+2-110*(nc-1-k)); jr = nc//2; KIND = {nc-1: "VBB", jr: "IREF", jr+1: "VCAS", jr-1: "VCAS", 1: "VCAS", nc-3 if nc-3 > jr+1 else jr+1: "VCAS"}
if nc > 12: KIND[jr-4] = "VCAS"
def drop(x):
    """x for a 4 um Metal4 drop under a decoupling capacitor, clear of the RF pads and the tail-bias drops"""
    c = [v for q in range(0, 37) for v in (x-q, x+q) if all(abs(v-a) > 32 for a in XC) and all(abs(v-a) > 6 for a in VT)]; assert c, ("no room for a drop", x); return g5(c[0])
COL = [(xk(k), s, KIND.get(k, "GND") if not (KIND.get(k) == "IREF" and s < 0) else "GND", 0) for k in range(nc) for s in (1, -1)]; DEC = []; RVC, RVB = ((YKB+7., YKB+10.), (YKB+3.5, YKB+6.5))
if N > NS:                                               # CTLE stations: VCAS, VBB and ground at every station, the CTLE bias (boost control) at the first one, a ground pair half way
    for k in range(NS, N):
        for dx, a, b_ in zip((-165, -55, 55, 165), ("GND", "IREFK", "VCAS", "GND") if k == NS else ("GND", "VCAS", "VBB", "GND"), ("GND", "VCAS", "VBB", "GND")):
            if dx == -165 and k > NS and XC[k]-XC[k-1] < 425: continue          # close stations share one ground pair
            COL += [(XC[k]+dx, 1, a, 1), (XC[k]+dx, -1, b_, 1)]
        xl = XC[k-1]+165 if k > NS else xv+2; xm = g5((XC[k]-165+xl)/2); COL += [] if XC[k]-165-xl < 220 else [(xm, 1, "GND", 1), (xm, -1, "GND", 1)]
    XKB = [v+a for v in XC[NS:] for a in (-31., CELL[NS]["rx"], -69.5)]
    for s in (1, -1): t.r("M3", xj, s*50, xj+3, s*RVC[1]); t.r("M3", xj, s*RVC[0], XC[-1]+75, s*RVC[1]); t.r("M3", xv+.5, s*RVB[0], XC[-1]+75, s*RVB[1]); t.r("M4", xv+.5, s*120, xv+4, s*RVB[1]); t.stack("M3", "M4", xv+.5, s*RVB[0], xv+4, s*RVB[1])          # VCAS and VBB rails
    t.r("M3", XC[NS]-75, YKB, VT[-1]+2, YKB+3)            # CTLE tail bias
def drop2(x, d=5.):
    c = [v for q in range(0, 37) for v in (x-q, x+q) if all(abs(v-a) > 32 for a in XC) and all(abs(v-a) > d+1 for a in XKB+VT)]; assert c, ("no room for a drop", x); return g5(c[0])
for x, s, net, st in COL:
    if net == "GND": gpillar(x, s*YD); continue
    pillar(net, x, s*YD)
    if net[:4] == "IREF": continue
    DEC.append(net); w, l = M["CZ"]; y0 = 113. if s > 0 else -113.-l; t.mim(x-w/2, y0, w, l); t.r("M5", x-w/2-1.8, y0-.6, x+w/2+1.8, y0+l+.6)
    for q in (-1, 1): t.stack("M1", "M5", x+q*(w/2+1.8), y0, x+q*(w/2+.75), y0+l, True)
    t.r("TM1", x-w/2+2, s*(113+l-4), x+w/2-2, s*158); t.stack("TM1", "TM2", x-w/2+3, s*155.6, x+w/2-3, s*158); t.r("TM2", x-w/2+3, s*152, x+w/2-3, s*160); t.r("TM2", x-RPAD, s*152, x+RPAD, s*180); t.r("TM1", x-w/2+2, y0+2, x+w/2-2, y0+l-2)
    if st: v = drop2(x); r_ = RVC if net == "VCAS" else RVB; t.r("TM1", v-2, s*150, v+2, s*r_[1]); t.stack("M3", "TM1", v-2, s*r_[0], v+2, s*r_[1])
    elif net == "VCAS": v = drop(x); t.r("TM1", v-2, s*106, v+2, s*120); t.stack("M4", "TM1", v-2, s*106, v+2, s*109.5); t.r("M4", v-2, s*49, v+2, s*109); t.stack("M3", "M4", v-2, s*49, v+2, s*52)
    else: t.stack("M4", "TM1", xv+.5, s*107, xv+4, s*111); t.r("TM1", xv+.5, s*107, xv+4, s*118)
for x, y in ((XIN, YIN+80), (XIN, -YIN-80)): gpillar(x, y)
# anode bus of the modulator: one pillar, 2 x 4.2 pF to ground
XA = XR+66.; pillar("VA", XA, 0.); w, l = M["CZ"]
for s in (1, -1):
    y0 = 33. if s > 0 else -33.-l; t.mim(XA-w/2, y0, w, l); t.r("M5", XA-w/2-1.8, y0-.6, XA+w/2+1.8, y0+l+.6); [t.stack("M1", "M5", XA+q*(w/2+1.8), y0, XA+q*(w/2+.75), y0+l, True) for q in (-1, 1)]
    t.r("TM2", XA-8, 0, XA+8, s*21); t.r("TM1", XA-8, s*15, XA+8, s*40); t.stack("TM1", "TM2", XA-8, s*15, XA+8, s*21)
# ---- bias reference: IREF pillar -> mirror diode with beta helper
def bias(x, xn, st=False):
    q1 = (x-20, 122.); q2 = (x+12, 122.)
    for q in (q1, q2): t.inst("npn13G2", dict(Nx=2), *q); t.ring(q[0]-3.05, q[0]-2.55, q[1]-2.9, q[1]+3.2); t.ring(q[0]+4.4, q[0]+4.9, q[1]-2.9, q[1]-1.6); t.ring(q[0]+4.4, q[0]+4.9, q[1]-.6, q[1]+3.2)
    t.r("M1", q1[0]-.9, 123.02, q1[0]+2.7, 124.5); t.stack("M1", "M4", q1[0]-.9, 123.4, q1[0]+2.7, 124.5)                         # IREF node
    t.stack("M4", "TM2", q1[0]-1., 125.5, q1[0]+3., 160.); t.r("M4", q1[0]-.9, 123.4, q1[0]+2.7, 127.); t.r("TM2", q1[0]-1., 154., x, 160.); t.r("TM2", x-RPAD, 152., x+RPAD, 180.)
    t.r("M1", q2[0]-1.6, 120.74, q2[0]+.5, 120.98); t.stack("M1", "M4", q2[0]-2., 119.9, q2[0]-.95, 121.); t.r("M4", q2[0]-2., 119.9, q2[0]-.95, 127.5)
    if st: t.r("M3", q1[0]-.9, 123.4, q1[0]+2.7, 127.5); t.r("M3", q1[0]-.9, 126., q2[0]-2.9, 127.5); t.stack("M3", "M4", q2[0]-4.4, 126., q2[0]-2.9, 127.5); t.r("M4", q2[0]-4.4, 126., q2[0]-.95, 127.5)
    else: t.r("M4", q1[0]+1, 126., q2[0]-.95, 127.5)
    rk = "RTR" if st or not AB else "RTH"; _, wr, lr = R[rk]; t.res(q1[0]+.925-wr/2, 115.8, *R[rk]); t.r("M1", q1[0]-1., 115.8+lr+.07, q1[0]+2.85, 117.8); t.r("M2", q1[0]-.9, 115.8+lr+.1, q1[0]+2.7, 122.7); t.vias("M1", "M2", q1[0]-.9, 115.8+lr+.1, q1[0]+2.7, 117.8)
    t.r("M1", q1[0]-.9, 113.5, q1[0]+2.75, 115.7, True)
    t.r("M1", q1[0]+2.6, 120.74, q1[0]+10., 120.98); t.res(q1[0]+10., 122., *R["RBT"]); t.r("M1", q1[0]+9.5, 120.74, q1[0]+11.9, 121.93)     # vbtr, 100R
    t.stack("M1", "M3", q1[0]+10.1, 122.57, q1[0]+11.9, 124.4); t.r("M3", q1[0]+10.1, 112., q1[0]+11.9, 124.4)                        # VBT
    t.r("M2", q2[0]-.9, 121.3, q2[0]+2.7, 122.7); t.r("M2", q2[0]-.5, 112., q2[0]+2.3, 122.); t.stack("M2", "M3", q2[0]-.5, 112., q2[0]+2.3, 114.)
    t.r("M3", q1[0]+10.1, 112., q2[0]+10, 114.); xq_ = q2[0]+6.5 if st else q1[0]+10.1; ya_, yb_ = (112., YKB+3) if st else (YVB, 114.); yr_ = YKB if st else YVB; t.r("M4", xq_, ya_, xq_+2.9, yb_); t.stack("M3", "M4", xq_, yr_, xq_+2.9, yr_+3); t.stack("M3", "M4", xq_, 112., xq_+2.9, 114.)
    t.res(q2[0]+8.5, 116., *R["RBH"]); t.stack("M1", "M3", q2[0]+8.6, 113.9, q2[0]+10.4, 115.93); t.r("M3", q2[0]+8.6, 112., q2[0]+10.4, 115.9); t.r("M1", q2[0]+8.6, 123.5, q2[0]+10.4, 136., True)
    t.r("M1", q2[0]-.9, 123.02, q2[0]+2.7, 124.5); t.stack("M1", "M3", q2[0]-.9, 123.4, q2[0]+2.7, 124.5)                         # helper collector = VCAS
    t.r("M3", q2[0]+.2, 123.4, q2[0]+2.7, 130.); t.r("M3", q2[0]+.2, 128., xn-50, 130.); t.stack("M3", "TM1", xn-52.5, 127., xn-49.5, 130.); t.r("TM1", xn-52.5, 127., xn-40, 130.)
    cw, ch = M["CV"]; t.mim(x-46, 127., cw, ch); t.r("TM1", x-34, 138., q1[0]+3., 141.); t.r("M5", x-46.6, 126.4, x-27.4, 128.); t.stack("M1", "M5", x-47.9, 127., x-46.8, 145., True); t.r("M5", x-47.9, 127., x-46., 145.)
bias(xk(jr), xk(jr+1))
if N > NS: bias(XC[NS]-55, XC[NS]+55, True)

# ================================================================ ground system
X0, X1, Y0, Y1 = XIN-55., XR+125. if N == NS else XC[-1]+230., -238., 238.; X0, X1 = 10*math.floor(X0/10), 10*math.ceil(X1/10)
for s in (1, -1): t.r("TM2", X0+2, s*198.5, X1-2, s*237.)
for (n_, x, y) in Pil:
    if n_ == "GND" and abs(y) > 150 and (x < XR+60 or min(abs(x-v) for v in XC) < 80): [t.r("TM2", x+a, math.copysign(112, y), x+b, math.copysign(151, y)) for a, b in ((-37, -15), (-11, 11), (15, 37))]
    if n_ == "GND" and abs(y) > 150: t.r("TM2", x-RPAD, math.copysign(150, y), x+RPAD, math.copysign(180, y)); t.r("TM2", x-37, y, x-28, math.copysign(226, y)); t.r("TM2", x+28, y, x+37, math.copysign(226, y))
flat = lambda lay: db.Region(t.c.begin_shapes_rec(li[lay])).merged()
allg = db.Region(); [allg.insert(p) for p in t.gnd.each()]
for x, u in zip(XC, U):
    T = db.Trans(db.Vector(round(x*1000), 0)); allg += u.gnd.transformed(T)
    for q, h in ((db.Trans(), getattr(u, 'h', None) or u.hs[0]), (db.Trans(db.Trans.M0), getattr(u, 'h', None) or u.hs[1])): allg += h.gnd.transformed(T*q)
allg.merge(); um = lambda v: int(round(v*1000)); rb = lambda *a: db.Region(box(*a).to_itype(.001))
def mesh(ox, oy, per=10., hole=6.4):
    c = db.Region(); [c.insert(box(X0+ox+i*per, Y0+oy+j*per, X0+ox+i*per+hole, Y0+oy+j*per+hole).to_itype(.001)) for i in range(int((X1-X0)/per)+1) for j in range(int((Y1-Y0)/per)+1)]
    return rb(X0, Y0, X1, Y1)-c
keep_dev = db.Region(t.c.begin_shapes_rec(ly.layer(26, 0))) + db.Region(t.c.begin_shapes_rec(li["GatPoly"]))
m1sig = flat("M1")-allg; RFP = [(x, y) for n_, x, y in Pil if n_[0] in "CI" and n_[:4] != "IREF"]
void = db.Region(); [void.insert(box(x-60, math.copysign(45, y), x+60, math.copysign(95, y)).to_itype(.001)) for x, y in RFP if x > 0]          # ground slot over the electrode, bridged half way between the cells
[void.insert(box(x-28, y-28, x+28, y+28).to_itype(.001)) for x, y in RFP if x < 0]; SPAN = []
if N > NS:                                               # wide ground slot above the electrode between the stations: the electrode keeps the inductance it has on the bare photonic chip although the chips are only 15 um apart
    ed = [XR+115]+[v for x in XC[NS:] for v in (x-118, x+118)]+[X1]; SPAN = list(zip(ed[::2], ed[1::2])); [void.insert(box(a, s*15, b, s*150).to_itype(.001)) for a, b in SPAN for s in (1, -1)]
solid = db.Region()
for s in (1, -1): solid += rb(-20, s*16, XR+15, s*40)
solid += HUMP
p1 = (mesh(1.8, 1.8)+solid).merged()-void-m1sig.sized(um(.65))-keep_dev.sized(um(.3)); p1 = p1.sized(-um(.25)).sized(um(.25)); p1 = p1.merged()
m1p = (p1+(allg.sized(um(.35))-m1sig.sized(um(.2))-keep_dev.sized(um(.2))).sized(-um(.1)).sized(um(.1))+allg).merged()
m1p = (((m1p-allg).sized(-um(.09)).sized(um(.09)))+allg).merged()
m1p = db.Region([q for q in m1p.each() if q.area() > 200e6 or not db.Region(q).interacting(allg).is_empty()])     # drop floating plane islands
m1p = (m1p+(m1p.sized(um(.12)).sized(-um(.12))-m1sig.sized(um(.25)))).merged(); m1p = (m1p.sized(-um(.08)).sized(um(.08))+allg).merged()
for _ in range(6):                                                        # trim residual corner notches of the mesh, never the drawn ground shapes
    bad = m1p.space_check(um(.185)).polygons(um(.02))+m1p.notch_check(um(.185)).polygons(um(.02))+m1p.width_check(um(.165)).polygons(um(.02))
    if bad.is_empty(): break
    m1p = ((m1p-bad.extents().sized(um(.25)).snapped(10, 10)).sized(-um(.09)).sized(um(.09))+allg).merged()
def brk(r):
    o = db.Region(); o.merged_semantics = False
    for i in range(int((X1-X0)/60)+1):
        for j in range(int((Y1-Y0)/60)+1): o += r & rb(X0+60*i, Y0+60*j, X0+60*(i+1), Y0+60*(j+1))
    return o
t.c.shapes(li["M1"]).insert(brk(m1p.dup()))
lines = HUMP.dup()
for s in (1, -1): lines += rb(-40, s*13, XR+20, s*45)
lines += rb(-80, 13, -15, 70)+rb(-80, -70, -15, -13); cells = db.Region(); [cells.insert(box(x+e[0], -48, x+e[1], 48).to_itype(.001)) for x, e in zip(XC, EXT)]
prev = m1p; tp = lambda r: r
XSL = X0+4.2+10*round((2600-X0)/10)          # 0.6 um slit in the Metal3 mesh only (M2 and M4 tie both sides): in one piece it triggers a fault in KLayout 0.30.14 break_polygons, which fills mesh holes and makes flat-mode LVS report a false short
for n_, (a, b) in enumerate((("M1", "M2"), ("M2", "M3"), ("M3", "M4"), ("M4", "M5"))):
    r = mesh(1.8+5*((n_+1) % 2), 1.8+5*((n_+1) % 2), 10., 5.4)-flat(b).sized(um(.8))-lines-cells-void-(rb(XSL, Y0, XSL+.6, Y1) if b == "M3" else db.Region()); r = r.sized(-um(.3)).sized(um(.3)).sized(um(.25)).sized(-um(.25)).merged()-flat(b).sized(um(.6))
    for _ in range(6):                                                    # corner notches and necks left by the hole pattern
        bad = r.space_check(um(.23)).polygons(um(.02))+r.notch_check(um(.23)).polygons(um(.02))+r.width_check(um(.23)).polygons(um(.02))
        if bad.is_empty(): break
        r = (r-bad.extents().sized(um(.3)).snapped(10, 10)).sized(-um(.12)).sized(um(.12)).merged()
    r = db.Region([q for q in r.each() if q.area() > 150e6]); v = db.Region(); ok = (prev & r).sized(-um(.35))
    for i in range(int((X1-X0)/10)):
        for j in range(int((Y1-Y0)/10)):
            for ox, oy in ((9., 4.), (4., 9.)): v.insert(box(X0+i*10+ox, Y0+j*10+oy, X0+i*10+ox+.19, Y0+j*10+oy+.19).to_itype(.001))
    v = v.merged() & ok; v = v.with_area(um(.19)**2, False); v = v.outside(flat(VIA[(a, b)][0]).sized(um(.4)))
    t.c.shapes(li[VIA[(a, b)][0]]).insert(v); t.c.shapes(li[b]).insert(brk(r.dup())); prev = r
# TopMetal1 ground mesh outside the RF area, tied to the Metal5 mesh
area = rb(X0, 104, X1, Y1)+rb(X0, Y0, X1, -104)+rb(XR+30, -46, X1, 46)
r = (mesh(1.8, 1.8, 10., 4.4) & area)-flat("TM1").sized(um(1.8))-lines-void; r = r.sized(-um(.85)).sized(um(1.75)).sized(-um(.9)).merged()-flat("TM1").sized(um(1.7)); r = r.sized(-um(.85)).sized(um(.85))
for _ in range(8):                                                          # trim residual corner-to-corner notches / necks
    tot = (r+flat("TM1")).merged(); bad = tot.space_check(um(1.66)).polygons(um(.05))+tot.notch_check(um(1.66)).polygons(um(.05))+tot.width_check(um(1.66)).polygons(um(.05)); bad = bad & r.sized(um(.1))
    if bad.is_empty(): break
    r = (r-bad.extents().sized(um(.6)).snapped(100, 100)).sized(-um(.85)).sized(um(.85)).merged()
r = db.Region([q for q in r.each() if q.area() > 100e6]); v = db.Region(); ok = (prev & r).sized(-um(.45))
for i in range(int((X1-X0)/10)):
    for j in range(int((Y1-Y0)/10)): v.insert(box(X0+i*10+8.8, Y0+j*10+8.8, X0+i*10+9.22, Y0+j*10+9.22).to_itype(.001))
v = v.inside(ok); v = v.outside(flat("TV1").sized(um(.5))); r = r.interacting(v); t.c.shapes(li["TV1"]).insert(v); t.c.shapes(li["TM1"]).insert(brk(r))
for l in (10, 30, 50, 67, 126, 134): [t.c.shapes(ly.layer(l, 23)).insert(box(a, -96, b, 96)) for a, b in [(XIN-30, XR+30)]+[(x-118, x+118) for x in XC[NS:]]]       # no floating fill around the RF lines and pads
for a, b in SPAN:
    for l in (8, 10, 30, 50, 67, 126, 134): [t.c.shapes(ly.layer(l, 23)).insert(box(a, s_*15.5, b, s_*149.5)) for s_ in (1, -1)]
    # localised backside etch (IHP LBE module): silicon removed under the slot. at most 1.05 mm long and 0.25 mm2 each, 100 um ribs, 50 um from pads, 30 um from Activ, 160 um from the seal ring
    e0, e1 = a+(5 if a > XR+116 else 40), min(b-5, X1-185); n_ = max(1, math.ceil((e1-e0+100)/1150)); w_ = (e1-e0-100*(n_-1))/n_
    if w_ > 131:
        for i in range(n_): u0 = g5(e0+i*(w_+100)); LBE.append((u0, g5(u0+w_))); t.c.shapes(ly.layer(157, 0)).insert(box(u0, -106, u0+w_, 106)); [t.c.shapes(ly.layer(l, 23)).insert(box(u0-31, -137, u0+w_+31, 137)) for l in (1,)]
for l in (1, 5): t.c.shapes(ly.layer(l, 23)).insert(db.Region(t.c.begin_shapes_rec(ly.layer(128, 0))).sized(um(1.2)).merged())          # the PDK fill macro reads PolyRes but never excludes it: without this, dummy Activ and GatPoly land on the salicided resistor bodies (DRC does not flag it, LVS on the filled file does)
seen = set()
for net, x, y in Pil:
    if net not in seen or net in ("VCAS", "VBB"): label(net, "TM2", x, y); seen.add(net)
SW, SH = X1-X0+60, Y1-Y0+60
sr = t.inst("sealring", dict(l=f"{SW}u", w=f"{SH}u", addLabel="nil", addSlit="nil", edgeBox="25u"), 0, 0); bb = sr.dbbox()
i = [q for q in t.c.each_inst() if q.cell.cell_index() == sr.cell_index()][0]; i.dtrans = db.DTrans(g5((X0+X1)/2-bb.center().x), g5((Y0+Y1)/2-bb.center().y))
o = db.SaveLayoutOptions(); o.write_context_info = False; ly.write(OUT+"/eic.gds", o)
bb = t.c.dbbox(); print("EIC", bb, "%.2f mm2" % (bb.area()/1e6), "pillars", len(Pil), "min pitch %.0f" % min(math.hypot(a[1]-b[1], a[2]-b[2]) for i, a in enumerate(Pil) for b in Pil[:i]))

# ================================================================ reference netlist (written from the schematic, not extracted)
ports = ["INP", "INN"]+[f"CP{k+1}" for k in range(N)]+[f"CN{k+1}" for k in range(N)]+["VCAS", "VBB", "IREF", "VA", "GND"]+(["IREFK"] if N > NS else []); n = ["* LVS reference", f".SUBCKT {TOP} "+" ".join(ports)]
q = lambda i, c, b, e, m, nx, le=None: n.append(f"Q{i} {c} {b} {e} GND {m} "+("le=900.0n we=70.00n" if m == "npn13G2" else f"le={le}u we=120.00n")+f" Nx={nx} m=1")
r = lambda i, a, b, k: n.append(f"R{i} {a} {b} GND {k[0]} w={k[1]}u l={k[2]}u m=1"); c = lambda i, a, b, k: n.append(f"C{i} {a} {b} cap_cmim w={k[0]}u l={k[1]}u m=1")
for i, z in enumerate(CELL[NS:], NS+1):
    for a, o_ in ("PN", "NP"):
        q(f"1{a}{i}", f"m{a}{i}", f"bi{a}{i}", f"e{a}{i}", "npn13G2", z["n1"]); r(f"BK{a}{i}", f"b{a}{i}", f"bi{a}{i}", R["RBK"]); q(f"2{a}{i}", f"C{a}{i}", f"vb{a}{i}", f"m{a}{i}", "npn13G2v", z["n2"], "5.0"); c(f"C{a}{i}", f"C{o_}{i}", f"b{a}{i}", z["CC"]); r(f"BB{a}{i}", f"b{a}{i}", "VBB", R["RBB"])
        r(f"CC{a}{i}", f"vb{a}{i}", "VCAS", R["RCC"]); c(f"B{a}{i}", f"vb{a}{i}", "GND", M["CB"]); r(f"Z{a}{i}", f"e{a}{i}", f"z{a}{i}", z["RZ"]); c(f"Z{a}{i}", f"z{a}{i}", f"zz{i}", z["CZ"]); q(f"T{a}{i}", f"e{a}{i}", f"vbt{i}", f"et{a}{i}", "npn13G2", 2); r(f"T{a}{i}", f"et{a}{i}", "GND", z["RT"])
    r(f"BT{i}", f"vbt{i}", "VBK", R["RBT"]); c(f"T{i}", f"vbt{i}", "GND", M["CT"])
for i, z in enumerate(CELL[:NS], 1):
    for a in "PN":
        q(f"1{a}{i}", f"m{a}{i}", f"b{a}{i}", f"e{a}{i}", "npn13G2", z["n1"]); r(f"BS{a}{i}", f"IN{a}", f"b{a}{i}", z["RBS"]); q(f"2{a}{i}", f"C{a}{i}", f"vb{a}{i}", f"m{a}{i}", "npn13G2v", z["n2"], "5.0")
        r(f"E{a}{i}", f"e{a}{i}", "GND" if AB else f"t{i}", z["RE"]); r(f"CC{a}{i}", f"vb{a}{i}", "VCAS", R["RCC"]); c(f"B{a}{i}", f"vb{a}{i}", "GND", M["CB"]); c(f"BL{a}{i}", f"vb{a}{i}", "GND", M["CBL"]); r(f"Z{a}{i}", f"e{a}{i}", f"z{a}{i}", z["RZ"]); c(f"Z{a}{i}", f"z{a}{i}", "GND" if AB else f"t{i}", z["CZ"])
    if AB: c(f"T{i}", "VBT", "GND", M["CT"]); continue
    q(f"T{i}", f"t{i}", f"vbt{i}", f"et{i}", "npn13G2", 10); r(f"T{i}", f"et{i}", "GND", z["RT"]); r(f"BT{i}", f"vbt{i}", "VBT", R["RBT"]); c(f"T{i}", f"vbt{i}", "GND", M["CT"]); r(f"SN{i}", f"t{i}", f"sn{i}", R["RSN"]); c(f"SN{i}", f"sn{i}", "GND", M["CSN"])
for a in ("INP", "INN"): r(f"term_{a}", a, "VBT" if AB else "VBB", R["RI"])
for t_, i_, v_ in (("", "IREF", "VBT"),)+((("K", "IREFK", "VBK"),) if N > NS else ()):
    q("TR"+t_, i_, "vbtr"+t_, "etr"+t_, "npn13G2", 2); q("BH"+t_, "VCAS", i_, v_, "npn13G2", 2); r("TR"+t_, "etr"+t_, "GND", R["RTH" if AB and not t_ else "RTR"]); r("BTR"+t_, "vbtr"+t_, v_, R["RBT"]); r("BH"+t_, v_, "GND", R["RBH"]); c("IREF"+t_, i_, "GND", M["CV"])
c("VA1", "VA", "GND", M["CZ"]); c("VA2", "VA", "GND", M["CZ"])
for j, net in enumerate(DEC): c(f"Z{j}", net, "GND", M["CZ"])
n.append(".ENDS"); open(OUT+"/eic.cdl", "w").write("\n".join(n)+"\n")
drawn = [dict(RBS=rval(z["RBS"]), RE=rval(z["RE"]) if z["RE"] else None, CC=cval(z["CC"]), RZ=rval(z["RZ"]), CZ=cval(z["CZ"]), RT=rval(z["RT"]) if z["RT"] else 0., cxl=z.get("cxl"), sizes={k: z[k] for k in ("n1", "n2", "RE", "RZ", "CZ", "RT")}) for z in CELL]
json.dump(dict(rpil=RPIL, rpad=RPAD, lbe=LBE, spans=SPAN, pillars=Pil, XC=XC, line=[TAP[0]-XIN]+LEN, drawn=drawn, box=[bb.left, bb.bottom, bb.right, bb.top], Rti=rval(R["RI"])), open(OUT+"/eic.json", "w"), indent=1)
