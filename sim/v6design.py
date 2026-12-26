"""Design file of the first version 6 PIC (reference_v6_v5driver/), not of the current one: the version 5 driver chip untouched, PIC and transmitter values from the optimiser. v6design.py OPT.json OUT_design.json OUT_tx.json"""
import sys, json; V5 = "../reference_v5/"; d, p, t = json.load(open(V5+"design.json")), json.load(open(sys.argv[1])), json.load(open(V5+"tx.json"))
assert d["pitch"] == p["pitch"] and abs(d["CXF"]-p["CXF"]) < 1e-18, "driver chip differs"
r = lambda v, n: round(float(v), n)
d.update(wk=[r(w, 2) for w in p["wk"]], xj=r(p["xj"], 1), Ltail=r(p["Ltail"], 1), Rt=r(p["Rt"], 1), Rh=r(p["Rh"], 1), Lt=r(p["Lt"], 14), Va=r(p["Va"], 2), VBH=p["VBH"], js=p["js"], off=p["off"], c=p["c"], lut=p["lut"], F2=.92); t.update({k: p.get(k, t[k]) for k in t})
json.dump(d, open(sys.argv[2], "w"), indent=1); json.dump(t, open(sys.argv[3], "w"), indent=1); print({k: d[k] for k in ("wk", "xj", "Ltail", "Rt", "Rh", "Lt", "Va", "VBH", "js", "off", "c")})
