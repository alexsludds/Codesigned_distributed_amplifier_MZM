"""PIC: push-pull O-band travelling-wave Mach-Zehnder whose electrode is the collector line of the flipped driver. Generic 220 nm SOI, two metals, gdsfactory-style layer numbers.
The PIC frame is the EIC frame mirrored about the x axis (chip is flipped face down): (x, y) -> (x, -y). Reads design.json and out/eic.json. Writes out/pic.gds, out/assembly.gds and out/pic.json."""
import json, math, os, sys, numpy as np, klayout.db as db
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H+"/design.json")); E = json.load(open(H+"/out/eic.json")); Q = json.load(open(H+"/../data/mmi.json"))
LY = dict(core=(1, 0), slab=(3, 0), slab2=(2, 0), N=(20, 0), P=(21, 0), Np=(22, 0), Pp=(23, 0), Npp=(24, 0), Ppp=(25, 0), VC=(40, 0), M1=(41, 0), V1=(44, 0), M2=(45, 0), OPEN=(46, 0), HT=(47, 0), TXT=(66, 0), CHIP=(64, 0), UBM=(100, 0), UC=(48, 0), CAV=(49, 0), LBE=(103, 0), EIC=(101, 0), RES=(102, 0))
ly = db.Layout(); ly.dbu = .001; top = ly.create_cell("codesign_mzm_pic"); li = {k: ly.layer(*v) for k, v in LY.items()}; [ly.set_info(li[k], db.LayerInfo(*LY[k], k)) for k in LY]
W, YA, YR, WG = .42, 12., 68., 1.2; RSI, RCO = 60., 0.                # rib width, arm and rail position, low-loss routing width; n++ silicon 60 ohm/sq
def rect(l, x0, y0, x1, y1): top.shapes(li[l]).insert(db.DBox(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)).to_itype(.001))
def poly(l, p): top.shapes(li[l]).insert(db.DPolygon([db.DPoint(float(a), float(b)) for a, b in p]).to_itype(.001))
def octa(l, x, y, r): a = r*math.tan(math.pi/8); poly(l, [(x+u, y+v) for u, v in ((r, a), (a, r), (-a, r), (-r, a), (-r, -a), (-a, -r), (a, -r), (r, -a))])
def text(t, x, y): top.shapes(li["TXT"]).insert(db.DText(t, x, y))
_vc = {}
def vias(l, x0, y0, x1, y1, s=.5, p=1.2, e=.25):
    x0, x1, y0, y1 = min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1); nx, ny = int((x1-x0-2*e-s)/p+1e-6)+1, int((y1-y0-2*e-s)/p+1e-6)+1; assert x1-x0 >= s+2*e-1e-6 and y1-y0 >= s+2*e-1e-6, (l, x0, y0, x1, y1)
    if l not in _vc: _vc[l] = ly.create_cell("via_"+l); _vc[l].shapes(li[l]).insert(db.DBox(-s/2, -s/2, s/2, s/2))
    ox, oy = (x0+x1-(nx-1)*p)/2, (y0+y1-(ny-1)*p)/2; top.insert(db.DCellInstArray(_vc[l].cell_index(), db.DTrans(round(ox, 3), round(oy, 3)), db.DVector(p, 0), db.DVector(0, p), nx, ny))
def wire(x0, y0, x1, y1, w0=W, w1=W, n=1, l="core"):
    """straight (tapered) guide or cosine S-bend"""
    if abs(y1-y0) < 1e-9: poly(l, [(x0, y0+w0/2), (x1, y1+w1/2), (x1, y1-w1/2), (x0, y0-w0/2)]); return abs(x1-x0)
    t = np.linspace(0, 1, 121); x = x0+(x1-x0)*t; y = y0+(y1-y0)*(1-np.cos(np.pi*t))/2; g = np.arctan2((y1-y0)*np.pi/2*np.sin(np.pi*t), x1-x0); w = (w0+(w1-w0)*t)/2; poly(l, list(zip(x-np.sin(g)*w, y+np.cos(g)*w))+list(zip(x+np.sin(g)*w, y-np.cos(g)*w))[::-1]); return float(np.hypot(np.diff(x), np.diff(y)).sum())
