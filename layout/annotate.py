"""Annotated layout pictures with zoom-ins, drawn from the GDS files. annotate.py [pic] [eic] [lt] -> docs/layout_pic.png, docs/layout_eic.png, ltoi/docs/layout.png"""
import sys, os, json, klayout.db as db, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.path import Path; from matplotlib.patches import PathPatch, Rectangle, Patch
H = os.path.dirname(os.path.abspath(__file__)); INK, MUT, RED = "#191919", "#555555", "#d03b3b"; plt.rcParams.update({"font.size": 9.5, "font.family": ["Arial", "Helvetica"], "text.color": INK})


class View:
    """one window of a layout; coordinates in um, off: position of the drawn cell in the window's frame"""
    def __init__(s, ax, l, win, title=None, pad=(0, 0, 0, 0), frame=True):
        s.ax, s.l, s.w = ax, l, win; ax.set_aspect("equal"); ax.set_xlim(win[0]-pad[0], win[2]+pad[2]); ax.set_ylim(win[1]-pad[1], win[3]+pad[3]); ax.set_xticks([]); ax.set_yticks([]); s.leg = []
        for q in ax.spines.values(): q.set_visible(False)
        if frame: ax.add_patch(Rectangle((win[0], win[1]), win[2]-win[0], win[3]-win[1], fc="none", ec="#999999", lw=.8, zorder=60, clip_on=False))
        if title: ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=5)
    def region(s, key, cell=None, off=(0, 0)):
        c = cell or s.l.top_cell(); i = s.l.find_layer(*key)
        if i is None: return db.Region()
        b = db.DBox(s.w[0]-off[0], s.w[1]-off[1], s.w[2]-off[0], s.w[3]-off[1]).to_itype(s.l.dbu); return (db.Region(c.begin_shapes_rec_touching(i, b)) & db.Region(b)).merged()
    def fill(s, r, col, name=None, z=1, alpha=1., ec=None, lw=.3, off=(0, 0), hatch=None):
        if not isinstance(r, db.Region): r = s.region(r, off=off)
        V, C = [], []; u = s.l.dbu
        for p in r.each():
            for loop in [list(p.each_point_hull())]+[list(p.each_point_hole(h)) for h in range(p.holes())]: V += [(q.x*u+off[0], q.y*u+off[1]) for q in loop]+[(0, 0)]; C += [Path.MOVETO]+[Path.LINETO]*(len(loop)-1)+[Path.CLOSEPOLY]
        if V: s.ax.add_patch(PathPatch(Path(V, C), fc=col, ec=ec or col, lw=lw, alpha=alpha, zorder=z, hatch=hatch))
        if name and V: s.leg.append(Patch(fc=col, ec=ec or col, alpha=alpha, label=name))
    def legend(s, ncol=8, y=-.02, **k): s.ax.legend(handles=s.leg, ncol=ncol, loc="upper left", bbox_to_anchor=(-.005, y), frameon=False, fontsize=8.5, handlelength=1.3, handleheight=.9, columnspacing=1.3, handletextpad=.5, borderaxespad=0, **k)
    def note(s, text, to, at, ha="center", va="center", col=INK, fs=9.5):
        """label at `at`, thin line to one or several points"""
        for q in ([to] if isinstance(to[0], (int, float)) else to): s.ax.annotate("", q, at, arrowprops=dict(arrowstyle="-", color=INK, lw=.8, shrinkA=0, shrinkB=0), zorder=70, annotation_clip=False); s.ax.plot(*q, "o", ms=3, color=INK, zorder=71, clip_on=False)
        s.ax.text(*at, text, ha=ha, va=va, fontsize=fs, color=col, zorder=72, linespacing=1.15, bbox=dict(fc="white", ec="none", alpha=.92, pad=1.6))
    def text(s, x, y, t, **k): s.ax.text(x, y, t, zorder=72, **{**dict(ha="center", va="center", fontsize=9.5, bbox=dict(fc="white", ec="none", alpha=.85, pad=1.2)), **k})
    def zoom(s, b, t):
        s.ax.add_patch(Rectangle((b[0], b[1]), b[2]-b[0], b[3]-b[1], fc="none", ec=RED, lw=1.5, zorder=65)); s.ax.text(b[0], b[3], t, ha="left", va="bottom", color="white", fontsize=9.5, fontweight="bold", zorder=73, bbox=dict(fc=RED, ec="none", pad=1.6))
    def pads(s, y, names, fs=8):
        for n, x in names: s.text(x, y, n, fontsize=fs, bbox=dict(fc="none", ec="none"))
    def span(s, x0, x1, y, t, up=True, dy=0): s.ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="|-|,widthA=.25,widthB=.25", color=INK, lw=.9, shrinkA=0, shrinkB=0), zorder=70, annotation_clip=False); s.ax.text((x0+x1)/2, y+dy, t, ha="center", va="bottom" if up else "top", fontsize=9.5, zorder=72)
    def bar(s, L, t=None, x=None, y=None):
        w = s.w; x = w[2]-L-.03*(w[2]-w[0]) if x is None else x; y = w[1]+.05*(w[3]-w[1]) if y is None else y; s.ax.plot([x, x+L], [y, y], color=INK, lw=3.2, solid_capstyle="butt", zorder=80, clip_on=False); s.ax.annotate(t or "%g µm" % L, (x+L/2, y), (0, 5), textcoords="offset points", ha="center", va="bottom", fontsize=9, zorder=80, bbox=dict(fc="white", ec="none", alpha=.85, pad=1))


