"""eye.py run lt|si -> data/eye_*.npz ; eye.py plot PICDIR. Each PIC on its own driver chip, 70 GHz SerDes"""
import sys, os, numpy as np; A = sys.argv[:]; H = os.path.dirname(os.path.abspath(__file__))
if A[1] == "run":
    sys.argv = A[:1]
    if A[2] == "lt": import lt, json; D = lt.put(lt.base(), json.load(open(H+"/design.json"))); from deck import tran, ac
    else: sys.path.insert(0, H+"/../sim"); from tapscan0 import asbuilt; from deck import tran, ac; D = asbuilt()
    import rx; r = tran(D, dt=.4e-12); f, e, s, _, _ = ac(D, fmax=100e9, n=100); z = np.fft.irfft(np.fft.rfft(r["P"])*rx.BE, rx.N); np.savez(H+"/data/eye_%s.npz" % A[2], P=r["P"], z=z, f=f, e=abs(e), s=abs(s), OS=rx.OS)
else:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; f, a = plt.subplots(1, 3, figsize=(15, 4.3)); N = {"si": ("silicon", "#c8553d"), "lt": ("lithium tantalate", "#1f5fa8")}
    for x, k in zip(a[:2], ("si", "lt")):
        d = np.load(H+"/data/eye_%s.npz" % k); o = int(d["OS"]); P = d["P"]; v = np.array([P[np.arange(i*o, i*o+2*o+1) % len(P)] for i in range(len(P)//o)]); t = np.arange(2*o+1)/o/106.25*1e3; x.plot(t, v.T, color=N[k][1], lw=.5, alpha=.45); x.set_title("Light at the output: "+N[k][0], fontsize=11, loc="left"); x.set_ylim(0, 1); x.set_xlabel("ps"); x.set_ylabel("power / laser power"); a[2].plot(d["f"]/1e9, 20*np.log10(d["e"]/d["e"][0]), color=N[k][1], label=N[k][0])
    a[2].set_title("Response, driver and modulator", fontsize=11, loc="left"); a[2].set_xlabel("GHz"); a[2].set_ylabel("dB"); a[2].grid(alpha=.3); a[2].legend(frameon=False); a[2].set_ylim(-20, 6); plt.tight_layout(); plt.savefig(A[2]+"/eye_response.png", dpi=130)
