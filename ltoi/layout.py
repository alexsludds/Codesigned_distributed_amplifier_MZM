"""O-band lithium tantalate Mach-Zehnder PIC under the flipped driver. layout.py EIC.json DESIGN.json OUTDIR
Layers and optical cells are those of the Luxtelligence ltoi300 kit (kit_cells.gds). PIC frame = EIC frame mirrored about the x axis: (x, y) -> (x, -y). Writes pic.gds, pic.json. The landing pads come only from EIC.json."""
import json, math, os, sys, numpy as np, klayout.db as db
H = os.path.dirname(os.path.abspath(__file__)); EF, DF, OUT = sys.argv[1:4]; E, D = json.load(open(EF)), json.load(open(DF)); os.makedirs(OUT, exist_ok=True); KP = json.load(open(H+"/kit_ports.json"))
LY = dict(RIDGE=(2, 10), SLAB=(3, 10), LABEL=(4, 0), CHIP=(6, 0), M1=(20, 0), M2=(22, 0), HRL=(23, 0), V2=(40, 0), V3=(41, 0), UBM=(100, 0), EIC=(101, 0), RES=(102, 0))
ly = db.Layout(); ly.dbu = .001; top = ly.create_cell("lt_mzm_oband"); li = {k: ly.layer(*v) for k, v in LY.items()}; [ly.set_info(li[k], db.LayerInfo(*LY[k], k)) for k in LY]
_k = db.Layout(); _k.read(H+"/kit_cells.gds"); KC = {}
for n, q in KP.items(): c = ly.create_cell(n); c.copy_tree(_k.cell(q["cell"])); KC[n] = c
R_ = {k: db.Region() for k in ("M1", "M2")}; HOLE = {k: db.Region() for k in ("M1", "M2")}          # metals are collected, cut and merged at the end; "keep" shapes are added after the cut
KEEP = {k: db.Region() for k in ("M1", "M2")}
def P_(p): return db.DPolygon([db.DPoint(float(a), float(b)) for a, b in p]).to_itype(.001)
def B_(x0, y0, x1, y1): return db.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)).to_itype(.001)
def rect(l, *b, to=None): (to or R_)[l].insert(B_(*b)) if l in R_ else top.shapes(li[l]).insert(B_(*b))
def poly(l, p, to=None): (to or R_)[l].insert(P_(p)) if l in R_ else top.shapes(li[l]).insert(P_(p))
def octa(x, y, r): a = r*math.tan(math.pi/8); return [(x+u, y+v) for u, v in ((r, a), (a, r), (-a, r), (-r, a), (-r, -a), (-a, -r), (a, -r), (r, -a))]
def text(t, x, y): top.shapes(li["LABEL"]).insert(db.DText(t, x, y))
def vias(l, x0, y0, x1, y1, s=12., e=2.5):
    """via openings of at most s with the kit's spacing (equal to the opening) and enclosure"""
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1); s = min(s, x1-x0-2*e, y1-y0-2*e); assert s >= 4., (l, x0, y0, x1, y1); nx, ny = int((x1-x0-2*e-s)/(2*s)+1e-6)+1, int((y1-y0-2*e-s)/(2*s)+1e-6)+1; ox, oy = (x0+x1-(nx-1)*2*s)/2, (y0+y1-(ny-1)*2*s)/2
    for i in range(nx):
        for j in range(ny): x, y = ox+2*s*i, oy+2*s*j; top.shapes(li[l]).insert(B_(x-s/2, y-s/2, x+s/2, y+s/2))