class Sheet:
    """figure measured in inches from the top left corner; every panel keeps the proportions of its window"""
    def __init__(s, w, h): s.f, s.W, s.H_ = plt.figure(figsize=(w, h)), w, h
    def at(s, x, y, w, win, pad=(0, 0, 0, 0)): h = w*(win[3]-win[1]+pad[1]+pad[3])/(win[2]-win[0]+pad[0]+pad[2]); return s.f.add_axes([x/s.W, 1-(y+h)/s.H_, w/s.W, h/s.H_])
    def view(s, l, x, y, w, win, title, pad=(0, 0, 0, 0)): return View(s.at(x, y, w, win, pad), l, win, title, pad)
    def key(s, x, y, items, title, ncol=1): a = s.f.add_axes([x/s.W, 1-(y+1)/s.H_, .1, 1/s.H_]); a.axis("off"); a.legend(handles=items, ncol=ncol, loc="upper left", bbox_to_anchor=(0, 1), frameon=False, fontsize=9.5, title=title, alignment="left", title_fontproperties=dict(weight="bold", size=11), labelspacing=.75, columnspacing=2, borderaxespad=0)
    def save(s, n): s.f.savefig(H+"/../"+n, dpi=180, facecolor="white"); plt.close(s.f); print(n)


# ================================================================ silicon photonic chip
def pic():
    l = db.Layout(); l.read(H+"/out/pic.gds"); Q = json.load(open(H+"/out/pic.json")); E = json.load(open(H+"/out/eic.json")); D = json.load(open(H+"/design.json")); XC, NS = E["XC"], D["NS"]; xe, ed, P, bx = Q["xe"], Q["eic_edge"], Q["periods"], tuple(Q["box"])
    SI, M1, M2, CAV, UC, CU, RES, HT = "#26323b", "#7fb77e", "#efc25a", "#d9efec", "#1a9e8f", "#b4541f", "#7a4a9e", "#c2387f"
    def base(v, metal=.8):
        v.fill((49, 0), CAV, "undercut cavity below", 1); v.fill((41, 0), M1, "Metal1", 3, .75); v.fill((45, 0), M2, "Metal2", 4, metal, ec="#a87d1c"); v.fill((48, 0), UC, "opening for the etch", 5); v.fill((1, 0), SI, "silicon (light guide)", 6, lw=.9); v.fill((47, 0), HT, "heater", 6, lw=.8); v.fill((102, 0), RES, "resistor (n++ silicon)", 7); v.fill((100, 0), CU, "copper pillar", 8)
        v.ax.add_patch(Rectangle((-215, -293), ed+215, 586, fc="none", ec="#2a78d6", lw=1.3, ls=(0, (5, 3)), zorder=20)); return v
    k = min(range(len(P)), key=lambda i: abs(P[i][1]-2592)); d0 = P[k][1]-6; A, B, C_, Dz, F_ = (-480, -430, 800, 430), (1500, -239, 2000, 239), (2440, -85, 2680, 85), (d0, 6.6, d0+14.7, 17.0), (5300, -290, 6717, 445)
    s = Sheet(13, 19.95); pd = (20, 330, 20, 330)
    v = base(s.view(l, .25, .45, 12.5, bx, "Photonic chip, %.2f × %.2f mm, true proportions" % ((bx[2]-bx[0])/1e3, (bx[3]-bx[1])/1e3), pd))
    v.note("light in", (-535, 0), (-420, 770)); v.note("signal pads\nG S S G", (-405, 190), (-60, 790)); v.note("collector supply pad\n(external choke)", (660, 550), (560, 790)); v.note("driver chip outline\n(flipped on top)", (1300, 293), (1330, 790)); v.note("supply pads", (2146, 440), (2146, 770)); v.note("junction, %.2f mm in %d periods" % (Q["active_mm"], len(P)), (3500, 14), (3500, 770)); v.note("far-end\nterminations", (xe+46, 215), (5270, 790)); v.note("phase\nheaters", (6060, 20), (5930, 790)); v.note("2 × 2\ncombiner", (6262, 8), (6420, 790))
    v.span(XC[0], XC[NS-1], -720, "pillars of the 8 head cells", False, -20); v.note("rail, one per side", (2300, -68), (2350, -780)); v.note("4 CTLE stations: one pillar pair each", [(x, -68) for x in XC[NS:]], (4000, -780)); v.note("light out", [(6700, 63.5), (6700, -63.5)], (6560, -780))
    for b, t in ((A, "A"), (B, "B"), (C_, "C"), (F_, "E")): v.zoom(b, t)
    v.bar(500, x=5200, y=-560)
    y = 4.0; v = base(s.view(l, .25, y, 7.25, A, "A  Light and signal input, first head cells")); lay_ = list(v.leg)
    v.note("light guide", (-300, 0), (-250, 75)); v.note("signal lead to the driver", (-250, -45), (-220, -330)); v.note("head-end\ntermination\n%.0f Ω" % D["Rh"], (30, 105), (-110, 235)); v.note("rail\n(collector line)", (370, 68), (370, 130)); v.note("pillar pair of\nhead cell 1", [(XC[0], 68), (XC[0], -68)], (175, 0)); v.note("collector supply lead", (660, -300), (520, -355)); v.note("supply and ground pillars", [(165, 182), (275, 182), (385, 182)], (275, 250)); v.note("driver chip edge", (-215, 200), (-330, 340)); v.bar(200, x=-460, y=-405)
    v = base(s.view(l, 7.7, y, 5.05, B, "B  Light splits and enters the junction"))
    v.note("1 × 2 splitter", (1588, 0), (1560, -38)); v.note("last head pillar", (XC[NS-1], 68), (1560, 115)); v.note("anode bias pillar", (1764, 0), (1764, 125)); v.note("anode bus\nbetween the arms", (1900, 0), (1915, -125)); v.note("two arms", [(1660, 12), (1660, -12)], (1650, -120)); v.note("first T-stub", (P[0][0]+23, 38), (1655, 38)); v.note("supply pillar", (1705, -182), (1775, -182)); v.bar(100, x=1880, y=-222)
    y = 9.4; v = base(s.view(l, .25, y, 6.12, C_, "C  Junction section: T-stubs over the undercut"), .85); st = [(a+b)/2 for a, b in P if C_[0] < a and b < C_[2]]
    v.note("T-stub, one every 50 µm", [(st[1], 40), (st[2], 40)], ((st[1]+st[2])/2, 76)); v.note("rail", (st[0]-5, 68), (st[0]+22, 68)); v.note("openings; the silicon\nbelow is etched away", (st[0]+25, -32), (st[0]+25, -62)); v.note("arm 1", (2452, 12), (2462, 30)); v.note("arm 2", (2452, -12), (2462, -30)); v.note("anode bus", (2665, 0), (2658, -30)); v.zoom(Dz, "D"); v.bar(50, x=2622, y=-80)
    v = s.view(l, 6.63, y, 6.12, Dz, "D  One arm from above: rib and implants between two periods"); Pc, Nc = ("#f7cdbd", "#ea8f73", "#b8391b"), ("#c3dcf3", "#7db1e4", "#1f5fa8")
    v.fill((3, 0), "#e3e7ea", "undoped silicon", 1); v.fill((21, 0), Pc[0], "P body", 2); v.fill((20, 0), Nc[0], "N body", 2); v.fill((23, 0), Pc[1], "P+", 3); v.fill((22, 0), Nc[1], "N+", 3); v.fill((25, 0), Pc[2], "P++", 4); v.fill((24, 0), Nc[2], "N++", 4); v.fill((41, 0), M1, "Metal1", 6, .55); v.fill((40, 0), "#111111", "contact", 7)
    w = .21; v.ax.add_patch(Rectangle((Dz[0], 12-w), Dz[2]-Dz[0], 2*w, fc="none", ec=INK, lw=1.6, zorder=8)); v.leg.append(Patch(fc="none", ec=INK, lw=1.4, label="rib, 420 nm wide"))
    v.note("light runs in the rib;\npn boundary near its centre", (d0+2.5, 12), (d0+8, 13.6)); v.text(d0+8, 16.3, "contact side of the rail (3.3 V)"); v.text(d0+8, 7.1, "anode bus side (+%.2f V)" % D["Va"]); v.note("4 µm between periods:\nguide continues, implants stop", (d0+8, 12), (d0+8, 10.2)); v.bar(2, x=d0+12.3, y=6.85); v.legend(6, y=-.02)
    y = 14.9; v = base(s.view(l, .25, y, 9.3, F_, "E  Far end: driver chip stops; terminations, heaters and output"))
    v.note("driver chip edge", (ed, 230), (5445, 345)); v.note("junction runs on for\n%.1f mm after the\nlast CTLE station" % ((xe-XC[-1])/1e3), (5560, 12), (5475, -190)); v.note("termination\n%.0f Ω per rail" % D["Rt"], (xe+46, 215), (5905, 215)); v.note("phase heater\non each arm", [(6060, 12), (6060, -12)], (6060, -140)); v.note("2 × 2 combiner", (6262, 0), (6262, 90)); v.note("output", (6600, 63.5), (6600, 120)); v.note("monitor output", (6600, -63.5), (6600, -115)); v.pads(403, (("VTT", xe+46), ("VA", xe+260), ("HA−", xe+370), ("HA+", xe+480), ("GND", xe-54), ("GND", xe+146))); v.bar(200, x=6480, y=-265)
    s.key(9.85, y, lay_+[Patch(fc="none", ec="#2a78d6", ls=(0, (3, 2)), lw=1.3, label="driver chip outline"), Patch(fc=HT, label="heater")], "Layers in A, B, C and E"); s.save("docs/layout_pic.png")


