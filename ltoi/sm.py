"""Fast electrode search: one small-signal run of the transistor netlist per electrode, then Tx taps and bias tuned on the linear response with the sine transfer. A gain against drive level fitted to the transistor-level transients stands for the class-AB compression.
sm.py check FILE.json... | opt NAME GENERATIONS START.json"""
import sys, os, json, time, numpy as np, multiprocessing as mp; from scipy.optimize import minimize
import lt, opt, rx, deck, model as M
FM, NF = 150e9, 75
def eo(p):
    D = lt.put(lt.base(), p); f, e, s, _, _ = lt.ac(D, fmax=FM, n=NF, boost=p.get("boost", 1.)); return D, f, e, s
def wave(f, e, c, lut, comp=(1., 0.)):
    """phase waveform (rad) of the linear link; v: open-circuit source voltage as in deck.tran"""
    tx = np.r_[c[:2], 1-abs(np.asarray(c)).sum(), c[2:]]; S = rx.txspec(tx, 0., lut)*M.P0["veff"]/2; a = np.log(abs(e)); h = np.unwrap(np.angle(e)); q = np.polyfit(f[:4], h[:4], 1); H = np.exp(np.interp(rx.FR, f, a, left=a[0], right=-30))*np.exp(1j*np.interp(rx.FR, np.r_[0, f], np.r_[0, h-0*q[1]])); y = np.fft.irfft(S*H, rx.N); y -= y.mean()*0; return y*comp[0]/(1+(np.abs(y)*comp[1])**2)**.5
def link(y, off, L): return 10**(-L/10)*.5*(1+np.sin(y-np.radians(off)))
def tune(p, D, f, e, comp, it=1):
    L = deck.loss(D); lut = np.array(p["lut"]) if p.get("lut") is not None else np.array(D["lut"]); best = [9e9, None]
    def J(u):
        c = u[:4]*.1; y = wave(f, e, c, lut*0+lut, comp); P = link(y, u[4], L); v, o, w = rx.rxfast(P, phases=(-4, 0, 4)); er = 10*np.log10(max(1.001, rx.settled(np.fft.irfft(np.fft.rfft(P)*rx.BE, rx.N), True))); f_ = v-10*np.log10(max(o, 1e-4))+max(0, 4-er)
        if f_ < best[0]: best[:] = [f_, (u.copy(), v, 10*np.log10(max(o, 1e-4)), er)]
        return f_
    x = np.r_[np.array(p["c"])*10, p["off"]]; minimize(J, x, method="Nelder-Mead", options=dict(maxfev=120, initial_simplex=np.vstack([x]+[x+v for v in np.diag([.25, .4, .25, .15, 1.])]))); return best
def one(a):
    p, comp = a
    try: D, f, e, s = eo(p); b = tune(p, D, f, e, comp); u = b[1][0]; return b[0], [float(v) for v in u[:4]*.1], float(u[4]), [float(v) for v in b[1][1:]], float(20*np.log10(abs(s[f < 54e9]).max()))
    except Exception as x: return 30., p["c"], p["off"], [str(x)[-80:]], 0.