WR, WM, SO = .7, 2.5, 6.; LEN = {}
def wg(x0, y0, x1, y1, w0=WR, w1=WR, arm=None):
    """straight (tapered) rib or cosine S-bend, with the kit's 6 um slab on both sides; adds the length to an arm"""
    if abs(y1-y0) < 1e-9: L = abs(x1-x0); [poly(l, [(x0, y0+w0/2+o), (x1, y1+w1/2+o), (x1, y1-w1/2-o), (x0, y0-w0/2-o)]) for l, o in (("RIDGE", 0), ("SLAB", SO))]
    else:
        t = np.linspace(0, 1, 201); x = x0+(x1-x0)*t; y = y0+(y1-y0)*(1-np.cos(np.pi*t))/2; a = np.arctan2((y1-y0)*np.pi/2*np.sin(np.pi*t), x1-x0); rad = (x1-x0)**2*2/(np.pi**2*abs(y1-y0)); assert rad > 60, ("bend radius", rad); L = float(np.hypot(np.diff(x), np.diff(y)).sum())
        for l, o in (("RIDGE", 0), ("SLAB", SO)): w = (w0+(w1-w0)*t)/2+o; poly(l, list(zip(x-np.sin(a)*w, y+np.cos(a)*w))+list(zip(x+np.sin(a)*w, y-np.cos(a)*w))[::-1])
    if arm: LEN[arm] = LEN.get(arm, 0.)+L
def kit(n, x, y, port, flip=False):
    """places a kit cell with one of its ports at (x, y); returns the port positions"""
    p = KP[n]["ports"]; q = p[port]; s = -1 if flip else 1; t = db.DTrans(2 if flip else 0, False, x-s*q["x"], y-s*q["y"]); top.insert(db.DCellInstArray(KC[n].cell_index(), t)); return {k: (x+s*(v["x"]-q["x"]), y+s*(v["y"]-q["y"])) for k, v in p.items()}
# ---------------------------------------------------------------- geometry
YR, YE, G = 68., 13.5, 30.; XC = E["XC"]; ex0, ey0, ex1, ey1 = E["box"]; g = round(D["g"], 2); d = round(D["d"], 1) if D["d"] >= 1. else 0.; PIL = [(n, x, -y) for n, x, y in E["pillars"]]; xh = XC[0]-30.; xe = round(XC[-1]+D["Ltail"], 1); RPD, RPL = E["rpad"], E["rpil"]
kx = np.linspace(xh, xe, len(D["wk"])); wr_ = lambda x: float(np.interp(x, kx, D["wk"])); wh, XH1, XH2 = D.get("wh", 0.), XC[7]+77., XC[7]+277.; wr = lambda x: wr_(x) if not wh or x > XH2 else wh+(wr_(x)-wh)*max(0., (x-XH1)/(XH2-XH1)); YA = (-YR+YE+d+g/2, YR+YE+d+g/2); YM = sum(YA)/2; YPAD, YGR = max(-ey0, ey1)+110., 340.          # arms, their mid-line, bond pad row, edge of the Metal1 ground
yg0 = YE+2*d+g          # near edge of the ground on the light side, from the rail centre
# ---------------------------------------------------------------- rails (Metal1 + Metal2), grounds
X = np.unique(np.r_[kx, xh, xe, XH1, XH2]); LOW = lambda c, x: c+YE-wr(x)
for c in (-YR, YR):
    for l in ("M1", "M2"): poly(l, [(x, c+YE) for x in X]+[(x, LOW(c, x)) for x in X[::-1]])
XG0, XG1 = xh, xe
for l in ("M1", "M2"):
    poly(l, [(XG0, -YR+yg0), (XG1, -YR+yg0)]+[(x, LOW(YR, x)-G) for x in X[::-1]])                               # centre ground
    yo = YGR if l == "M1" else 145.; xr = xe+(260. if l == "M1" else 0.)
    poly(l, [(XG0, YR+yg0), (XG1, YR+yg0), (XG1, yo), (XG0, yo)]); poly(l, [(x, LOW(-YR, x)-G) for x in X]+[(XG1, -yo), (XG0, -yo)])
for s in (1, -1): rect("M1", XG1-1, s*175., xe+215., s*YGR)
if d:
    n = int((xe-xh)/50); u0 = (xe-xh-n*50)/2+xh
    for i in range(n):
        for c in (-YR, YR): a = u0+50*i+2.5; rect("M1", a, c+YE+d-2, a+45, c+YE+d); rect("M1", a+17.5, c+YE-1, a+27.5, c+YE+d); rect("M1", a, c+YE+d+g, a+45, c+YE+d+g+2); rect("M1", a+17.5, c+YE+d+g, a+27.5, c+yg0+1)
