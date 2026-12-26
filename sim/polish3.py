"""Transistor-level optimisation of the whole line, every evaluation is a full PAM4 transient. Transistor sizes fixed; resistors, capacitors, cross capacitors, positions, metal widths, terminations and Tx settings free.
polish3.py START(asbuilt|file.json) OUT GENS   env NP, SG0 (step), SET='{"CXF":3e-15}'"""
import sys, json, os, numpy as np
if __name__ == "__main__": sys.argv, A = [sys.argv[0]], sys.argv
from tapscan0 import *
WTD = 1.1; D0 = asbuilt() if A[1] == "asbuilt" else json.load(open(A[1])); D0.update(json.loads(os.environ.get("SET", "{}"))); N, NS = D0["N"], D0["NS"]; NB = N-NS; W = len(D0["wk"])
V = [(f"c{i}", D0["c"][i], s, -.32 if i == 1 else -.1, .1) for i, s in enumerate((.006, .012, .008, .004))]+[("off", D0["off"], .7, 0, 10)]
L = [(f"r{i}", 0., .05, -1, 1.2) for i in range(NS)]+[(f"z{i}", 0., .12, -2.5, 2.) for i in range(N)]+[("cx", np.log(D0.get("CXF", 1e-15)/1e-15), .1, -2, float(os.environ.get("CXM", 2.3))), ("rbs", np.log(D0["Rbs"]), .1, float(os.environ.get("RBM", 1.1)), 3.2), ("cc", 0., .1, -.7, 1.5), ("rh", 0., .05, -.6, .8), ("rt", 0., .05, -.8, .5), ("rti", 0., .04, -.3, .3), ("rz", 0., .05, 0., .8), ("lt", D0["Lt"]*1e12, 3., 0., 45.), ("xj", 0., 40., -1300., 400.)]
G_ = [(f"w{i}", 0., .08, np.log(8/D0["wk"][i]), np.log(56/D0["wk"][i])) for i in range(W)]+[(f"p{i}", D0["pitch"][i], 7., 170, 260) for i in range(NS-1)]+[(f"b{i}", D0["pitch"][NS-1+i], 45., 380, 1900) for i in range(NB)]+[("lt_", D0["Ltail"], 60., 420, 3500)]
IDX = [(0, 0), (1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (3, 1)]; T0 = np.array(D0["lut"]) if D0.get("lut") else np.zeros((4, 4)); AB = bool(D0.get("VBH")); IMAX = float(os.environ.get("IMAX", 142)); VCEM = float(os.environ.get("VCEM", 2.95))
if AB or os.environ.get("LUT"): L += [(f"t{i}", T0[a], .008, -.06, .06) for i, a in enumerate(IDX)]
if AB: L += [("vbh", D0["VBH"], .006, .84, 1.2)]
if os.environ.get("JS") == "va": L += [("va", D0["Va"], .05, 1.2, 2.3)]          # anode bias only, dose fixed
elif os.environ.get("JS"): L += [("js", np.log(D0["js"]), .05, np.log(.75), np.log(1.45)), ("va", D0["Va"], .04, 1.4, 2.0)]          # junction body dose and anode bias
V = V+L+G_; FIXE = bool(os.environ.get("FIXEIC")); V = [v if not FIXE or v[0] in ("off", "rh", "rt", "lt", "xj", "vbh", "va", "lt_") or v[0][0] in "wt" or (v[0][0] == "c" and v[0][1:].isdigit()) else (v[0], v[1], 0., v[1], v[1]) for v in V]; K = [v[0] for v in V];          # FIXEIC: the driver chip stays as it is, only PIC and transmitter settings move
X0, SG, LO, HI = np.array([v[1:] for v in V], float).T
KW = json.loads(os.environ.get("KW", "{}")); STAB = float(os.environ.get("STAB", 0))          # KW: deck parameters of every run (crossing wires); STAB: weight of the stability term
from stab import FAST; from scipy.ndimage import gaussian_filter1d
LPX = float(os.environ.get("LPX", 1.6)); u_ = (LPX-1)/.6; LP = dict(FAST, Rcb=.6+.5*u_, Lcb=2.8e-12*LPX, Lcbk=5e-12*LPX, Rcbk=1+u_, Lgnd=1.2e-12*(1+1.08*u_), LBT=8e-12*(1+.25*u_)); DVB = float(os.environ.get("DVB", 0))          # DVB: shift of the replica bias from the typical to this corner; all base loops x LPX; CXT: cross capacitor tolerance in that corner
def ring(D):
    """differential kick in the fast corner with all base loops x LPX: ringing (V) left 0.55 ns after a kick of about 0.2 V"""
    D = dict(D); D.update(dict(VBH=D["VBH"]+DVB) if D.get("VBH") else {}); D["CXF"] = D.get("CXF", 0.)*float(os.environ.get("CXT", 1.)); net, p, J, z = core(D, **{**KW, **LP}); vb = D.get("VBH", p["VBB"]); o = [net, f"Vsp sp 0 {vb}\nVsn sn 0 {vb}\nRsp sp p0 50\nRsn sn n0 50"]+[f"Ikc{a}{i} 0 c{a}{i} PULSE(0 {q*3e-3:.4g} 50p 1p 1p 2p 1)\nIkb{a}{i} 0 b{a}{i} PULSE(0 {q*1e-3:.4g} 50p 1p 1p 2p 1)" for i in range(N) for a, q in (("p", 1), ("n", -1))]
    d = run("\n".join(o), "tran .5p .64n", [f"v(c{a}{i})" for i in range(N) for a in "pn"], post="linearize"); t, v = d[:, 0], d[:, 1:]; v = v-gaussian_filter1d(v, 15e-12/(t[1]-t[0]), axis=0, mode="nearest"); return float(np.ptp(v[(t > .54e-9) & (t < .62e-9)], 0).max())
def mk(x):
    q = dict(zip(K, map(float, np.clip(x, LO, HI)))); D = json.loads(json.dumps(D0)); D["c"] = [q[f"c{i}"] for i in range(4)]; D["off"] = q["off"]; D["REl"] = [r*np.exp(q[f"r{i}"]) if i < NS else r for i, r in enumerate(D0["REl"])]; D["Cz"] = [c*np.exp(q[f"z{i}"]) for i, c in enumerate(D0["Cz"])]
    D["CXF"] = 1e-15*np.exp(q["cx"]); D["Rbs"] = float(np.exp(q["rbs"])); D["Cc"] = D0["Cc"]*np.exp(q["cc"]); D["Rh"] = D0["Rh"]*np.exp(q["rh"]); D["Rt"] = D0["Rt"]*np.exp(q["rt"]); D["Rti"] = D0["Rti"]*np.exp(q["rti"]); D["Rz"] = D0["Rz"]*np.exp(q["rz"]); D["Lt"] = q["lt"]*1e-12; D["wk"] = [w*np.exp(q[f"w{i}"]) for i, w in enumerate(D0["wk"])]
    D["pitch"] = [round(q[f"p{i}"]) for i in range(NS-1)]+[round(q[f"b{i}"]) for i in range(NB)]; D["Ltail"] = q["lt_"]; 
    if "t0" in q:
        T = np.zeros((4, 4))
        for i, (a, b) in enumerate(IDX): T[a, b] = q[f"t{i}"]; T[3-a, 3-b] = -q[f"t{i}"]
        D["lut"] = T.tolist()
    if AB: D["VBH"] = q["vbh"]
    if "js" in q: D["js"] = float(np.exp(q["js"]))
    if "va" in q: D["Va"] = q["va"]
    D["xj"] = D0["xj"]+q["xj"]+sum(D["pitch"][:NS-1])-sum(D0["pitch"][:NS-1]); return D
def ev(x):
    D = mk(x)
    try: r = tran(D, dt=.4e-12, probes=["i(vtt)"]+[f"v(c{s}{i})-v(m{s}{i})" for i in range(NS) for s in "pn"], **KW); P = r["P"]; m = score(P); m["jmin"] = r["vj"][0]-D["Va"]; w = r["t"] > 300e-12; m["I"] = 1e3*abs(np.trapezoid(r["x"][w, 0], r["t"][w])/np.ptp(r["t"][w])); m["vce"] = r["x"][w, 1:].max(); m["vcmin"] = r["x"][w, 1:].min(); _, e, s, _, _ = ac(D, fmax=60e9, n=40, **KW); m["ring_mV"] = 1e3*ring(D) if STAB else 0.
    except Exception as ex: return 99., dict(err=str(ex)[-120:])
    s11 = 20*np.log10(abs(s[:36]).max()); c = WTD*m["TD"]-m["OMA"]+3*max(0, 3.8-m["ER"])+max(0, s11+11.5)+.05*max(0, m["I"]-IMAX)+10*max(0, m["vce"]-VCEM)+10*max(0, .3-m["vcmin"])+20*max(0, float(os.environ.get("JMIN", -9))-m["jmin"])+STAB*max(0, np.log10(max(m["ring_mV"], 1e-6)/float(os.environ.get("RMAX", .06)))); return float(c), {**{k: round(float(v), 2) for k, v in m.items()}, "S11": round(float(s11), 1)}
if __name__ == "__main__":
    g = np.random.default_rng(int(os.environ.get("SEED", 5))); n = len(K); lam = int(os.environ.get("LAM", 16)); st = float(os.environ.get("SG0", 1.)); x = X0.copy(); c, m = ev(x); print("start", round(c, 3), m, n, "variables", flush=True); P = [(c, x)]; b0 = c
    with ThreadPoolExecutor(int(os.environ.get("NP", 6))) as ex:
        for t in range(int(A[3])):
            while os.getloadavg()[0] > float(os.environ.get('LMAX', 12)): __import__('time').sleep(15)          # other work on this Mac goes first (it has crashed under heavy load)
            X = []
            for q in range(lam):
                d = st*SG*g.normal(size=n)*(g.random(n) < .4)
                if q % 2 and len(P) > 4: i, j = g.choice(len(P), 2, replace=False); d = d*.4+.8*(P[i][1]-P[j][1])
                X.append(np.clip(x+d, LO, HI))
            R = list(ex.map(ev, X)); old = P[0][0]; P = sorted(P+[(r[0], v) for r, v in zip(R, X)], key=lambda z: z[0])[:8]; w = np.log(8.5)-np.log(np.arange(1, len(P)+1)); x = sum(a*p[1] for a, p in zip(w/w.sum(), P)); i = int(np.argmin([r[0] for r in R])); st = np.clip(st*(1.05 if P[0][0] < old else .93), .25, 1.6)
            if P[0][0] < old: best = R[i][1]; json.dump(mk(P[0][1]), open(A[2], "w"), indent=1)
            if t % 2 == 1: print(t+1, round(P[0][0], 3), best if P[0][0] < b0 else "", "step %.2f" % st, "failed", sum(r[0] > 90 for r in R), flush=True)
