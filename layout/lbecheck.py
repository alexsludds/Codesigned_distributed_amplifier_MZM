"""LBE rules that only the optional maximal deck has, on the filled EIC: 50 um to pads, 30 um to Activ, size, density"""
import klayout.db as db, os
ly = db.Layout(); ly.read(os.path.dirname(os.path.abspath(__file__))+"/out/eic_fill.gds"); t = ly.top_cell(); g = lambda l, d=0: db.Region(t.begin_shapes_rec(ly.layer(l, d))); L = g(157).merged(); bad = 0
for n, r, d in (("pads", g(9, 35)+g(9)+g(41, 35), 50), ("Activ", g(1)+g(1, 22), 30)): c = r.interacting(L.sized(int(d*1000)-1, 2)).count(); bad += c; print(n, "closer than %d um:" % d, c)
for p in L.each(): b = p.bbox().to_dtype(.001); ok = min(b.width(), b.height()) >= 100 and max(b.width(), b.height()) <= 1500 and b.area() <= 250000; bad += not ok; print("window %.0f x %.0f um, %.3f mm2 %s" % (b.width(), b.height(), b.area()/1e6, "ok" if ok else "BAD"))
print("violations", bad)