# ---------------------------------------------------------------- pillars
for n, x, y in PIL: poly("M2", octa(x, y, RPD), KEEP); top.shapes(li["UBM"]).insert(db.DPolygon.ellipse(db.DBox(x-RPL-.05, y-RPL-.05, x+RPL+.05, y+RPL+.05), 64)); text("pillar:"+n, x, y); (poly("M1", octa(x, y, RPD)) if n[:2] in ("CP", "CN") else None)
rect("EIC", ex0, -ey1, ex1, -ey0)
# ---------------------------------------------------------------- collector supply (Metal2) from the rail at head cell 4, over a slot in the ground, between two DC columns
PADS = []; FEED = []; K4 = 3; dc = [(n, x, y) for n, x, y in PIL if abs(y) > 150]
def pad(net, x, y, w=80., h=80.): rect("M2", x-w/2, y-h/2, x+w/2, y+h/2, to=KEEP); text(net, x, y); PADS.append((net, x, y))
xf = XC[K4]
for s in (1, -1):
    cx = sorted(x for n, x, y in dc if y*s > 0); mid = [(a+b)/2 for a, b in zip(cx, cx[1:]) if 100 < b-a < 120]; xl = min(mid, key=lambda v: abs(v-xf)); w, y0, y1 = 10., YR, 118.; k = w*.4142*(1 if xl > xf else -1); dy = abs(xl-xf)
    p = [(xf-w, s*y0), (xf-w, s*(y1-k)), (xl-w, s*(y1+dy-k)), (xl-w, s*(YPAD+60)), (xl+w, s*(YPAD+60)), (xl+w, s*(y1+dy+k)), (xf+w, s*(y1+k)), (xf+w, s*y0)]; ybeg = (YR+yg0) if s > 0 else -(LOW(-YR, xf)-G)          # first ground edge met by the lead
    q = db.Region(P_(p)); win = db.Region(B_(xf-300, s*(ybeg+8), xf+300, s*(YPAD+200))); [HOLE[l].insert(q.sized(14000) & (win if l == "M1" else db.Region(B_(xf-300, s*(ybeg-.1), xf+300, s*(YPAD+200))))) for l in ("M1", "M2")]
    [rect("M1", xl-60, s*yy, xl+60, s*(yy+8), to=KEEP) for yy in (205., 290.)]; poly("M2", p, KEEP); net = "CP0" if s < 0 else "CN0"; pad(net, xl, s*(YPAD+100.), 100., 100.); FEED.append((xf, xl, s))
# ---------------------------------------------------------------- ground bridges (Metal2) over the rails; the rail runs under them in Metal1 only
BUSY = [(x-RPD-12, x+RPD+12) for n, x, y in PIL if n[:2] in ("CP", "CN", "VA")]+[(xf-32, xf+32)]; BR = []; a = xh+70.; n = math.ceil((xe-50-a)/450.)
for i in range(n+1):
    x = a+(xe-50-a)*i/n
    for dx in sorted(range(-150, 151, 5), key=abs):
        if xh+30 < x+dx < xe-10 and all(not lo < x+dx < hi for lo, hi in BUSY): x += dx; break
    BR.append(round(x, 1))
for x in BR:
    for c in (-YR, YR): rect("M2", x-9, LOW(c, x)-2, x+9, c+YE+2, to=HOLE); (rect("M1", x-6, LOW(c, x)-2, x+6, c+YE-12, to=HOLE) if wr(x) > 16 else None)          # and is 12 um wide there
    rect("M2", x-3, -125, x+3, 125, to=KEEP)
# ---------------------------------------------------------------- strap vias on rails and grounds
def free(x, m): return all(abs(x-b) > 9+m for b in BR)
for c in (-YR, YR): w = wr(xe); vias("V2", xe-29, c+YE-w, xe-12, c+YE, s=min(12., w-5))          # strap next to the termination
for x in np.arange(xh+10, xe-9, 24.):
    for c in (-YR, YR):
        if free(x, 9.) and x < xe-45 : w = min(wr(x+v) for v in np.linspace(-11, 11, 12)); vias("V2", x-8.5, c+YE-w, x+8.5, c+YE, s=min(12., w-5))
    if x < xe-10: vias("V2", x-8.5, -30., x+8.5, 0.); vias("V2", x-8.5, YR+yg0+2, x+8.5, YR+yg0+19) if abs(x-xf) > 60 else None; (vias("V2", x-8.5, LOW(-YR, x)-G-23, x+8.5, LOW(-YR, x)-G-6) if abs(x-xf) > 60 else None)
