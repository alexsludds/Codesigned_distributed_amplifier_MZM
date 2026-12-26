import json; from off2 import *
for t in ("D_qn1", "D_n1"):
    C = json.load(open(f"../results/{t}.json")); q = o(tran(C, dt=.3e-12)["P"]); print(t, "no-CTLE control, 120 mA: TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (q["tdecq"], q["oma_dB"], q["er"], q["oma_dB"]-q["tdecq"]))
