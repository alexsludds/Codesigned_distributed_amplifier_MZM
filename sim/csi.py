"""re-check of design files with the present line model: csi.py D.json ..."""
import sys, json; from concurrent.futures import ThreadPoolExecutor; F_ = sys.argv[1:]; sys.argv = sys.argv[:1]; from deck import *
def one(f):
    D = json.load(open(f)); D.update({k: v for k, v in dict(Rbs=4., Rbk=20.).items() if k not in D}); D["Rz"] = max(20., D["Rz"]); m = score(tran(D, dt=.4e-12)["P"]); fr, e, s, _, _ = ac(D, fmax=80e9, n=80); g = 20*np.log10(abs(e/e[0])); return "%s TD %.2f OMA %.2f ER %.2f OMA-TD %.2f S11 %.1f, 53 GHz %.1f" % (f, m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"], 20*np.log10(abs(s[fr < 53.5e9]).max()), g[52])
with ThreadPoolExecutor(4) as ex: [print(x, flush=True) for x in ex.map(one, F_)]