# ---------------------------------------------------------------- DC columns to the bond pad row
for n, x, y in dc:
    s = 1 if y > 0 else -1; rect("M2", x-20, s*169, x+20, s*YPAD, to=KEEP); pad(n, x, s*YPAD)
    if n == "GND": vias("V2", x-20, s*200, x+20, s*332)
# ---------------------------------------------------------------- RF input: GSSG pads, 100 um pitch, then 54 ohm coplanar lines in Metal2 (30 um wide, 12 um gaps, ground strip between them) over the light
XP = -505.
for n, s in (("INP", -1), ("INN", 1)): pad(n, XP, s*50.); poly("M2", [(XP+30, s*85), (XP+45, s*85), (XP+65, s*62), (-87, s*62), (-87, s*32), (XP+65, s*32), (XP+45, s*15), (XP+30, s*15)], KEEP)
poly("M2", [(XP+75, -20), (XP+75, 20), (xh+4, 20), (xh+4, -20)], KEEP)
for s in (1, -1):
    pad("GND", XP, s*150.); poly("M2", [(XP, s*110.), (XP+45, s*110.), (XP+65, s*74.), (-87, s*74.), (-87, s*165.), (XP, s*190.)], KEEP); rect("M1", -290, s*140., xh+2, s*165., to=KEEP); vias("V2", -290, s*138, -87, s*165)
# ---------------------------------------------------------------- resistors in the high-resistivity layer; 2.58 ohm/sq inferred from the kit's own termination (two 58.1 x 1.5 um branches = 50 ohm)
RS = 2.58; RSQ = {}
def res(x0, sg, yc, ohm, name, Lr=58., ln=None, wmin=3.):
    """resistor along x from x0 in direction sg; contacts 17 um long; returns the far contact (x range)"""
    w = max(wmin, Lr*RS/ohm); Lr = ohm*w/RS; xs = [x0, x0+sg*17, x0+sg*(17+Lr), x0+sg*(34+Lr)]; h = max(17., w+4)/2; rect("HRL", xs[0], yc-h, xs[1], yc+h); rect("HRL", xs[2], yc-h, xs[3], yc+h); rect("HRL", xs[1]-sg, yc-w/2, xs[2]+sg, yc+w/2); rect("RES", xs[1], yc-w/2-.5, xs[2], yc+w/2+.5)
    rect("M2", xs[0], yc-h, xs[1], yc+h, to=KEEP); rect("M2", xs[2], yc-h, xs[3], yc+h, to=KEEP); vias("V3", xs[0], yc-h, xs[1], yc+h); vias("V3", xs[2], yc-h, xs[3], yc+h); RSQ[name] = (round(w, 2), round(Lr, 1)); return sorted((xs[2], xs[3]))
xb = {}
for c, s in ((-YR, -1), (YR, 1)):
    yh = c+2.; a, b = res(xh+10., -1, yh-0., D["Rh"], "Rh"); rect("M2", a, yh-8.5, b, s*YPAD, to=KEEP); xv = (a+b)/2; xb["h"] = xv
    a, b = res(xe-10., 1, c-2., D["Rt"], "Rt"); rect("M2", a, c-10.5, b+10, s*YPAD, to=KEEP); rect("M2", a, s*190, a+130, s*330, to=KEEP); xb["t"] = (a+b)/2+5          # VTT plate over the Metal1 ground: decoupling
    pad("VTT", round(xv, 1), s*YPAD); pad("VTT", round(xb["t"], 1), s*YPAD); pad("GND", xe-60., s*YPAD); rect("M2", xe-80, s*205, xe-40, s*YPAD, to=KEEP); vias("V2", xe-80, s*205, xe-40, s*332)
