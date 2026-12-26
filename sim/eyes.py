"""Eye diagrams at the driver output, the modulator output and inside the TDECQ reference receiver.
eyes.py run v6|v4|lt -> results/eyes_*.npz (transistor-level transient, 70 GHz SerDes; lt: tantalate PIC on the version 5 driver, v4: ltoi/v4)
eyes.py plot         -> docs/eye_driver.png, eye_modulator.png, eye_receiver.png (silicon, version 6), docs/eyes_all.png (silicon and tantalate, same driver)"""
import sys, os, json, numpy as np; A = sys.argv[:]; H = os.path.dirname(os.path.abspath(__file__)); sys.argv = A[:1]
R_ = H+"/../results"          # fixed before the imports below, which redefine H
if A[1] == "run":
    if A[2] == "lt": sys.path.insert(0, H+"/../ltoi"); import lt; D = lt.put(lt.base(), json.load(open(H+"/../ltoi/design.json")))
    if A[2] == "v4": sys.path.insert(0, H+"/../ltoi/v4/sim")
    from tapscan0 import *; D = D if A[2] == "lt" else asbuilt(); k = D["NS"]-1; r = tran(D, dt=.4e-12, probes=[f"v(rp{k})", f"v(rn{k})"]); g = np.arange(rx.N)*rx.TS/rx.OS+10e-12+56*rx.TS          # driver output = voltage between the two rails at the last pillar pair of the head
    q = o3(r["P"]); print(A[2], "TDECQ %.2f OMA %.2f sum %.2f ER %.1f" % (q["tdecq"], q["oma_dB"], q["oma_dB"]-q["tdecq"], q["er"]), "SerDes %.0f GHz" % (rx.FTX/1e9), rx.__file__)
    np.savez(R_+f"/eyes_{A[2]}.npz", P=r["P"], V=np.interp(g, r["t"], r["x"][:, 0]-r["x"][:, 1]), w=q["w"], B=q["B"], d=q["d"], tdecq=q["tdecq"], oma=q["oma"], er=q["er"])
else:
    import rx, tdecq, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ink, mut = "#191919", "#666666"; plt.rcParams.update({"font.size": 10, "font.family": "Helvetica", "text.color": ink, "axes.labelcolor": mut, "xtick.color": mut, "ytick.color": mut, "axes.edgecolor": "#cccccc"}); OS, N, S = rx.OS, rx.N, len(rx.LV); T = 1e12/106.25e9
    def fold(y, i0, ax, c, span=1.):
        h = int(span*OS); t = np.arange(-h, h+1)/OS*T
        for k in range(S): ax.plot(t, y[(k*OS+i0+np.arange(-h, h+1)) % N], color=c, lw=.6, alpha=.4)
        ax.set_xlim(t[0], t[-1]); ax.set_xlabel("Time (ps), one unit interval = 9.41 ps"); [ax.spines[s].set_visible(False) for s in ("top", "right")]
    peak = lambda y: int(np.argmax(np.fft.irfft(np.fft.rfft(y)*rx.LC, N)))
    def driver(q, ax, c): fold(q["V"]-q["V"].mean(), peak(q["V"]), ax, c); ax.set_ylabel("Voltage between the rails (V)"); return np.ptp(q["V"])
    def modulator(q, ax, c): fold(q["P"]*100, peak(q["P"]), ax, c); ax.set_ylabel("Light out / light in (%)"); ax.set_ylim(0, None)
    def receiver(q, ax, c):
        """4th-order Bessel filter at half the baud rate, then the 15-tap FFE and 1-tap DFE found by tdecq.py; scaled so that the outer levels are +-1 (no noise added)"""
        z = np.fft.irfft(np.fft.rfft(q["P"])*tdecq.rx(rx.FR, rx.BAUD), N); i0 = peak(z)+int(round(float(q["d"])*OS)); w = q["w"]; y = sum(a*np.roll(z, (i-3)*OS) for i, a in enumerate(w)); fb = np.roll(np.repeat(np.roll(rx.LV, 1)/2*float(q["B"]), OS), i0-OS//2); y = y-fb
        s = y[(np.arange(S)*OS+i0) % N]; m = [s[rx.K0][rx.IX[rx.K0] == j].mean() for j in range(4)]; y = 2*(y-(m[0]+m[3])/2)/(m[3]-m[0]); h = OS//2; t = np.arange(-h, h+1)/OS*T
        for k in rx.K0: v = y[(k*OS+i0+np.arange(-h, h)) % N]; ax.plot(t[:-1], v, color=c, lw=.6, alpha=.4)
        [ax.axvspan((x-.02)*T, (x+.02)*T, color="#00b894", alpha=.18, lw=0) for x in (-.05, .05)]; ax.set_xlim(t[0], t[-1]); ax.set_ylim(-1.7, 1.7); ax.set_yticks([-1, -1/3, 1/3, 1], ["0", "1", "2", "3"]); ax.set_ylabel("PAM4 level"); ax.set_xlabel("Time (ps)"); [ax.spines[k].set_visible(False) for k in ("top", "right")]
    R = {k: np.load(H+f"/../results/eyes_{k}.npz") for k in ("v6", "lt")}; F = (("driver", driver, "Driver output, differential"), ("modulator", modulator, "Modulator output"), ("receiver", receiver, "Reference receiver, after FFE and DFE")); nm = dict(v6="Silicon, 6 dB/cm", lt="Lithium tantalate"); C = dict(v6="#257de0", lt="#7a4fc4")
    for n, f, t in F: fig, a = plt.subplots(figsize=(5.2, 4)); x = f(R["v6"], a, C["v6"]); a.set_title(t, loc="left", fontsize=11, color=ink); (a.text(.98, .02, "TDECQ %.2f dB, relOMA %.2f dB (183 symbols)" % (R["v6"]["tdecq"], 10*np.log10(R["v6"]["oma"])), transform=a.transAxes, ha="right", color=ink, bbox=dict(fc="white", ec="none", alpha=.85, pad=2)) if n == "receiver" else None); plt.tight_layout(); plt.savefig(H+f"/../docs/eye_{n}.png", dpi=170); plt.close(); print(n, x)
    fig, a = plt.subplots(2, 3, figsize=(13.5, 7.2))
    for i, k in enumerate(("v6", "lt")):
        for j, (n, f, t) in enumerate(F): f(R[k], a[i, j], C[k]); a[i, j].set_title(nm[k]+": "+dict(driver="driver output", modulator="modulator output", receiver="reference receiver")[n], loc="left", fontsize=10.5, color=ink)
        a[i, 2].text(.98, .02, "relOMA - TDECQ %.2f dB (183 symbols)" % (10*np.log10(R[k]["oma"])-R[k]["tdecq"]), transform=a[i, 2].transAxes, ha="right", fontsize=10, color=ink, bbox=dict(fc="white", ec="none", alpha=.85, pad=2))
    for j in (0, 1): lim = [min(x.get_ylim()[0] for x in a[:, j]), max(x.get_ylim()[1] for x in a[:, j])]; [x.set_ylim(*lim) for x in a[:, j]]
    plt.tight_layout(); plt.savefig(H+"/../docs/eyes_all.png", dpi=130)
    for k in R: q = R[k]; print(k, "TDECQ %.2f relOMA %.2f, driver %.2f Vpp" % (q["tdecq"], 10*np.log10(q["oma"]), np.ptp(q["V"])))