if __name__ == "__main__":
    if sys.argv[1] == "check":
        for n in sys.argv[2:]:
            p = json.load(open(n)); t = time.time(); D, f, e, s = eo(p); t1 = time.time()-t; r = lt.tran(D, dt=.5e-12); y = wave(f, e, p["c"], np.array(D["lut"])); z = r["dphi"]; k = np.fft.irfft(np.fft.rfft(z)*np.conj(np.fft.rfft(y)), rx.N); i = int(np.argmax(abs(k))); y = np.roll(y, i); sg = np.sign(y@z); y = y*sg
            fit = min(((np.mean((z-z.mean()-(q-q.mean()))**2), a, b) for a in np.linspace(.8, 1.1, 31) for b in np.linspace(0, .8, 41) for q in [y*a/(1+(y*b)**2)**.5])); print(n, "ac %.0f s, tran %.0f s | sign %d, linear pp %.2f, transistor pp %.2f | gain %.2f, compression %.2f, rms error %.3f of rms %.3f" % (t1, time.time()-t-t1, sg, np.ptp(y), np.ptp(z), fit[1], fit[2], fit[0]**.5, z.std()), flush=True)
            for c in ((1., 0.), fit[1:]): m = lt.score(link(wave(f, e, p["c"], np.array(D["lut"]), c)*sg, p["off"], deck.loss(D)), False); print("   model", {a: round(float(b), 3) for a, b in m.items()}, end=" ")
            print("\n   transistor", {a: round(float(b), 3) for a, b in lt.score(r["P"], False).items()}, flush=True)
    if sys.argv[1] == "opt":
        name, NG = sys.argv[2], int(sys.argv[3]); V = [v for v in opt.V if v[0][0] not in "co" and v[0] != "d"]; V = [(a, l, h, s) for a, l, h, s in V]; n = len(V); lam = int(os.environ.get("POP", 14)); mu = lam//2; w = np.log(mu+.5)-np.log(np.arange(1, mu+1)); w /= w.sum(); me = 1/(w**2).sum(); comp = (.95, .13)
        cs, cc = (me+2)/(n+me+5), (4+me/n)/(n+4+2*me/n); c1 = 2/((n+1.3)**2+me); cm = min(1-c1, 2*(me-2+1/me)/((n+2)**2+me)); ds = 1+cs+2*max(0, np.sqrt((me-1)/(n+1))-1); cn = n**.5*(1-1/(4*n)+1/(21*n*n)); S0 = np.array([s/(h-l) for _, l, h, s in V]); rng = np.random.default_rng(int(os.environ.get("SEED", 1)))
        p0 = json.load(open(sys.argv[4])); q0 = {"d2": 3., **p0, **{"wk%d" % i: v for i, v in enumerate(p0["wk"])}}; x = np.clip([(q0[a]-l)/(h-l) for a, l, h, _ in V], 0, 1); ct = (p0["c"], p0["off"]); C, ps, pc, sg, best = np.eye(n), np.zeros(n), np.zeros(n), float(os.environ.get("SG", 1.)), (99., None)
        def mk(u): q = {a: l+(h-l)*min(1, max(0, z)) for (a, l, h, _), z in zip(V, u)}; return dict(g=q["g"], d=0., d2=q["d2"], wk=[q["wk%d" % i] for i in range(6)], Ltail=q["Ltail"], Rt=q["Rt"], Rh=q["Rh"], Lt=q["Lt"], off=ct[1], c=ct[0], scale=1., boost=1., wh=p0.get("wh", 0.))
        with mp.get_context("spawn").Pool(int(os.environ.get("NP", 3))) as P:
            for g in range(NG):
                D_, B = np.linalg.eigh(C); D_ = np.sqrt(np.maximum(D_, 1e-12)); Y = (B*D_@rng.standard_normal((n, lam))).T; X = [x+sg*S0*y for y in Y]; X = X+([x.copy()] if g == 0 else []); R = P.map(one, [(mk(u), comp) for u in X], 1); F_ = [r[0]+20*float((np.maximum(0, u-1)**2+np.maximum(0, -u)**2).sum())+max(0, r[4]+12.) for r, u in zip(R, X)]
                i = int(np.argmin(F_))
                if F_[i] < best[0]: best = (F_[i], X[i], R[i]); ct = (R[i][1], R[i][2]); json.dump({**mk(X[i]), "f": F_[i], "m": R[i][3], "S11": R[i][4]}, open(lt.H+"/data/sm_%s.json" % name, "w"), indent=1)
                o = np.argsort(F_[:lam])[:mu]; yw = w@Y[o]; x = x+sg*S0*yw; ps = (1-cs)*ps+np.sqrt(cs*(2-cs)*me)*(B/D_@(B.T@yw)); hs = np.linalg.norm(ps)/np.sqrt(1-(1-cs)**(2*g+2)) < (1.4+2/(n+1))*cn; pc = (1-cc)*pc+hs*np.sqrt(cc*(2-cc)*me)*yw; C = (1-c1-cm)*C+c1*np.outer(pc, pc)+cm*(Y[o].T*w)@Y[o]; sg *= np.exp(cs/ds*(np.linalg.norm(ps)/cn-1)); q = mk(best[1])
                print("%3d best %.3f med %.2f step %.2f | g %.2f wk %s Ltail %.0f Rt %.1f Rh %.1f Lt %.0f pH | TD OMA ER %s S11 %.1f" % (g, best[0], np.median(F_), sg, q["g"], np.round(q["wk"], 1), q["Ltail"], q["Rt"], q["Rh"], q["Lt"]*1e12, np.round(best[2][3], 2), best[2][4]), flush=True)
