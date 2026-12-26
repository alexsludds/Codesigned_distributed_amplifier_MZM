"""new packaging + two-sided cascode-base capacitor: base damping needed in the stress case, and the cost"""
from stab import *; D = json.load(open("../results/D_uf3.json")); D.update(Rz=20., Rbk=20., cst=M.CST, chk=1, Vc=3.25, VTT=3.3); D = calib(D)[0]; json.dump(D, open("../results/D_va0.json", "w"), indent=1)
ST = dict(FAST, Rcb=1.1, Lcb=4.5e-12, Lcbk=8e-12, Rcbk=2., Lgnd=5e-12); J = [(r, m) for r in (.01, 2., 4., 7.) for m in ("dm", "cm", "score")]
def one(j):
    r, m = j; E = {**D, "Rbs": r}
    try:
        if m == "score": q = score(tran(E, dt=.4e-12)["P"]); f, e, s, _, _ = ac(E, fmax=80e9, n=80); return "TD %.2f OMA %.2f ER %.1f, OMA-TD %.2f S11 %.1f 53G %.1f" % (q["TD"], q["OMA"], q["ER"], q["OMA"]-q["TD"], 20*np.log10(abs(s[f < 53.5e9]).max()), 20*np.log10(abs(e[52]/e[0])))
        q, f, v = kick(E, m, 1.8e-9, **ST); return "stress "+m+" "+" ".join("%.3g" % (1e3*x) for x in q)+" %.0f GHz %s" % (f, v)
    except Exception as e: return m+" "+str(e)[-90:]
with ThreadPoolExecutor(5) as ex:
    for j, r in zip(J, ex.map(one, J)): print("Rbs", j[0], r, flush=True)
