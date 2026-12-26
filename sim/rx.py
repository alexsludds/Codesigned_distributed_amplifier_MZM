"""Fast 802.3dj draft receiver (15-tap FFE + 1-tap DFE) and large-signal emitter-coupled pair, adapted from the near-packaged driver project; final numbers come from tdecq.py on transistor-level waveforms."""
import numpy as np; from scipy.special import erfc; from scipy.optimize import minimize; from scipy.signal import bessel
FN = 53.125e9; BAUD = 106.25e9; OS = 32; NF, NP = 15, 3; TS = 1/BAUD; S0 = (1/6/3.414)**2; FTX = float(__import__('os').environ.get('FTX', 70e9))          # SerDes bandwidth: 70 GHz from version 5 on, 55 GHz (FTX=55e9) for versions 1 to 4
def serdes(f, f3=None): f3 = f3 or FTX; s = 1j*np.asarray(f, float)/f3*2.114; return 105/(105+105*s+45*s**2+10*s**3+s**4)*np.exp(s)
def bess(f): s = 2.1139*1j*np.asarray(f)/FN; return 105/(105+105*s+45*s**2+10*s**3+s**4)
def prbs(n, order=7, seed=1):
    r = [(seed>>i)&1 for i in range(order)]; taps = {7:(6,5),9:(8,4),11:(10,8)}[order]; o = []
    for _ in range(n): b = r[taps[0]]^r[taps[1]]; o.append(r[-1]); r = [b]+r[:-1]
    return np.array(o)
_g = np.linspace(0, 4, 2001); _h = abs(bess(_g*BAUD))**2; _r = np.array([(_h*np.cos(2*np.pi*_g*i)).sum() for i in range(15)]); RNOISE = (_r/_r[0])[abs(np.subtract.outer(range(15), range(15)))]
LOT = np.r_[-.15, -.1, -.5, 1, -.6, -.2, [-.15]*4, [-.1]*5]; HIT = np.r_[.1, .25, .1, 1, .2, .3, [.15]*4, [.1]*5]
PS = int(__import__('os').environ.get('PATSEED', 0))          # another data pattern, to check that nothing was tuned to this one
def pat(n=170):
    a, b = prbs(n, 9, 1+37*PS), prbs(n, 11, 5+211*PS); l = (2*a+(a ^ b))*2/3-1.; return np.concatenate([l[:60], [1.]*7, [-1.]*6, l[60:]])
LV = pat(); N = len(LV)*OS; FR = np.fft.rfftfreq(N, TS/OS); IX = np.round((LV+1)*1.5).astype(int); K0 = np.arange(14, len(LV)-14); BE = bess(FR); XT = np.fft.rfft(np.kron(LV, np.eye(1, OS)[0]))*OS*np.sinc(FR*TS)*serdes(FR); XI = np.fft.rfft(np.kron(np.where(abs(LV) < .5, np.sign(LV), 0.), np.eye(1, OS)[0]))*OS*np.sinc(FR*TS)*serdes(FR)          # inner PAM4 levels only: spectrum added by a transmitter level pre-distortion of 1
def txspec(c, lvp=0., lut=None):
    """Tx spectrum: PAM4 with level shifts (lvp: inner levels; lut: 4 x 4 table, extra level against [previous symbol][this symbol], fraction of the outer level), 5-tap FFE, peak kept at 1, DAC hold and SerDes roll-off"""
    y = LV+lvp*np.where(abs(LV) < .5, np.sign(LV), 0.)+(np.asarray(lut)[np.roll(IX, 1), IX] if lut is not None else 0.); y = sum(a*np.roll(y, k-2) for k, a in enumerate(c)); y = y/max(1., abs(y).max()); return np.fft.rfft(np.kron(y, np.eye(1, OS)[0]))*OS*np.sinc(FR*TS)*serdes(FR)
