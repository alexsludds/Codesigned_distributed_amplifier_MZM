"""would tunable terminations help? as-drawn design, far-end (Rt), head-end (Rh) and input (Rti) termination scaled, nominal and with all resistors 10 % off -> results/termq.json"""
from tapscan0 import *
D = asbuilt(); V = {"as drawn": ({}, {})}
for k in ("Rt", "Rh"):
    for s in (.7, .85, 1.15, 1.35): V[f"{k} x{s}"] = ({k: D[k]*s}, {})
for kr in (1.1, .9): V[f"all R x{kr}"] = ({}, dict(k_r=kr)); V[f"all R x{kr}, Rt and Rh trimmed back"] = ({"Rt": D["Rt"]/kr, "Rh": D["Rh"]/kr}, dict(k_r=kr))
def go(v): d = {**D, **v[0]}; return o3(tran(d, dt=.4e-12, **v[1])["P"])
R = {}
with ThreadPoolExecutor(int(os.environ.get("NP", 4))) as ex:
    for n, q in zip(V, ex.map(go, V.values())): R[n] = [float(q[a]) for a in ("tdecq", "oma_dB", "er")]; print("%-36s OMA-TDECQ %.3f TDECQ %.2f OMA %.2f" % (n, R[n][1]-R[n][0], R[n][0], R[n][1]), flush=True)
json.dump(R, open("../results/termq.json", "w"), indent=1)
