from budget import *
G = 1/(1/D["Rt"]+1/D["Rh"]); I = sum(D["I"][:D["NS"]]); S_ = segs(D); mm = sum(q[0]*q[2] for q in S_)*1e-3; Vb = D["Vc"]-D["Va"]; fj = lambda u: np.interp(u, deck._vg, deck._ph)*D["NJ"]**.5*mm
dV = I/2*G; print("head current %.0f mA into %.1f ohm: fully steered +-%.2f V per side, collector floor %.2f V; static phase, 0-to-3: %.2f rad" % (I*1e3, G, dV, D["Vc"]-dV, 2*(fj(Vb+dV)-fj(max(Vb-dV, -.3)))))
V = {"as drawn": {}, "hybrid bond (pads 1/8, no pillar L)": dict(CPADE=1.3e-15, CPADP=.8e-15, CWO=2e-15, LPIL=2e-12, LRISE=6e-12), "electrode L x1.25, C0 x0.8 (undercut)": dict(k_lp=1.25, k_cp=.8), "both": dict(CPADE=1.3e-15, CPADP=.8e-15, CWO=2e-15, LPIL=2e-12, LRISE=6e-12, k_lp=1.25, k_cp=.8)}
def f(k):
    fr, e, s, _, _ = ac(D, fmax=80e9, n=80, **k); g = 20*np.log10(abs(e/e[0])); q = o3(tran({**D, "c": [D["c"][0], -.2, .02, 0.]}, dt=.4e-12, **k)["P"]); return g, q
with ThreadPoolExecutor(3) as ex:
    for n, (g, q) in zip(V, ex.map(f, V.values())): print("%-40s" % n, "TDECQ %.2f OMA %.2f OMA-TDECQ %.2f" % (q["tdecq"], q["oma_dB"], q["oma_dB"]-q["tdecq"]) if q else "solver did not converge", "E/O 26,40,53,60,70:", g[[25, 39, 52, 59, 69]].round(1))