def mmi(x, k, y=0., flip=False):
    q = Q[k]; s = -1 if flip else 1; rect("core", x, y-q["W"]/2, x+s*q["L"], y+q["W"]/2); return x+s*q["L"], q["s"], q["w1"]
# ---------------------------------------------------------------- placement
N, XC = D["N"], E["XC"]; ex0, ey0, ex1, ey1 = E["box"]; YPAD, PADW = max(-ey0, ey1)+110., 80.; xh = XC[0]-D["exh"]; NS = D.get("NS", N); WK = "wk" in D; xt = XC[NS-1]+(D["ext"] if not WK else 30.); xe = (XC[-1] if WK else xt)+D["Ltail"]; lh = xt-xh; ST = XC[NS:]
XL, XRC = ex0-330., xe+900.; YH = YPAD+(200. if D.get("chk") else 90.); RPD, RPL = E["rpad"], E["rpil"]
PIL = [(n, x, -y) for n, x, y in E["pillars"]]
# ---------------------------------------------------------------- rails: tapered under the taps, tapered again to the far end
S = [(xh+a, w) for a, w in zip(np.linspace(0, xe-xh, len(D["wk"])), D["wk"])] if WK else [(xh, D["w0"]), (xt-35, D["w1"]), (xt, D["w2"]), (xe, D["w3"])] if abs(D["w1"]-D["w2"]) > .5 else [(xh, D["w0"]), (xt, D["w1"]), (xe, D["w3"])]
wr = lambda x: float(np.interp(x, [a for a, _ in S], [b for _, b in S]))
for s in (1, -1): poly("M2", [(x, s*YR+w/2) for x, w in S]+[(x, s*YR-w/2) for x, w in S[::-1]])
for n, x, y in PIL: octa("M2", x, y, RPD); octa("OPEN", x, y, 11.); top.shapes(li["UBM"]).insert(db.DPolygon.ellipse(db.DBox(x-RPL-.05, y-RPL-.05, x+RPL+.05, y+RPL+.05), 64)); text("pillar:"+n, x, y)
rect("EIC", ex0, -ey1, ex1, -ey0); [rect("LBE", a, -106, b, 106) for a, b in E.get("lbe", [])]
# ---------------------------------------------------------------- junction periods: 50 um, T-stub per period and arm
va = [x for n, x, y in PIL if n == "VA"][0]; PER = 50.; ACT = []; F = lambda x: (D["F2"]*(x-xh >= D["xj"] and all(abs(x-q) > D["gst"]/2 for q in ST)) if WK else 0) if WK else D["F2"] if x > xt else (D["F0"]+(D["F1"]-D["F0"])*(x-xh)/lh)*((x-xh)/lh >= D["xe"])
k = 0
while xe-(k+1)*PER > xh:
    x0 = xe-(k+1)*PER; k += 1; la = round(PER*F(x0+PER/2)); la = min(la, 46)
    if la < 14 or abs(x0+PER/2-va) < 27+la/2-4: continue
    ACT.append((x0+(PER-la)/2, x0+(PER+la)/2))
J = json.load(open(H+"/../junction/junction.json"))["recipe"]                   # implant mask edges from the junction optimisation (um from the rib centre)
ACT.sort(); xj0, xj1 = ACT[0][0], ACT[-1][1]; BLK = [[ACT[0][0], ACT[0][1]]]
for a, b in ACT[1:]:
    if a-BLK[-1][1] > 130: BLK.append([a, b])
    else: BLK[-1][1] = b