# ================================================================ driver chip
def eic():
    l = db.Layout(); l.read(H+"/out/eic.gds"); E = json.load(open(H+"/out/eic.json")); D = json.load(open(H+"/design.json")); XC, NS, bx = E["XC"], D["NS"], tuple(E["box"]); T = l.top_cell(); hc = 2; q = E["drawn"][hc]; n1, n2 = q["sizes"]["n1"], q["sizes"]["n2"]; x0, x1 = XC[hc], XC[NS+1]
    AC, EM, M2, M3, M5, TM1, TM2, MIM, CU, RES, LBE = "#5cb85c", "#d0312d", "#8fb6d9", "#d98a8a", "#d9c77a", "#e8b04a", "#efc25a", "#6aa6a0", "#b4541f", "#7a4a9e", "#e9d8f0"
    A, B, G, Z = (-170, -205, 700, 205), (x0-78, -92, x0+78, 92), (x1-100, -92, x1+75, 92), (x0-24, -1.5, x0+34, 26); s = Sheet(13, 20.75)
    def chip(v): v.fill((157, 0), LBE, "silicon etched away from the back", 1, ec="#b58fc6"); v.fill((134, 0), TM2, "TopMetal2", 3, .85, ec="#a87d1c"); v.fill((36, 0), MIM, "capacitor (MIM)", 4); v.fill((26, 0), EM, "transistors", 6, lw=.8); v.fill((128, 0), RES, "resistor", 5, lw=.6); v.fill((9, 35), CU, "copper pillar", 8); return v
    def cell(v, c, o):
        g = lambda *k: v.region(k, c, o); k = dict(off=o); v.fill((134, 0), TM2, "TopMetal2", 1.5, .6, ec="#a87d1c"); v.fill(g(126, 0), TM1, "TopMetal1", 2, .55, **k); v.fill(g(67, 0), M5, "Metal5", 2, .45, **k); v.fill(g(30, 0), M3, "Metal3", 3, .6, **k); v.fill(g(10, 0), M2, "Metal2", 3, .7, **k); v.fill(g(36, 0), MIM, "capacitor (MIM)", 4, **k); v.fill(g(1, 0), AC, "active silicon", 5, .55, **k); v.fill(g(128, 0)+g(24, 0), RES, "resistor", 6, **k); v.fill(g(33, 0)+g(156, 0), EM, "emitters", 7, lw=1.1, **k); v.fill((9, 35), CU, "copper pillar", 8, .9); return v
    v = chip(s.view(l, .25, .45, 12.5, bx, "Driver chip, %.2f × %.2f mm, true proportions, seen on its face" % ((bx[2]-bx[0])/1e3, (bx[3]-bx[1])/1e3), (20, 260, 20, 230)))
    v.span(XC[0]-75, XC[NS-1]+75, 340, "head: %d cascode cells drive the line" % NS, dy=20); v.note("anode bias pillar", (1764, 0), (2020, 420)); v.note("%d CTLE stations along the modulator" % (len(XC)-NS), [(x, 90) for x in XC[NS:]], (4000, 440)); v.note("signal input", [(-100, 40), (-100, -40)], (-40, -430)); v.note("input line", (520, -28), (450, -430)); v.note("CP / CN pillars: outputs\ninto the modulator rails", [(XC[4], -68), (XC[5], -68)], (1010, -440)); v.note("input\ntermination", (1705, -28), (1640, -440)); v.note("silicon removed over the\nopen modulator line", (2241, -60), (2380, -440)); v.note("supply and ground pillars,\ndecoupling capacitors", [(3641, -182), (3751, -182)], (3560, -440))
    for b, t in ((A, "A"), (B, "B"), (G, "C")): v.zoom(b, t)
    v.bar(500, x=4800, y=-420); v.legend(6, y=.0)
    y = 3.65; v = chip(s.view(l, .25, y, 12.5, A, "A  Input and the first head cells (ground mesh left out)"))
    v.note("signal input pillars", [(-100, 40), (-100, -40)], (-115, 0)); v.note("input line runs past every cell", (20, 28), (-15, 85)); v.note("CP: outputs", [(XC[0], 68), (XC[1], 68)], (180, 92)); v.note("CN: outputs", [(XC[0], -68), (XC[1], -68)], (180, -92)); v.note("4.2 pF supply decoupling", (275, 129), (90, 140)); v.note("ground", (165, -182), (90, -185)); v.note("VCAS supply", (275, -182), (345, -150))
    for i in range(4): v.text(XC[i], 0, "%d" % (i+1), fontsize=10, fontweight="bold")
    v.zoom(B, "B"); v.bar(100, x=-55, y=-175)
    y = 10.05; k = 12.2/(B[2]-B[0]+G[2]-G[0]); w = k*(B[2]-B[0]); v = cell(s.view(l, .25, y, w, B, "B  Head cell %d: two mirrored halves" % (hc+1)), l.cell("gaincell%d" % hc), (x0, 0)); lg = v.leg
    v.note("output pillar CP", (x0+4, 68), (x0+48, 76)); v.note("output pillar CN", (x0+4, -68), (x0+48, -72)); v.note("collector riser", (x0, 45), (x0-32, 50)); v.note("input line +", (x0-66, 28), (x0-55, 40)); v.note("input line −", (x0-66, -28), (x0-55, -40)); v.note("0.9 pF at the\ncascode base", (x0+38, 18), (x0+42, 45)); v.note("cross-coupling wire\nto the other rail", (x0-6.4, -40), (x0-42, -60)); v.zoom(Z, "D"); v.bar(20, x=x0+52, y=-88)
    v = cell(s.view(l, .55+w, y, 12.2-w, G, "C  CTLE station 2: senses the line and boosts it"), l.cell("ctle%d" % (NS+1)), (x1, 0))
    v.note("rail pillar CP", (x1+4, 68), (x1+45, 76)); v.note("rail pillar CN", (x1+4, -68), (x1+45, -72)); v.note("sensing wires, each from\nthe pillar of the other rail", [(x1-13, -45), (x1-20, 45)], (x1-60, 58)); v.note("transistor pairs", [(x1, 14), (x1, -14)], (x1+32, 38)); v.note("two current sources,\nset by pin IREFK", (x1-52, 0), (x1-62, -50)); v.bar(20, x=x1+50, y=-88)
    y = 17.35; v = cell(s.view(l, .25, y, 7.0, Z, "D  Upper half of the head cell: transistors"), l.cell("gaincell%d" % hc), (x0, 0))
    v.note("cascode transistor:\n%d emitters, 5 µm long" % n2, (x0+2, 16.4), (x0+18, 23.3)); v.note("input transistor:\n%d emitters, 0.9 µm" % n1, (x0-4.6, 8.0), (x0-17, 17.5)); v.note("emitter resistor\nto ground, %.0f Ω" % q["RE"], (x0-3, 2.1), (x0-17, 1.6)); v.note("peaking\nresistor", (x0+16.5, 4.9), (x0+16.5, .9)); v.note("peaking\ncapacitor", (x0+30, 5.2), (x0+30, 1.4)); v.note("cascode base\ncapacitor", (x0+27, 18), (x0+27, 13.6)); v.bar(5, x=x0-23, y=23.6)
    s.key(7.6, y, lg, "Layers in B, C and D (Metal1 and Metal4 left out)", 2); s.save("docs/layout_eic.png")


