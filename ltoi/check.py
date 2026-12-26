"""Layout checks of the tantalate PIC: landing pads against the EIC, net connectivity (shorts and opens), widths and spaces, metal against light.
check.py EIC.json OUTDIR [EIC.gds] [-v]"""
import sys, json, collections, klayout.db as db
V = "-v" in sys.argv; A = [a for a in sys.argv[1:] if a != "-v"]; E, OUT = json.load(open(A[0])), A[1]
l = db.Layout(); l.read(OUT+"/pic.gds"); t = l.top_cell(); bad = 0; SHOW = []
PJ = (False, db.Metrics.Projection, 80)          # facing edges only; tapers and octagons have harmless oblique corners
def R(*q): return db.Region(t.begin_shapes_rec(l.layer(*q))).merged()
def rep(n, k, x=""):
    global bad; bad += bool(k); print("%-58s %s %s" % (n, "FAIL %s" % k if k else "ok", x))
def reg(n, r): rep(n, round(r.area()*1e-6, 3)); SHOW.append((n, [p.bbox().to_dtype(.001) for p in r.merged().each()]))
def edge(n, e, x=""): rep(n, e.count(), x); SHOW.append((n, [p.bbox().to_dtype(.001) for p in e.each()]))
M1, M2, V2, V3, HR, RES = R(20, 0), R(22, 0), R(40, 0), R(41, 0), R(23, 0), R(102, 0); RI, SL, UB, CH = R(2, 10), R(3, 10), R(100, 0), R(6, 0)
KIT = db.Region()
for i in t.each_inst(): KIT.insert(db.Box(i.bbox()))
if len(A) > 2:          # pillars of the real EIC layout, mirrored
    e = db.Layout(); e.read(A[2]); cu = db.Region(e.top_cell().begin_shapes_rec(e.layer(9, 35))).merged().transformed(db.Trans(db.Trans.M0))
    rep("EIC pillars against landing sites", abs(cu.count()-UB.count()) or (cu ^ UB).sized(-100).area(), "%d and %d" % (cu.count(), UB.count()))
reg("landing sites on Metal2, 2.9 um margin", UB.sized(2900)-M2)
# connectivity: Metal1, vias, Metal2; the resistor bodies are cut out of the high-resistivity layer
n = db.LayoutToNetlist(db.RecursiveShapeIterator(l, t, [])); HC = HR-RES
for k, r in (("M1", M1), ("M2", M2), ("V2", V2), ("V3", V3), ("HR", HC)): n.register(r, k); n.connect(r)
for a, b in ((M1, V2), (V2, M2), (M2, V3), (V3, HC)): n.connect(a, b)
n.extract_netlist(); lab, names = collections.defaultdict(set), collections.defaultdict(set)
for q in json.load(open(OUT+"/pic.json"))["pads"]+[[a, x, -y] for a, x, y in E["pillars"]]:
    a = q[0]; a = "CP" if a[:2] == "CP" else "CN" if a[:2] == "CN" else "GND" if a == "VA" else a; net = n.probe_net(M2, db.DPoint(q[1], q[2])); k = net.cluster_id if net else None; lab[k].add(a); names[a].add(k)
rep("pads and pillars without metal", len(lab.get(None, [])), sorted(lab.get(None, []))); sh = [sorted(v) for v in lab.values() if len(v) > 1]; rep("shorts between nets", len(sh), sh)
op = {a: len(v) for a, v in names.items() if len(v) > 1}; rep("rails, ground and inputs are one net each", sum(op.get(a, 1) > 1 for a in ("CP", "CN", "GND", "INP", "INN")), "supplies wired off chip, separate pads per net: %s" % op)
got = []
for r in RES.each():
    e = [n.probe_net(HC, p.bbox().to_dtype(.001).center()) for p in HC.interacting(db.Region(r).sized(50)).each()]; got.append(tuple(sorted("/".join(sorted(lab.get(q.cluster_id, ["floating"]))) if q else "none" for q in e)))
fl = 0
for r, nm in ((M1, "M1"), (M2, "M2")):
    for p in r.each():
        c = db.Region(p).sized(-1500).decompose_trapezoids_to_region(); q = max(c.each(), key=lambda v: v.area()).bbox().center(); k = n.probe_net(r, db.DPoint(q.x*.001, q.y*.001)); fl += not (k and lab.get(k.cluster_id))
rep("floating metal, besides the two alignment crosses", fl-2, fl)
want = sorted([("CN", "VTT")]*2+[("CP", "VTT")]*2+[("HA+", "HA-"), ("HB+", "HB-")]); rep("resistors end on the right nets", sorted(got) != want, sorted(got))
reg("Metal1 at least 1.2 um from the light", M1 & RI.sized(1200))
edge("Metal1 width 4 um", M1.width_check(3990, *PJ)); edge("Metal1 space 4 um", M1.space_check(3990, *PJ)); edge("Metal2 width 4 um", M2.width_check(3990, *PJ)); edge("Metal2 space 4 um", M2.space_check(3990, *PJ))
reg("Metal1-Metal2 vias enclosed by 2.4 um", V2.sized(2400)-(M1 & M2)); reg("Metal2-resistor vias enclosed by 2.4 um", V3.sized(2400)-(M2 & HR)); edge("vias 4 um wide", V2.width_check(3990, *PJ)); edge("vias 4 um apart", V2.space_check(3990, *PJ))
reg("light guides inside the slab", RI-SL); edge("light guide width .34 um (outside the kit cells)", (RI-KIT).width_check(340, *PJ)); edge("slab space 1 um", (SL-KIT).space_check(1000, *PJ, 50)); rep("light path in one piece", RI.count() != 1, RI.count())
reg("metal 20 um inside the chip", (M1+M2+HR)-CH.sized(-20000)); print("failures: %d" % bad)
if V:
    for n_, b in SHOW:
        for q in b[:12]: print("  ", n_, q)
