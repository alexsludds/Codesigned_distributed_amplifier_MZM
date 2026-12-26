"""Electrode over the cavity that the drawn openings really give (isotropic front, 40 um reach) against the rectangular cavity used in the link model"""
from pic2d import *
R = json.load(open(H+"/../data/picuc_line.json")); B = json.load(open(H+"/../data/picbare_line.json"))
for q, b in zip(R, B):
    w = q["w"]; a = 68+w/2+4.5; r = line(w, eic=False, holes=[(24., 40.), (a, a+12.)]); print("w %2d  C0 silicon %.1f, rectangle %.1f, drawn %.1f | stub top %.1f %.1f %.1f | share of the saving kept %.2f" % (w, b["C0"]*1e12, q["C0"]*1e12, r["C0"]*1e12, b["Ctop"]*1e12, q["Ctop"]*1e12, r["Ctop"]*1e12, (b["C0"]-r["C0"])/(b["C0"]-q["C0"])))
