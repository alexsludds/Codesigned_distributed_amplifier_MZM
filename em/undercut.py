"""Electrode over an undercut substrate -> data/picuc_line.json. Half width of the cavity 120 um, 45 um deep, 2 um BOX kept"""
from pic2d import *
o = []
for w in (8, 12, 16, 22, 30, 42, 56): q = line(w, eic=False, uc=120.); o.append(q); b = line(w, eic=False); print("w %2d  L %.3f nH/mm  C0 %.1f -> %.1f  stub top %.1f -> %.1f  stem %.1f -> %.1f fF/mm" % (w, q["L"]*1e6, b["C0"]*1e12, q["C0"]*1e12, b["Ctop"]*1e12, q["Ctop"]*1e12, b["Cstem"]*1e12, q["Cstem"]*1e12))
json.dump(o, open(H+"/../data/picuc_line.json", "w"), indent=1)
for uc in (30, 60, 90, 160): q = solve([(68-15, 68+15, *M2)], BUS, eic=False, uc=uc); print("w 30, cavity half width", uc, "C0 %.1f" % (q*1e12))
