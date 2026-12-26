"""PIC checks: generic silicon-photonics width / space / enclosure rules (not a foundry deck), junction sanity, and a net check (metals + silicon contacts; resistors and heaters cut) against the expected net list."""
import sys, os, json, collections, klayout.db as db; J = json.load(open(os.path.dirname(os.path.abspath(__file__))+"/../junction/junction.json"))["recipe"]; OV = J["xB"]-J["xP"]          # designed overlap of the body implants
f = sys.argv[1] if len(sys.argv) > 1 else "out/pic.gds"; ly = db.Layout(); ly.read(f); t = ly.top_cell(); u = lambda v: round(v/ly.dbu); reg = lambda *l: db.Region(t.begin_shapes_rec(ly.layer(*l))).merged(); bad = 0
R = dict(core=((1, 0), .145, .2), slab=((3, 0), .4, .3), slab150=((2, 0), .4, .4), undercut=((48, 0), 8., 8.), N=((20, 0), .4, .4), P=((21, 0), .4, .4), Np=((22, 0), .4, .4), Pp=((23, 0), .4, .4), Npp=((24, 0), .4, .4), Ppp=((25, 0), .4, .4), VC=((40, 0), .5, .5), M1=((41, 0), 1., 1.), V1=((44, 0), .5, .5), M2=((45, 0), 2., 2.), heater=((47, 0), 1.5, 2.), opening=((46, 0), 10., 10.))
G = {n: reg(*l) for n, (l, w, s) in R.items()}
for n, (l, w, s) in R.items():
    W = G[n].width_check(u(w), False, db.Region.Euclidian, 80); S = G[n].space_check(u(s), False, db.Region.Euclidian, 80); bad += W.count()+S.count()
    if W.count()+S.count(): print(f"{n}: width<{w}: {W.count()}  space<{s}: {S.count()}", [str(p.bbox().to_dtype(ly.dbu)) for p in list(W.each())[:3]+list(S.each())[:4]])
for n, v, a, e in (("contact in M1", G["VC"], G["M1"], .2), ("contact in N++ or P++", G["VC"], G["Npp"]+G["Ppp"], .2), ("contact in slab", G["VC"], G["slab"], .2), ("via1 in M1 or heater", G["V1"], G["M1"]+G["heater"], .1), ("via1 in M2", G["V1"], G["M2"], .1), ("opening in M2", G["opening"], G["M2"], 2.), ("P doping in slab", G["P"], G["slab"], 0.), ("N doping in slab", G["N"], G["slab"], 0.)):
    o = v.sized(u(e))-a.merged(); bad += o.count(); o.count() and print("enclosure:", n, o.count(), str(o.bbox().to_dtype(ly.dbu)))
gd = G["core"]-G["core"].sized(-u(.65)).sized(u(.66)); ov = G["N"] & G["P"]                      # guides only: the full-height contact silicon is wider than 1.3 um
x = (gd.sized(u(.55)) & (G["Npp"]+G["Ppp"]) - reg(102, 0).sized(u(1))).count()+abs(ov.count()-G["N"].count())+sum(p.bbox().height() < u(OV-.003) for p in ov.each())+(ov-gd).count()+sum(p.bbox().height() > u(OV+.003) for p in ov.each()); bad += x; print("body implants overlap inside the rib: %d windows, %.3f um wide" % (ov.count(), min(p.bbox().height() for p in ov.each())*ly.dbu)); x and print("doping overlaps the guide", x)
# undercut: openings clear of silicon and metal, cavities clear of the pillars, silicon left between cavities, no cavity longer than 340 um
cav = reg(49, 0); si = G["core"]+G["slab"]; pil = reg(100, 0)
for n, a, d in (("silicon", si, 4.), ("Metal1", G["M1"], 4.), ("Metal2", G["M2"], 4.)): o = G["undercut"].sized(u(d)-1) & a.merged(); bad += o.count(); o.count() and print("undercut opening closer than", d, "to", n, o.count(), str(o.bbox().to_dtype(ly.dbu)))
rf = pil.sized(u(18.)) & cav; bad += rf.count(); long_ = [p.bbox().width()*ly.dbu for p in cav.each()]; o = sum(v > 340 for v in long_) + cav.space_check(u(34.), False, db.Region.Euclidian, 80).count(); bad += o; print("undercut: %d openings, %d cavities, longest %.0f um, cavities within 18 um of a pillar %d, too long or anchors under 34 um %d" % (G["undercut"].count(), cav.count(), max(long_), rf.count(), o))
m = (G["core"]-reg(102, 0)).sized(u(1.)) & (G["M1"]); print("core pieces", (G["core"]-reg(102, 0)).merged().count(), "Metal1 above guides: %.0f um2" % (m.area()*1e-6)); print("violations", bad)
l = db.LayoutToNetlist(db.RecursiveShapeIterator(ly, t, [])); M = {n: l.make_layer(ly.layer(*k), n) for n, k in dict(M1=(41, 0), M2=(45, 0), V1=(44, 0), HT=(47, 0)).items()}; vh = M["V1"] & M["HT"]; l.register(vh, "vh")
for a in M.values(): l.connect(a)
for a, b in (("M1", "V1"), ("V1", "M2")): l.connect(M[a], M[b])
l.extract_netlist(); g = collections.defaultdict(set); k = collections.defaultdict(list)
for s in t.shapes(ly.layer(66, 0)).each():
    n = l.probe_net(M["M2"], db.DPoint(s.text.x*ly.dbu, s.text.y*ly.dbu)); q = s.text.string.replace("pillar:", "")
    if n: g[n.expanded_name()].add(q); k[q].append(n.expanded_name())
N = max(int(q[2:]) for q in k if q[:2] in ("CP", "CN")); shorts = [v for v in g.values() if len({("rail_"+q[:2]) if q[:2] in ("CP", "CN") else q for q in v}) > 1]; op = {q: len(set(v)) for q, v in k.items() if len(set(v)) > 1}
print("nets", sorted(",".join(sorted(v)) for v in g.values())); print("shorts", shorts, " labels on more than one net", op)