# ================================================================ lithium tantalate chip
def lt():
    R = H+"/../ltoi/"; l = db.Layout(); l.read(R+"out/pic.gds"); Q = json.load(open(R+"out/pic.json")); E = json.load(open(R+"driver/layout/out/eic.json")); D = json.load(open(R+"design.json")); XC, xe, bx, eb, br = E["XC"], Q["xe"], tuple(Q["box"]), E["box"], Q["bridges"]
    GD, SL, M1, M2, CU, RES = "#134f8f", "#a9cdec", "#7fb77e", "#efc25a", "#b4541f", "#7a4a9e"; s = Sheet(13, 15.75)
    def base(v): v.fill((20, 0), M1, "Metal1", 2, .75); v.fill((22, 0), M2, "Metal2", 3, .7, ec="#a87d1c"); v.fill((3, 10), SL, "tantalate slab", 4, .8); v.fill((2, 10), GD, "tantalate light guide", 5, lw=.8); v.fill((23, 0), RES, "resistor / heater", 6, lw=.8); v.fill((100, 0), CU, "copper pillar", 8); v.ax.add_patch(Rectangle((eb[0], -eb[3]), eb[2]-eb[0], eb[3]-eb[1], fc="none", ec="#2a78d6", lw=1.3, ls=(0, (5, 3)), zorder=20)); return v
    A, B, C_, F_ = (-800, -430, 800, 430), (600, -160, 960, 160), (br[12]-36, -84, br[12]+36, -42), (15850, -210, 17607, 390); pd = (20, 900, 20, 900)
    v = base(s.view(l, .25, .45, 12.5, bx, "Tantalate photonic chip, %.1f × %.2f mm, true proportions" % ((bx[2]-bx[0])/1e3, (bx[3]-bx[1])/1e3), pd))
    v.note("light in", (-700, 0), (-300, 1150)); v.note("driver chip outline (flipped on top)", (3200, 293), (3200, 1150)); v.note("electrode, %.1f mm, no undercut" % Q["electrode_mm"], (10500, 84), (10500, 1150)); v.note("far-end terminations", (16100, 75), (14900, 1150)); v.note("light out", (17500, 80), (17200, 1150)); v.note("signal pads", (-500, -100), (-200, -1150)); v.note("8 head cells", [(XC[0], -68), (XC[7], -68)], (1500, -1150)); v.note("4 CTLE stations", [(x, -68) for x in XC[8:]], (4700, -1150)); v.note("ground, %d bridges over the rails" % len(br), (12000, -250), (11500, -1150)); v.bar(2000, "2 mm", x=14500, y=-1200)
    v.zoom(A, "A"); v.zoom(F_, "D"); v.zoom(B, "B"); lg = v.leg+[Patch(fc="none", ec="#2a78d6", ls=(0, (3, 2)), lw=1.3, label="driver chip outline")]; v.legend(7, y=.0)
    y = 3.45; v = base(s.view(l, .25, y, 7.35, A, "A  Light and signal input, first head cells")); v.note("light guide", (-600, 0), (-640, 90)); v.note("1 × 2\nsplitter", (-350, 16), (-330, 260)); v.note("signal pads", [(-510, 50), (-510, -50)], (-690, -110)); v.note("head-end\ntermination\n%.0f Ω" % D["Rh"], (25, -65), (-130, -260)); v.note("head cell pillars\non the rail", [(XC[0], 68), (XC[1], 68)], (185, 235)); v.note("centre ground", (400, 0), (400, -30)); v.note("arm 1", (550, 84), (540, 135)); v.note("arm 2", (550, -52), (560, -105)); v.note("driver chip edge", (-215, 200), (-200, 350)); v.bar(200, x=560, y=-415)
    v = base(s.view(l, 7.95, y, 4.8, B, "B  Head cells 4 and 5")); v.note("copper pillar on the rail", (XC[3], 68), (760, 60)); v.note("light in the gap next to the rail", (800, 84.25), (800, 108)); v.text(780, 0, "centre ground (0 V)"); v.note("collector supply lead", (673, -100), (790, -125)); v.note("outer ground", (900, 125), (900, 143)); v.bar(50, x=895, y=-152)
    y = 8.3; v = base(s.view(l, .25, y, 6.2, C_, "C  One arm at a ground bridge")); xb = br[12]
    v.note("light guide, 2.5 µm", (xb-20, -51.75), (xb-20, -46.3)); v.text(xb-25, -68, "rail, driven\nby the chip"); v.text(xb+22, -44.4, "centre ground"); v.ax.annotate("", (xb+22, -54.5), (xb+22, -49.0), arrowprops=dict(arrowstyle="<->", color="white", lw=1.4, shrinkA=0, shrinkB=0), zorder=75); v.text(xb+22, -58, "%.1f µm gap: the field acts here" % Q["g"]); v.note("Metal2 bridge joins\nthe grounds", (xb, -75), (xb+24, -78)); v.note("rail passes below\non Metal1", (xb+5, -60), (xb+24, -67)); v.bar(10, x=xb-34, y=-82)
    s.key(6.85, y, lg, "Layers"); s.f.text(6.85/13, 1-(y+2.55)/s.H_, "How it works", fontsize=11, fontweight="bold", va="top"); s.f.text(6.85/13, 1-(y+2.82)/s.H_, "Each arm runs in the narrow gap on the same side of its own rail. The rails\ncarry opposite signals, so the light in the two arms is pushed in opposite\ndirections. The 3.3 V dc on both rails acts on both arms equally and cancels.", fontsize=9.5, va="top", linespacing=1.35)
    y = 12.4; v = base(s.view(l, .25, y, 9.2, F_, "D  Far end: terminations, heaters, combiner and output"))
    v.note("termination\n%.0f Ω per rail" % D["Rt"], [(16105, 67), (16105, -69)], (16245, -5)); v.note("phase heater on each arm", [(16580, 84), (16580, -52)], (16580, 16)); v.note("2 × 2 combiner", (17120, 16), (17120, 110)); v.note("output", (17480, 80), (17480, 135)); v.note("monitor output", (17480, -47), (17480, -100)); v.bar(200, x=17370, y=-190); s.save("ltoi/docs/layout.png")


if __name__ == "__main__": [dict(pic=pic, eic=eic, lt=lt)[k]() for k in (sys.argv[1:] or ["pic", "eic", "lt"])]
