"""independent TDECQ and total link metric of several designs, each as optimised: cand.py TAG..."""
import sys; T = sys.argv[1:]; sys.argv = sys.argv[:1]; from tapscan0 import *
def f(n):
    D = json.load(open(f"../results/{n}.json")); D.setdefault("Rbs", 4.); r = tran(D, dt=.4e-12)["P"]; q = o3(r); m = score(r); _, e, s, _, _ = ac(D, fmax=60e9, n=60); return n, "independent TD %.2f OMA %.2f sum %.2f | dense TD %.2f | S11 %.1f | nx1 %s Itot %.0f mA" % (q["tdecq"], q["oma_dB"], q["oma_dB"]-q["tdecq"], m["TD"], 20*np.log10(abs(s[:54]).max()), D["nx1"], 1e3*sum(D["I"]))
with ThreadPoolExecutor(7) as ex:
    for r in ex.map(f, T): print(*r, flush=True)
