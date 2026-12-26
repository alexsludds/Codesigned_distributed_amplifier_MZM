"""Print the main numbers of optimiser results: info.py TAG..."""
import json, sys
for t in sys.argv[1:]:
    p = json.load(open("../results/ck_%s.json" % t))["p"]; NS = p["NS"]; print(t, "lvp %.3f" % p.get("lvp", 0), "taps", [round(x, 3) for x in p["c"]], "off %.1f js %.2f gst %.0f Va %.2f Vc %.2f Rh %.0f Rt %.0f Rz %.0f" % (p["off"], p.get("js", 0), p["gst"], p["Va"], p["Vc"], p["Rh"], p["Rt"], p["Rz"]), "RE", [round(r) for r in p["REl"]], "stations", [round(x) for x in p["pl"][NS-1:]], round(p["Ltail"]), "head", [round(x) for x in p["pl"][:NS-1]], "w", [round(w) for w in p["wk"]], "m", [round(m, 2) for m in p["ml"]])
