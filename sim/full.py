"""Continuous junction with rails narrowed at the stations, against the drawn design. full.py"""
from off2 import *
def show(V, nt=6):
    def f(n):
        E = {**D, **V[n]}; E["VTT"] = round(E["Vc"]+sum(E["I"])/2/(1/E["Rt"]+1/E["Rh"]), 2); fr, e, s, _, _ = ac(E, fmax=80e9, n=80); g = 20*np.log10(abs(e/e[0])); q = o(tran(E, dt=.4e-12)["P"]); return E, g, 20*np.log10(abs(s[fr < 53.5e9]).max()), q
    R = {}
    with ThreadPoolExecutor(nt) as ex:
        for n, (E, g, s, q) in zip(V, ex.map(f, V)): R[n] = q["oma_dB"]-q["tdecq"]; print("%-34s TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f loss %.2f S11 %.1f | E/O 13,26,33,40,46,53,60:" % (n, q["tdecq"], q["oma_dB"], q["er"], R[n], loss(E), s), g[[12, 25, 32, 39, 45, 52, 59]].round(1), "rip %.1f" % np.ptp(g[4:53]), flush=True)
    return R
if __name__ == "__main__":
    P = D["pitch"][:D["NS"]-1]; eq = P+[1113, 780, 780, 780]; F = dict(gst=0., F2=.92); nj = D["NJ"]
    show({"drawn (gaps)": {}, "full, no match": dict(F), "full, rails 8 um over 300": dict(F, wst=8., Lst=300.), "full, 8 um/300, doping x0.7": dict(F, wst=8., Lst=300., NJ=.7*nj), "full, 8 um/300, doping x0.55": dict(F, wst=8., Lst=300., NJ=.55*nj), "full, 8 um/450, doping x0.55": dict(F, wst=8., Lst=450., NJ=.55*nj), "full, 8/300, x0.55, equal": dict(F, wst=8., Lst=300., NJ=.55*nj, pitch=eq), "gaps, equal spacing": dict(pitch=eq)})
