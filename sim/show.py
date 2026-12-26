import json, sys, numpy as np, model as M
for t in sys.argv[1:]:
    q = json.load(open(f"../results/ck_{t}.json")); p = q["p"]; r = M.metrics(p, True); m = np.array(p["ml"]); m = m/m.sum()*8; x = np.r_[0, np.cumsum(p["pl"])]+p["exh"]*100
    print(f"\n{t} cost {q['cost']:.3f}", {k: round(float(r[k]), 2) for k in ("TD", "OMA", "ER", "S11", "BW", "loss", "VTT", "L")}, "OMA-TD %.2f" % (r["OMA"]-r["TD"]))
    print(" cell x um    ", x.round().astype(int), " junction", round(p["xj"]), "..", round(r["L"])); print(" cell mA      ", (m*12.5).round(1)); print(" RE ohm (unit)", np.round(p["REl"]), " Cz fF", np.round(np.array(p["Czl"])*1e15)); print(" input extra um", np.round(p["lxl"]), " rails", np.round(p["wk"])); print(" ", {k: round(v, 3) for k, v in p.items() if k in ("NJ", "Rh", "Rt", "Va", "mx", "wi0", "wi1", "Rz", "Ltail", "off")})