for s in (1, -1):
    Y = lambda v: s*v
    rect("core", xj0-10, s*YA-W/2, xj0+1, s*YA+W/2); rect("core", xj1-1, s*YA-W/2, xj1+10, s*YA+W/2)
    rect("slab", xj0-1, Y(7.8), xj1+1, Y(16.2)); rect("core", xj0-1, s*YA-W/2, xj1+1, s*YA+W/2)          # partial-etch rib all the way; only the implants stop at the stations
    for a, sg in ((xj0-1, -1), (xj1+1, 1)): poly("slab", [(a, s*YA-4.2), (a, s*YA+4.2), (a+sg*25, s*YA+W/2), (a+sg*25, s*YA-W/2)])              # rib to strip, 25 um
    # stepped slab: thin next to the rib, intermediate from d1 and full height from d2 off the rib edge (thicknesses and distances: junction/junction.json); u = distance from the rib centre towards the rail
    U = lambda u: s*YA+s*u
    for q in (1, -1):
        rect("slab2", xj0-1, U(q*(W/2+J['d1'])), xj1+1, U(q*4.2)); rect("core", xj0-1, U(q*(W/2+J['d2'])), xj1+1, U(q*4.2))
    for a, b in ACT:
        for l, u, v in (("P", -4.2, J["xB"]), ("N", J["xP"], 4.2), ("Pp", -4.2, -J["pp"]), ("Np", J["npl"], 4.2), ("Ppp", -4.2, -J["xc"]), ("Npp", J["xc"], 4.2)): rect(l, a, U(u), b, U(v))
        rect("M1", a, Y(13.5), b, Y(16.)); vias("VC", a, Y(13.5), b, Y(16.)); vias("VC", a, Y(8.), b, Y(10.5)); xm = (a+b)/2
        rect("M2", xm-5, Y(13.5), xm+5, Y(YR-wr(xm)/2+1)); vias("V1", xm-5, Y(13.5), xm+5, Y(16.))
# anode bus: Metal1 + Metal2, a virtual ground in the differential mode, biased at VA and decoupled on the EIC through its own pillar
[rect("M1", a-3, -10.5, b+3, 10.5) for a, b in BLK]; rect("M2", min(xj0, va)-5, -5, xe+270, 5)
for a, b in ACT: vias("V1", a, -4.5, b, 4.5, p=3.)
# ---------------------------------------------------------------- substrate undercut: openings through the oxide stack and BOX, isotropic silicon etch (reach RU). Silicon stays under every pillar and between cavities
RU, ANC, CMAX = 40., 36., 330.; UW = []; va_ = [x for n, x, y in PIL if n == "VA"][0]; CAVS = []
SP = [(p+38., q-38.) for p, q in zip(XC[:NS-1], XC[1:NS])]+[(max(XC[NS-1]+120., va_+60.), ST[0]-50.)]+[(p+50., q-50.) for p, q in zip(ST[:-1], ST[1:])]+[(ST[-1]+50., xe-40.)]
stub = lambda i: xe-(i+.5)*PER                                            # stub (period) centres; the openings sit between them
for p, q in SP:
    n = max(1, math.ceil((q-p+ANC)/(CMAX+ANC))); c = (q-p-(n-1)*ANC)/n
    for i in range(n):
        u0 = p+i*(c+ANC); CAVS.append((u0, u0+c)); lo, hi = u0+RU, u0+c-RU
        for k_ in range(int((xe-hi)/PER)-1, int((xe-lo)/PER)+2):
            g0, g1 = max(lo, stub(k_)+9.), min(hi, stub(k_-1)-9.)
            if g1-g0 < 8.: continue
            yo = YR+max(wr(g0), wr(g1))/2+4.5
            for s in (1, -1):
                for y0, y1 in ((24., 40.), (yo, yo+12.)): rect("UC", g0, s*y0, g1, s*y1); UW.append((g0, y0, g1, y1))
for s in (1, -1):                                                              # heaters: thermal isolation, same etch
    for i in range(4): rect("UC", xe+298+i*37., s*20, xe+298+i*37.+25., s*30)