LC = np.conj(np.fft.rfft(np.kron(LV, np.eye(1, OS)[0])))
def rxfast(y, phases=(-8, -4, 0, 4, 8), it=2, irls=2):
    """TDECQ estimate (dB) of a periodic waveform y for LV: MMSE taps with the draft's limits, re-weighted towards the worst symbols; exact SER-based noise loading"""
    z = np.fft.irfft(np.fft.rfft(y)*BE, N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*LC, N))); best = (99., 0, None); S = np.arange(len(LV))*OS; t = LV[K0]/2; d1 = np.roll(LV, 1)[K0]/2; ix = IX[K0]
    o = z[(S[63]+i0+np.arange(-32, 33)) % N].mean()-z[(S[69]+i0-16+np.arange(-32, 33)) % N].mean()
    if o <= 0: return 99., 1e-3, None
    s2 = S0*.3
    for i in phases:
        XA = [np.c_[np.array([np.roll(z[(S+i0+i+h) % N], j-NP)[K0] for j in range(NF)]).T/o, d1, np.ones(len(K0))] for h in (-2, 2)]; A = np.r_[XA[0], XA[1]]; T2 = np.r_[t, t]; wt = np.ones(len(T2)); x = .05
        for r in range(it+irls):
            Aw = A*wt[:, None]; G = Aw.T@A/wt.sum()+1e-9*np.eye(NF+2); G[:NF, :NF] += s2*RNOISE[:NF, :NF]; r0 = Aw.T@T2/wt.sum(); fix = {}; w = np.linalg.solve(G, r0)
            for _ in range(3):
                m0 = w[NP]; bad = [(k, (LOT[k] if w[k] < LOT[k]*m0 else HIT[k])*m0) for k in range(NF) if k != NP and not LOT[k]*m0-1e-3 <= w[k] <= HIT[k]*m0+1e-3]+([(NF, .3*np.sign(w[NF]))] if abs(w[NF]) > .301 else [])
                if not bad: break
                fix.update(bad); K = [k for k in range(NF+2) if k not in fix]; q = list(fix); v0 = np.array([fix[k] for k in q]); w = np.zeros(NF+2); w[q] = v0; w[K] = np.linalg.solve(G[np.ix_(K, K)], r0[K]-G[np.ix_(K, q)]@v0)
            ce = w[:NF]@RNOISE[:NF, :NF]@w[:NF]; e = [a@w-t for a in XA]; b = max(.5, 1+(np.r_[e[0], e[1]]@T2)/(T2@T2)); E = [np.concatenate([(u+1/6*b)[ix > 0]/b, (1/6*b-u)[ix < 3]/b]) for u in ((a@w-b*t) for a in XA)]; lo, hi = -7.5, -2.3
            for _ in range(10):
                md = (lo+hi)/2; sr = max((.5*erfc(v/np.exp(md)/2**.5)).sum() for v in E)/len(t); lo, hi = (lo, md) if sr > 4.8e-4 else (md, hi)
            x = np.exp(2*lo)*b*b/ce/S0; v = -5*np.log10(x)+60*max(0, .0-min(q.min() for q in E)); s2 = S0*np.clip(x, .03, 1)
            if v < best[0]: best = (v, o, w)
            u = np.abs(np.r_[e[0], e[1]]); wt = 1+(u/u.std())**2 if r >= it-1 else wt
    return best
_IP = np.arange(NF) != NP; _BD = list(zip(np.r_[LOT[_IP], 0., [-.01]*3], np.r_[HIT[_IP], .3, [.01]*3])); _TH = np.array([-1/3, 0, 1/3]); LS = np.log(4.8e-4)
def refine(z, i0, i, w0, maxiter=60):
    """lowest TDECQ at sampling phase i (T/OS after i0): minimum-SER taps within the draft's limits, thresholds free by +-1 %, DFE 0...0.3; L-BFGS-B on ln(noise) at SER 4.8e-4, main tap fixed to 1 (the scale is free). starts from the MMSE solution w0 (NF taps, DFE, constant)"""
    S = np.arange(len(LV))*OS; ix = IX[K0]; fb = np.roll(LV, 1)[K0]/2; g = np.arange(-32, 33); o = z[(S[63]+i0+g) % N].mean()-z[(S[69]+i0-16+g) % N].mean(); R = RNOISE[:NF, :NF]
    X = [np.array([np.roll(z[(S+i0+i+h) % N], j-NP)[K0] for j in range(NF)]).T/o for h in (-2, 2)]; mu = np.mean([[x[ix == j, NP].mean() for j in range(4)] for x in X]); X = [x-mu for x in X]; a = np.mean([x[ix == 3].mean(0)-x[ix == 0].mean(0) for x in X], 0); af = fb[ix == 3].mean()-fb[ix == 0].mean(); XX = np.concatenate(X); FB = np.r_[fb, fb]; I2 = np.r_[ix, ix]; n = len(ix); st = [None]
    U = [(np.flatnonzero((I2 == j) | (I2 == j+1)), np.where(I2[(I2 == j) | (I2 == j+1)] > j, 1., -1.)) for j in range(3)]
    def f(v):
        w = np.empty(NF); w[_IP] = v[:NF-1]; w[NP] = 1; b = v[NF-1]; A = a@w/(1+b*af); y = XX@w-b*A*FB; Rw = R@w; ce = np.sqrt(w@Rw); th = A*(_TH+v[NF:])
        D = [s*(y[k]-th[j]) for j, (k, s) in enumerate(U)]; ls = st[0] if st[0] is not None else np.log(abs(A)/6/3.414*.6/ce)
        for _ in range(12):
            sg = np.exp(ls)*ce; p = np.zeros(2); dl = np.zeros(2); q = []
            for (k, s), d in zip(U, D): u = d/sg; e = .5*erfc(u/2**.5); h = np.exp(-u*u/2)/2.5066; lo = k < n; p += [e[lo].sum(), e[~lo].sum()]; dl += [(h*u)[lo].sum(), (h*u)[~lo].sum()]; q.append(h)
            p = p/n+1e-300; dl /= n; m = np.log(((p/p.max())**8).sum()/2)/8+np.log(p.max()); c = (p/p.max())**8; c = c/c.sum()/p; sl = max(c@dl, 1e-3); r = m-LS
            if abs(r) < 1e-6: break
            ls -= np.clip(r/sl, -.3, .3)
        st[0] = ls; dy = np.zeros(2*n); dt = np.zeros(3)
        for j, ((k, s), h) in enumerate(zip(U, q)): t = -h*s/sg*np.where(k < n, c[0], c[1])/n; dy[k] += t; dt[j] = -t.sum()
        dA = a/(1+b*af); sAA = -b*(dy@FB)+dt@(_TH+v[NF:]); gw = dy@XX+dA*sAA; gb = -A*(dy@FB)-A*af/(1+b*af)*sAA; g = -np.r_[gw[_IP], gb, dt*A]/sl; g[:NF-1] -= (Rw/ce**2)[_IP]; return -ls, -g
    m = max(w0[NP], .3); v0 = np.clip(np.r_[(w0[:NF]/m)[_IP], np.clip(-w0[NF], 0, .3), 0, 0, 0], *np.array(_BD).T); r = minimize(f, v0, jac=True, method="L-BFGS-B", bounds=_BD, options=dict(maxiter=maxiter, ftol=1e-6)); w = np.insert(r.x[:NF-1], NP, 1.); return 10*np.log10(1/6/3.414)+10/np.log(10)*r.fun, o
