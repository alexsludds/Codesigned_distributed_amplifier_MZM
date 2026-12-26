"""Final tuning at transistor level: Tx taps, bias and level table re-fitted on the measured (class-AB) response, then the independent 802.3dj solver. tune.py IN.json OUT.json ROUNDS"""
import sys, json, numpy as np, lt, sm, rx, deck; from abt import f, fmt; from tapscan0 import o3
inp, out, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); p = json.load(open(inp)); from scipy.optimize import minimize
D = lt.put(lt.base(), p); p.setdefault("lut", D["lut"]); F = rx.FR; best = (99, None)
def src(q): c = np.asarray(q["c"]); return np.fft.irfft(rx.txspec(np.r_[c[:2], 1-abs(c).sum(), c[2:]], 0., q["lut"]), rx.N)
def fitted(y, z, L=40):
    """waveform z from drive y: linear response (least squares over symbol-spaced and half-spaced delays) plus cubic and quintic terms"""
    st = rx.OS//4; A = [np.roll(y, k*st) for k in range(-L, 4*L)]; u = np.fft.irfft(np.fft.rfft(y)*np.exp(-(F/45e9)**2), rx.N); return A
def anti(c): return c
r = None
for it in range(N):
    D = lt.put(lt.base(), p); r = lt.tran(D, dt=.5e-12); z = r["dphi"]; o = o3(r["P"]); m = (o["oma_dB"]-o["tdecq"], o["tdecq"], o["oma_dB"], o["er"]) if o else (-99,)*4; print(it, "OMA-TDECQ %.3f TDECQ %.3f OMA %.3f ER %.1f" % m, "taps", np.round(p["c"], 3), "off %.2f" % p["off"], flush=True)
    if -m[0] < best[0]: best = (-m[0], json.loads(json.dumps(p)), m); json.dump({**p, "result": m}, open(out, "w"), indent=1)
    y0 = src(p); Y0 = np.fft.rfft(y0); D0, fr, e, s = sm.eo(p) if it == 0 else (D0, fr, e, s); comp = (.95, .13); w0 = sm.wave(fr, e, p["c"], np.array(p["lut"]), comp); k = np.fft.irfft(np.fft.rfft(z)*np.conj(np.fft.rfft(w0)), rx.N); i = int(np.argmax(k)); err = z-np.roll(w0, i); L = deck.loss(D)          # model error of this operating point is carried over
    def J(u, full=False):
        q = {**p, "c": list(u[:4]*.1), "off": u[4], "lut": np.array(p["lut"])+u[5]*np.array(p["lut"])*0+sym(u[5:])}; y = np.roll(sm.wave(fr, e, q["c"], q["lut"], comp), i)+err; v, om, w = rx.rxfast(sm.link(y, q["off"], L), phases=(-4, 0, 4)); g = v-10*np.log10(max(om, 1e-4))+2*float((np.array(u[5:])**2).sum()); return (g, q) if full else g
    def sym(a): t = np.zeros((4, 4)); a = np.asarray(a)*.1; t[:2] = a.reshape(2, 4); t[2:] = -t[:2][::-1, ::-1]; return t
    x = np.r_[np.array(p["c"])*10, p["off"], np.zeros(8)]; R = minimize(J, x, method="Powell", options=dict(maxfev=450, xtol=1e-3, ftol=1e-4)); g, q = J(R.x, True); print("   model %.3f -> %.3f" % (J(x), g), flush=True); p = {**q, "lut": np.asarray(q["lut"]).tolist(), "c": [float(v) for v in q["c"]], "off": float(q["off"])}
p = best[1]; D = lt.put(lt.base(), p); print("final", fmt(f(D)))