cav = db.Region(top.begin_shapes_rec(li["UC"])).minkowski_sum(db.Polygon.ellipse(db.Box(-RU*1000, -RU*1000, RU*1000, RU*1000), 48)).merged(); top.shapes(li["CAV"]).insert(cav)
# ---------------------------------------------------------------- optics
q1, q2 = Q["mmi1x2"], Q["mmi2x2"]; xs = xj0-1-25-80-q1["L"]-10; OPL = 0.
wire(XL, 0, XL+250, 0, .15, W); wire(XL+250, 0, XL+280, 0, W, WG); wire(XL+280, 0, xs-40, 0, WG, WG); wire(xs-40, 0, xs-10, 0, WG, W); wire(xs-10, 0, xs, 0, W, q1["w1"]); x1, sp, w1 = mmi(xs, "mmi1x2")
for s in (1, -1): wire(x1, s*sp, x1+10, s*sp, w1, W); wire(x1+10, s*sp, x1+80, s*YA); wire(x1+80, s*YA, xj0, s*YA); wire(xj1, s*YA, xe+470, s*YA)
xh0, xh1 = xe+290, xe+450; x2 = xe+470+70+10; x3 = x2+q2["L"]; rect("core", x2, -q2["W"]/2, x3, q2["W"]/2); XR = x3+10+150+250+20
for s in (1, -1):
    wire(xe+470, s*YA, xe+540, s*q2["s"]); wire(xe+540, s*q2["s"], x2, s*q2["s"], W, q2["w1"]); wire(x3, s*q2["s"], x3+10, s*q2["s"], q2["w1"], W); wire(x3+10, s*q2["s"], x3+180, s*63.5); wire(x3+180, s*63.5, XR-250, s*63.5); wire(XR-250, s*63.5, XR, s*63.5, W, .15)
    text("OUT" if s > 0 else "OUT_MON", XR-10, s*63.5)
text("IN", XL+10, 0)
# ---------------------------------------------------------------- pads
PADS = []; FEED = []; M_CHK = 3
def pad(net, x, y, w=PADW, h=PADW): rect("M2", x-w/2, y-h/2, x+w/2, y+h/2); rect("OPEN", x-w/2+4, y-h/2+4, x+w/2-4, y+h/2-4); text(net, x, y); PADS.append((net, x, y))
yg = YPAD-PADW/2-22.                                    # ground collector, Metal1, crosses below the supply lines
dc = [(n, x, y) for n, x, y in PIL if abs(y) > 150]; gx = []
for n, x, y in dc:
    s = 1 if y > 0 else -1; rect("M2", x-20, y, x+20, s*YPAD); pad(n, x, s*YPAD)
    if n == "GND": vias("V1", x-19, s*(yg-14), x+19, s*(yg+14), p=2.); gx.append((x, s))
# RF input: GSSG pads, 100 um pitch
xp = XL+330-40-150
for n, y in (("INP", -50.), ("INN", 50.)):
    px, py = [(x, y_) for m, x, y_ in PIL if m == n][0]; pad(n, xp, y); s = np.sign(y); poly("M2", [(xp+30, y+7), (xp+70, y+7), (px-40, py+7), (px, py+7), (px, py-7), (px-40, py-7), (xp+70, y-7), (xp+30, y-7)])
for s in (1, -1):
    pad("GND", xp, s*150.); px, py = [(x, y) for m, x, y in PIL if m == "GND" and 100 < abs(y) < 150 and y*s > 0][0]; poly("M2", [(xp, s*150-20), (xp+60, s*150-20), (px-20, py-20), (px, py-20), (px, py+20), (px-20, py+20), (xp+60, s*150+20), (xp, s*150+20)])
    g0 = min(x for x, q in gx if q == s); rect("M1", xp-20, s*(yg-15), xe+185, s*(yg+15)); rect("M1", xe+160, 0, xe+185, s*yg); rect("M1", xp-20, s*125, xp+20, s*(yg+15)); vias("V1", xp-19, s*130, xp+19, s*170, p=2.)