# ---------------------------------------------------------------- optics
XL = -790.; p = kit("edge_coupler_oband", XL-10, 0., "o1"); x = p["o2"][0]; wg(x, 0, -455, 0); wg(-455, 0, -375, YM); m = kit("mmi1x2_oband", -375, YM, "o1"); XI = -119.
OFF = 82.; XT = 100.
for a, (o, s) in (("A2", ("o2", 1)), ("A1", ("o3", -1))):
    x0, y0 = m[o]; ya = YM+s*(YA[1]-YM); wg(x0, y0, x0+10, y0, arm=a); wg(x0+10, y0, XI, YM+s*OFF, arm=a); wg(XI, YM+s*OFF, -86, YM+s*OFF, arm=a); wg(-86, YM+s*OFF, -11, ya, arm=a); wg(-11, ya, -11+XT, ya, WR, WM, arm=a); wg(-11+XT, ya, xe, ya, WM, WM, arm=a); wg(xe, ya, xe+XT, ya, WM, WR, arm=a)
LH, xq = 500., xe+260.; x1 = xq+LH+30.; x2 = x1+190.
for a, s in (("A2", 1), ("A1", -1)):
    ya = YM+s*(YA[1]-YM); wg(xe+XT, ya, x1, ya, arm=a); wg(x1, ya, x2, YM+s*1.95, arm=a)
    w = 2.5; rect("HRL", xq, ya-w/2, xq+LH, ya+w/2); rect("RES", xq+17, ya-w/2-.5, xq+LH-17, ya+w/2+.5); yo = 1 if s > 0 else -1
    for i, xx in enumerate((xq, xq+LH-17)): rect("HRL", xx, ya-8.5, xx+17, ya+8.5); rect("M2", xx, ya-yo*8.5, xx+17, yo*YPAD, to=KEEP); vias("V3", xx, ya-8.5, xx+17, ya+8.5); xx_ = xx+8.5; pad(("HA" if s > 0 else "HB")+"-+"[i], round(xx_, 1), yo*YPAD)
q = KP["mmi2x2_oband"]["ports"]; m = kit("mmi2x2_oband", x2, YM+q["o1"]["y"], "o1"); x3 = m["o3"][0]; XR = x3+210.+160.+30.
for o, s, t in (("o3", 1, "OUT"), ("o4", -1, "OUT_MON")): x0, y0 = m[o]; yo = YM+s*63.5; wg(x0, y0, x0+10, y0); wg(x0+10, y0, x0+200, yo); wg(x0+200, yo, XR-160, yo); kit("edge_coupler_oband", XR+10, yo, "o1", True); text(t, XR-20, yo)
text("IN", XL+20, 0); YH = YPAD+200.; rect("CHIP", XL, -YH, XR, YH)
for x in (ex0-60, ex1+60):
    for y in (-ey1+30, -ey0-30): (rect("M2", x-25, y-4, x+25, y+4, to=KEEP), rect("M2", x-4, y-25, x+4, y+25, to=KEEP)) if not (x > ex1) else None          # alignment crosses (left side; on the right the ground sheet carries openings)
# ---------------------------------------------------------------- Metal2 clearance around everything kept, then write
for l in ("M1", "M2"):
    r = (R_[l].merged()-HOLE[l]).merged().sized(-3000).sized(3000); top.shapes(li[l]).insert((r+KEEP[l]).merged())
for l in ("RIDGE", "SLAB"): r = db.Region(top.shapes(li[l])).merged(); r = r.sized(800).merged().sized(-800) if l == "SLAB" else r; top.shapes(li[l]).clear(); top.shapes(li[l]).insert(r)
o = db.SaveLayoutOptions(); o.write_context_info = False; ly.write(OUT+"/pic.gds", o)
json.dump(dict(g=g, d=d, xh=xh, xe=xe, electrode_mm=(xe-xh)/1e3, arms=YA, arm_length=LEN, box=[XL, -YH, XR, YH], bridges=BR, resistors=RSQ, pads=PADS, feed=FEED), open(OUT+"/pic.json", "w"), indent=1)
print("PIC %.2f x %.2f mm, electrode %.2f mm, arms at y = %.1f and %.1f, arm length difference %.3f um, %d ground bridges, resistors (width, length) %s" % ((XR-XL)/1e3, 2*YH/1e3, (xe-xh)/1e3, *YA, LEN["A1"]-LEN["A2"], len(BR), RSQ))
