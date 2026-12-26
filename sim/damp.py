"""head base resistance (per 6 fingers) against the stress case and the transmitter score"""
from stab import *; from final import asbuilt; D = asbuilt(); ST = dict(FAST, Rcb=2., Lcb=8e-12, Lgnd=5e-12); J = [(r, m) for r in (6., 8., 11.) for m in ("cm", "dm", "score")]
def one(j):
    r, m = j; E = {**D, "Rbs": r}
    if m == "score": q = score(tran(E, dt=.4e-12)["P"]); return "TD %.2f OMA %.2f, OMA-TD %.2f" % (q["TD"], q["OMA"], q["OMA"]-q["TD"])
    q = kick(E, m, **ST)[0]; return "stress "+m+" "+" ".join("%.3g" % (1e3*x) for x in q)+(" GROWS" if q[3] > 1.05*q[2] and q[3] > 1e-5 else " decays" if q[3] < .3*q[1] else " SUSTAINED")
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(J, ex.map(one, J)): print("Rbs", j[0], r, flush=True)