# ---------------------------------------------------------------- collector supply: 24 um lead per side from the rail at one head cell, between two pad columns, to a pad in a second row. An off-chip broadband choke connects it to VTT
if D.get("chk"):
    xf = XC[M_CHK]
    for s in (1, -1):
        cx = sorted(x for n, x, y in dc if y*s > 0); mids = [(a+b)/2 for a, b in zip(cx, cx[1:]) if 100 < b-a < 120]; xl_ = min(mids, key=lambda v: abs(v-xf)); w = 12.; y0, y1 = YR, 110.; k = w*.4142*(1 if xl_ > xf else -1); dy = abs(xl_-xf)
        poly("M2", [(xf-w, s*y0), (xf-w, s*(y1-k)), (xl_-w, s*(y1+dy-k)), (xl_-w, s*(YPAD+60)), (xl_+w, s*(YPAD+60)), (xl_+w, s*(y1+dy+k)), (xf+w, s*(y1+k)), (xf+w, s*y0)]); pad(("CP0" if [y for n, x, y in PIL if n == "CP1"][0]*s > 0 else "CN0"), xl_, s*(YPAD+100.), 100.)
        FEED.append((xf, xl_, s))
# ---------------------------------------------------------------- terminations: n++ silicon to VTT
def term(x, s, ohm, name, wd=100., lead=28e-12):
    """series line (peaking inductance, 0.7 pH/um) outward from the rail, then a silicon resistor wd wide; returns its outer edge"""
    ll = max(12., lead/.7e-12*1e0); y0 = YR+ll; Lr = ohm*wd/RSI; rect("M2", x-4, s*(YR-4), x+4, s*(y0+2)); rect("M2", x-wd/2, s*(y0), x+wd/2, s*(y0+8)); rect("M1", x-wd/2, s*y0, x+wd/2, s*(y0+8)); vias("V1", x-wd/2, s*y0, x+wd/2, s*(y0+8))
    a, b = y0+1.5, y0+6.5+Lr+5; [rect(l, x-wd/2, s*a, x+wd/2, s*(b+.0)) for l in ("slab", "core", "Npp", "RES")]; vias("VC", x-wd/2, s*a, x+wd/2, s*(y0+6.5)); rect("M1", x-wd/2, s*(y0+6.5+Lr-1), x+wd/2, s*(b+1.5)); vias("VC", x-wd/2, s*(y0+6.5+Lr), x+wd/2, s*b); vias("V1", x-wd/2, s*(y0+6.5+Lr), x+wd/2, s*b); rect("M2", x-wd/2, s*(y0+6.5+Lr-1), x+wd/2, s*(b+1.5)); return b
for s in (1, -1):
    xm = xe+46.; rect("M2", xe-1, s*YR-wr(xe)/2, xm+4, s*YR+wr(xe)/2); b = term(xm, s, D["Rt"], "Rt", lead=D["Lt"]); rect("M2", xm-50, s*(b-4), xm+50, s*YPAD); pad("VTT", xm, s*YPAD, 100.); pad("GND", xm+100., s*YPAD); rect("M2", xm+80, s*(yg-15), xm+120, s*YPAD); vias("V1", xm+81, s*(yg-14), xm+93, s*(yg+14), p=2.)
    pad("GND", xm-100., s*YPAD); rect("M2", xm-120, s*(yg-15), xm-80, s*YPAD); vias("V1", xm-119, s*(yg-14), xm-81, s*(yg+14), p=2.)
rect("M1", xm-40, -(b+1), xm+0, b+1) if False else None
# VTT halves joined on Metal1 below the bus (balance current only)
xb = xe+130.; [rect("M2", xm+40, s*(b+10), xb+15, s*(b+40)) for s in (1, -1)]; rect("M1", xb-15, -(b+40), xb+15, b+40); [vias("V1", xb-14, s*(b+11), xb+14, s*(b+39), p=2.) for s in (1, -1)]
if D["Rh"] < 5e3:                                     # head resistors, only when the design has them
    for s in (1, -1): rect("M2", xh-34, s*YR-wr(xh)/2, xh+1, s*YR+wr(xh)/2); b0 = term(xh-30, s, D["Rh"], "Rh", 60., 0.); xg = xh-30.; rect("M2", min(xh-60, xg-20), s*(b0-4), max(xh, xg+20), s*(b0+8)); rect("M2", xg-20, s*(b0-4), xg+20, s*YPAD); pad("VTT", xg, s*YPAD)
