"""As-drawn verification of the head + CTLE design. final.py taps | nominal | corners | boost | official"""
import sys, json, os, numpy as np; from concurrent.futures import ThreadPoolExecutor; from deck import *
L_ = H+"/../layout/"
def asbuilt():
    D = json.load(open(L_+"design.json")); E = json.load(open(L_+"out/eic.json")); P = json.load(open(L_+"out/pic.json")); d = E["drawn"]; m = np.array(D["nx1"])/6; NS = D["NS"]
    D["REl"] = [q["RE"]*a if q["RE"] else 1e6 for q, a in zip(d, m)]; D["Rz"] = float(np.mean([q["RZ"]*a for q, a in zip(d[:NS], m)])); D["Cz"] = [q["CZ"]/a for q, a in zip(d, m)]; D["RT"] = [(q["RT"] or D["RT"][k])/(1 if k < NS else 2) for k, q in enumerate(d)]; D["Rti"] = E["Rti"]; D["Cc"] = d[NS]["CC"]; D["Rbs"] = float(np.mean([q["RBS"]*a for q, a in zip(d[:NS], m)]))
    S = segs({**D, "F2": 1.}); D["F2"] = P["active_mm"]*1e3/sum(q[0]*q[2] for q in S); D["uc"] = P.get("uc", D.get("uc", 0.)); D["Lroute"] = round(sum(M.PASSIVE.values()), 2)          # routing, two 3 dB couplers, transitions (docs/loss_proposal.md); fibre couplers M.FIBRE each on top
    if os.path.exists(H+"/../results/tx.json"): D.update(json.load(open(H+"/../results/tx.json")))
    return D
CORN = dict(typ={}, cold=dict(T=0), hot=dict(T=100), hbt_bcs=dict(corner="bcs"), hbt_wcs=dict(corner="wcs"), R_hi=dict(k_r=1.1), R_lo=dict(k_r=.9), C_hi=dict(k_c=1.1), C_lo=dict(k_c=.9), V_hi=dict(VCAS=2.35*1.05, VBB=1.68, dV=.2), V_lo=dict(VCAS=2.35*.95, VBB=1.52, dV=-.2), slow=dict(corner="wcs", T=100, k_r=1.1, k_c=1.1, VCAS=2.35*.95, VBB=1.52), fast=dict(corner="bcs", T=0, k_r=.9, k_c=.9, VCAS=2.35*1.05, VBB=1.68), Cj_hi=dict(k_cj=1.1, k_cp=1.05), Cj_lo=dict(k_cj=.9, k_cp=.95), L_hi=dict(k_lp=1.05), pillar=dict(LPIL=12e-12, CPADE=6e-15, CPADP=4e-15))
def meas(D, k, P=False):
    N = D["N"]; r = tran(D, dt=.4e-12, probes=[f"v(c{s}{i})" for i in range(N) for s in "pn"]+[f"v(m{s}{i})" for i in range(N) for s in "pn"], **k); m = score(r["P"]); i = r["t"] > 300e-12; c, v = r["x"][i, :2*N], r["x"][i, 2*N:]; q = dc(D, **k); f, e, s, _, _ = ac(D, fmax=100e9, n=100, **k); g = 20*np.log10(abs(e/e[0]))
    m.update(vce2=(c-v).max(), vmin=c.min(), vmax=c.max(), jmin=r["vj"][0]-D["Va"], jmax=r["vj"][1]-D["Va"], S11=20*np.log10(abs(s[f <= 53.5e9]).max()), g53=g[52], g70=g[69], rip=np.ptp(g[4:53]), PW=(D["VTT"]+k.get("dV", 0))*q["itt"]+k.get("VCAS", 2.35)*q["icas"]+1.6*q["ibb"]); m = {a: float(b) for a, b in m.items()}; return (m, r["P"], f, e, s) if P else m
fmt = lambda m: "TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f | S11 %.1f, 53 GHz %.1f dB, 70 GHz %.1f, ripple 5-53 %.1f | VCE2 %.2f Vc %.2f..%.2f Vj %.2f..%.2f V, %.0f mW" % (m["TD"], m["OMA"], m["ER"], m["OMA"]-m["TD"], m["S11"], m["g53"], m["g70"], m["rip"], m["vce2"], m["vmin"], m["vmax"], m["jmin"], m["jmax"], m["PW"]*1e3)
def sweep(D, V, out):
    R = {}
    with ThreadPoolExecutor(int(os.environ.get("NP", 3))) as ex:
        for n, m in zip(V, ex.map(lambda k: meas(D, k), V.values())): print("%-9s" % n, fmt(m), flush=True); R[n] = m
    json.dump(R, open(H+f"/../results/{out}.json", "w"), indent=1)
if __name__ == "__main__":
    w = sys.argv[1]; D = asbuilt()
    if w == "taps":                                      # transmitter taps and optical bias only: nothing drawn changes
        s = {}; best = None; g = np.random.default_rng(2); c0 = np.array(D["c"]+[D["off"]]); sg = np.array([.012, .035, .012, .006, 1.2]); X = [c0]+[c0+sg*g.normal(size=5)*(1.3 if i % 2 else .7)+np.array([0, .04*(i % 3), 0, 0, 0]) for i in range(int(sys.argv[2]))]
        for rnd in range(2):
            with ThreadPoolExecutor(7) as ex: R = list(ex.map(lambda x: score(tran({**D, "c": list(x[:4]), "off": float(np.clip(x[4], 0, 9))}, dt=.4e-12)["P"]), X))
            C = [1.5*m["TD"]-m["OMA"]+3*max(0, 3.7-m["ER"]) for m in R]; i = int(np.argmin(C)); print(rnd, {k: round(float(v), 2) for k, v in R[i].items()}, X[i].round(3), flush=True); json.dump(dict(c=[float(v) for v in X[i][:4]], off=float(np.clip(X[i][4], 0, 9))), open(H+"/../results/tx.json", "w")); X = [X[i]]+[X[i]+sg*.5*g.normal(size=5) for _ in range(13)]
    if w == "nominal": m, P, f, e, s = meas(D, {}, True); print({k: D[k] for k in ("Rz", "Cc", "F2", "Lroute", "VTT", "Va", "off", "c")}, "junction + arm loss %.2f dB" % loss(D)); print(fmt(m)); np.savez(H+"/../results/nominal.npz", P=P, f=f, eo=e, s11=s); m["loss"] = loss(D); m["Lroute"] = D["Lroute"]; json.dump(m, open(H+"/../results/nominal.json", "w"), indent=1)
    if w == "corners": sweep(D, CORN, "corners")
    if w == "boost": sweep(D, {f"bias x{b}": dict(boost=b) for b in (.02, .5, 1., 1.3)}, "boost")
    if w == "official":
        import tdecq; P = np.load(H+"/../results/nominal.npz")["P"]; z = np.fft.irfft(np.fft.rfft(P)*np.conj(1)*tdecq.rx(rx.FR, rx.BAUD), rx.N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*rx.LC, rx.N))); t = np.arange(rx.N+1)/rx.OS; zz = np.r_[z, z[0]]; S = np.arange(len(rx.LV)); smp = lambda d: np.interp((S+d+i0/rx.OS) % len(rx.LV), t, zz); r = tdecq.tdecq(smp, rx.LV, rx.K0, np.linspace(-.3, .3, 7), "dj"); print("independent 802.3dj-draft TDECQ: %.2f dB, OMA %.2f dB, ER %.2f dB" % (r["tdecq"], r["oma_dB"], r["er"]))
