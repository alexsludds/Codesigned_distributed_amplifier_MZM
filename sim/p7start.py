"""starting point of the version 5 re-tune: v4 values, new junction, crossed capacitors at the pillar pad; quick scan of tap and dose"""
import json, sys; from tapscan0 import tran, o3, loss
D = json.load(open("../results/P6s.json")); D["dk"]["RXF"] = 9.; b, js, sc = map(float, sys.argv[1:4]); D["js"] = js; D["F2"] = .90; D["c"][1] = b; r = o3(tran(D, dt=.4e-12, scale=sc)["P"]); print(b, js, sc, "sum %.3f TDECQ %.2f OMA %.2f ER %.1f loss %.2f" % (r["oma_dB"]-r["tdecq"], r["tdecq"], r["oma_dB"], r["er"], loss(D)), flush=True)
if b == -.21 and js == 1.1: json.dump(D, open("../results/P7s.json", "w"), indent=1)
