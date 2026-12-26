"""Junction tables of the link model from the mask recipe in junction.json: phase, capacitance, series resistance and calculated loss against voltage and dose. family.py [write]
Without an argument the result is only compared with the stored table. "loss" is set to the assumed 5.5 dB/cm; the calculated loss goes to "loss_solver"."""
import sys, json, os; A = sys.argv[1:]; sys.argv = sys.argv[:1]; F = os.path.dirname(os.path.abspath(__file__))+"/junction.json"; J = json.load(open(F)); v = J["recipe"]; os.environ["W"], os.environ["HS"] = str(v["W"]), str(v["hs"])
from optj2 import *; from concurrent.futures import ThreadPoolExecutor
V = np.array(J["fam"][0]["V"]); LOSS = 5.5
def one(s):
    R = evaluate(geo2(v), imp2(v, s), Vs=V); q = np.minimum(1, R["Cy"]/R["C"]); q[0] = q[1]; dn = np.diff(R["neff"])*(q[1:]+q[:-1])/2          # only charge that follows a 30 GHz signal counts
    return dict(s=s, V=V.tolist(), phi=(2*np.pi/LAM*1e3*KN*np.r_[0, np.cumsum(dn)]).tolist(), C=R["Cy"].tolist(), Rs=(KR*R["Rs"]).tolist(), loss=[LOSS]*len(V), loss_solver=(KA*R["loss"]).tolist())
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: N = list(ex.map(one, [q["s"] for q in J["fam"]]))
    for a, b in zip(J["fam"], N): print("dose x%.2f" % a["s"], " ".join("%s %.2g%%" % (k, 100*np.max(abs(np.array(a[k])-b[k])/np.maximum(np.abs(a[k]), 1e-9)[()])) for k in ("phi", "C", "Rs", "loss", "loss_solver") if k in a), " (largest difference from the stored table)")
    if A == ["write"]: J["fam"] = N; json.dump(J, open(F, "w"), indent=1)