# anode bias, heaters
pad("VA", xe+260., YPAD); rect("M2", xe+250, 0, xe+270, YPAD)
for s in (1, -1):
    rect("HT", xh0, s*YA-1, xh1, s*YA+1); px = [xe+370., xe+480.]
    for i, (x, p) in enumerate(((xh0, px[0]), (xh1, px[1]))):
        sg = 1 if i else -1; x_ = x+sg*2.5; rect("HT", x, s*YA-2.5, x+sg*5, s*YA+2.5); vias("V1", x_-2.4, s*YA-2.4, x_+2.4, s*YA+2.4); yb = 60. if i else 100.; rect("M2", x_-5, s*(YA-2.5), x_+5, s*(yb+5)); rect("M2", x_-5, s*(yb-5), p+5, s*(yb+5)); rect("M2", p-5, s*(yb-5), p+5, s*YPAD); pad(("HA" if s > 0 else "HB")+"-+"[i], p, s*YPAD)
rect("CHIP", XL, -YH, XR, YH)
for x in (ex0-60, ex1+60):
    for y in (-ey1+30, -ey0-30): rect("M2", x-25, y-4, x+25, y+4); rect("M2", x-4, y-25, x+4, y+25)                                       # flip-chip alignment crosses
o = db.SaveLayoutOptions(); o.write_context_info = False; ly.write(H+"/out/pic.gds", o)
# undercut share of the electrode length outside the station zones (what sim/deck.py calls uc): mean over the lines y = 0, 12, 40, 68 um
bz = [(max(XC[NS-1]+D["cov"], 0), ST[0]-D["cst"])]+[(p+D["cst"], q-D["cst"]) for p, q in zip(ST[:-1], ST[1:])]+[(ST[-1]+D["cst"], xe)]; cov = []
for y in (0., 12., 40., 68.):
    ln = db.Region([db.DBox(p, y-.05, q, y+.05).to_itype(.001) for p, q in bz]); cov.append((ln & cav).area()/ln.area())
UCF = float(np.mean(cov))
act = sum(b-a for a, b in ACT)*1e-3; json.dump(dict(feed=FEED, uc=UCF, cavities=CAVS, active_mm=act, periods=ACT, xh=xh, xt=xt, xe=xe, xj0=xj0, eic_edge=ex1, box=[XL, -YH, XR, YH], passive_mm=dict(wide=(xs-40-XL-280)*1e-3, narrow=(xj0-x1+XR-xj1+280)*1e-3), pads=PADS), open(H+"/out/pic.json", "w"), indent=1)
print("PIC %.2f x %.2f mm, junction %.2f mm in %d periods, light joins at x = %.0f (taps %.0f..%.0f), electrode end %.0f, undercut %.0f %% of the open electrode" % ((XR-XL)/1e3, 2*YH/1e3, act, len(ACT), xj0, XC[0], XC[-1], xe, UCF*100))
# ---------------------------------------------------------------- assembly: PIC + flipped EIC pillars and top metal
A = db.Layout(); A.dbu = .001; A.read(H+"/out/pic.gds"); pc = A.top_cell(); e = db.Layout(); e.read(H+"/out/eic.gds"); et = e.top_cell(); ec = A.create_cell("eic_flipped"); T = db.Trans(db.Trans.M0)
for l, d, n in ((134, 0, 200), (126, 0, 201), (9, 35, 202), (39, 0, 203), (157, 0, 204)): r = db.Region(et.begin_shapes_rec(e.layer(l, d))).merged().transformed(T); ec.shapes(A.layer(n, 0)).insert(r)
tc = A.create_cell("assembly"); [tc.insert(db.DCellInstArray(c.cell_index(), db.DTrans())) for c in (pc, ec)]; A.write(H+"/out/assembly.gds", o)
ub = db.Region(pc.begin_shapes_rec(A.layer(100, 0))); cu = db.Region(ec.begin_shapes_rec(A.layer(202, 0))); print("pillars on EIC %d, landing pads on PIC %d, mismatch area %.3f um2" % (cu.count(), ub.count(), (cu ^ ub).sized(-100).area()*1e-6))