def rxtrue(y, phases=(-6, -2, 2, 6), it=1, irls=1, around=(-3, 0, 3), maxiter=60):
    """as rxfast, with the minimum-SER receiver around the best phase; within a few hundredths of a dB of tdecq.py"""
    b = None; z = np.fft.irfft(np.fft.rfft(y)*BE, N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*LC, N))); Q = [(*rxfast(y, (i,), it, irls), i) for i in phases]; Q = sorted((q for q in Q if q[2] is not None), key=lambda q: q[0])
    if not Q: return 99., 1e-3, None
    v, o, w, i = Q[0]; return min((refine(z, i0, i+d, w, maxiter)[0] for d in around)), o, w
def rxdense(y, phases=(-4, -3, -2, -1, 0, 1, 2), maxiter=60):
    """minimum-SER receiver started at every sampling phase: the single starts end in local minima up to 0.3 dB apart, the best of them follows the independent solver (tdecq.py) at a constant +0.18 dB"""
    z = np.fft.irfft(np.fft.rfft(y)*BE, N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*LC, N))); Q = [(*rxfast(y, (i,), 1, 1), i) for i in phases]; Q = [q for q in Q if q[2] is not None]
    if not Q: return 99., 1e-3, None
    return min(refine(z, i0, q[3], q[2], maxiter)[0] for q in Q), Q[0][1], Q[0][2]
def settled(z, ratio=False):
    """level of the settled run of 3s minus (or over) the run of 0s"""
    i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*LC, N))); a, b = z[(63*OS+i0+np.arange(-32, 33)) % N].mean(), z[(69*OS+i0-16+np.arange(-32, 33)) % N].mean(); return a/max(b, 1e-3) if ratio else a-b
def pair(v, I0, RE, C, RS=1., VT=.0287, os=OS):
    """differential current of an emitter-coupled pair, I0 per side; from each emitter to the tail RE in parallel with C + RS: v = 2 VT atanh(i/I0) + 2 vz. Periodic v at TS/os; every symbol is integrated with two symbols of lead-in, all in parallel"""
    V = v.reshape(-1, os); V = np.concatenate([np.roll(V, 2, 0), np.roll(V, 1, 0), V], 1).T; k = TS/os/(RS*C); g = 1/((1+k)*RS); a = 1/(1/RE+g); x = np.arctanh(np.clip(V[0]/2/(VT/I0+RE)/I0, -.95, .95)); c = RE*I0*np.tanh(x); o = np.empty_like(V)
    for n, u in enumerate(V):                                                  # unknown x = atanh(i/I0); c = capacitor voltage
        for _ in range(3): t = np.tanh(x); x = np.clip(x-(2*VT*x+2*a*(I0*t+g*c)-u)/(2*VT+2*a*I0*(1-t*t)), -12, 12)
        t = I0*np.tanh(x); c = (c+k*a*(t+g*c))/(1+k); o[n] = t
    return o[2*os:].T.ravel()
def pairab(v, I0, RE, C, RS=1., VT=.0287, os=OS):
    """class-AB version: two common-emitter transistors, each with its own RE and C + RS to ground, no tail source. i = I0 sinh(x): expansive, not limited to the bias current"""
    V = v.reshape(-1, os); V = np.concatenate([np.roll(V, 2, 0), np.roll(V, 1, 0), V], 1).T; k = TS/os/(RS*C); g = 1/((1+k)*RS); a = 1/(1/RE+g); x = np.arcsinh(V[0]/2/(VT/I0+RE)/I0); c = RE*I0*np.sinh(x); o = np.empty_like(V)
    for n, u in enumerate(V):                                                  # unknown x = asinh(i/I0); c = capacitor voltage
        for _ in range(5): t = np.sinh(x); x = np.clip(x-(2*VT*x+2*a*(I0*t+g*c)-u)/(2*VT+2*a*I0*np.cosh(x)), -5, 5)
        t = I0*np.sinh(x); c = (c+k*a*(t+g*c))/(1+k); o[n] = t
    return o[2*os:].T.ravel()
