"""Full SSPRQ (65,535 PAM4 symbols) through the transistor-level transmitter, then the 802.3dj-draft TDECQ over every symbol.
ssprq.py run  si|lt SEG     transient of one segment -> results/ssprq/<tag>_<SEG>.npy (optical phase difference)
ssprq.py lf   si|lt         low-frequency response of the collector chokes (left out of the segments, applied to the whole pattern afterwards)
ssprq.py eval si|lt [LX]    TDECQ of the whole pattern; LX: extra low-frequency inductor in series with the 1 uH coil, H (default 0, 'inf' = no wander)
env OUT names the result, DES a design file other than the drawn one (si), TXF a transmitter file {c, off, lut}.
BASE: folder with design.json, tx.json, out/eic.json, out/pic.json of an archived version (set JFAM to its junction file and OUT to a new name).
Pattern: P. Anslow, IEEE P802.3bs logic ad hoc, April 2016 (anslow_01_0416_logic): three PRBS31 sections (first 31 bits 00000002, 34013FF7, 0CCCCCCC, MSB first; 10924, 10922, 10922 bits), sent twice, Gray coded,
second pass inverted, then the same again with the first and last bit removed."""
import sys, os, json, numpy as np; A = sys.argv[:]; H = os.path.dirname(os.path.abspath(__file__)); sys.argv = A[:1]; RS_ = H+"/../results/ssprq"; os.makedirs(RS_, exist_ok=True)
SEG, LEAD = 2048, 200          # symbols per segment, symbols of lead-in (1.9 ns)
def pattern():
    if os.environ.get("SHORT"): import rx; return rx.IX.copy()          # self-test: the 183-symbol pattern of the optimiser
    def prbs(start, n):
        b = [int(c) for c in format(start, "031b")]
        while len(b) < n: b.append(b[-28]^b[-31])
        return b[:n]
    a = prbs(0x00000002, 10924)+prbs(0x34013FF7, 10922)+prbs(0x0CCCCCCC, 10922); g = np.array([0, 1, 3, 2]); s = lambda b: g[2*np.array(b[::2])+np.array(b[1::2])]; two = s(a+a); h = len(two)//2; one = np.r_[two[:h], 3-two[h:]]
    q = s((a+a)[1:-1]); m = 16384; q = np.r_[q[:m-1], 3-q[m-1:]]; o = np.r_[one, q]; assert len(o) == 65535; return o
def load(tag):
    if tag == "lt": sys.path.insert(0, H+"/../ltoi"); import lt; D = lt.put(lt.base(), json.load(open(os.environ.get("DES", H+"/../ltoi/design.json"))))
    else:
        import final; b = os.environ.get("BASE")
        if b: final.L_ = b+"/"
        D = final.asbuilt()
        if b: D.update(json.load(open(b+"/tx.json")))
    if tag == "si" and os.environ.get("DES"): D = json.load(open(os.environ["DES"]))
    if os.environ.get("TXF"): D.update(json.load(open(os.environ["TXF"])))
    return D
def wave(D, ix):
    """waveform of the whole pattern at the SerDes output (peak limit over the whole pattern)"""
    import rx; L = ix*2/3-1; n = len(ix)*rx.OS; f = np.fft.rfftfreq(n, rx.TS/rx.OS); c = np.array(D["c"]); tx = np.r_[c[:2], 1-abs(c).sum(), c[2:]]
    y = L+(np.asarray(D["lut"])[np.roll(ix, 1), ix] if D.get("lut") is not None else 0.); y = sum(a*np.roll(y, k-2) for k, a in enumerate(tx)); y = y/max(1., abs(y).max())
    return np.fft.irfft(np.fft.rfft(np.kron(y, np.eye(1, rx.OS)[0]))*rx.OS*np.sinc(f*rx.TS)*rx.serdes(f), n)
def run(tag, k):
    f = f"{RS_}/{os.environ.get('OUT', tag)}_{k}.npy"
    if os.path.exists(f): return
    D = load(tag); import rx, deck, model as M; M.CHK["Lc"], M.CHK["Rc"] = 1e-3, 1e6          # no baseline wander inside a segment
    ix = pattern(); v = wave(D, ix); i0, i1 = k*SEG, min(len(ix), (k+1)*SEG); os_ = rx.OS; body = v[i0*os_:i1*os_]; lead = np.roll(v, LEAD*os_-i0*os_)[:LEAD*os_]; w = np.r_[body, lead]
    g_ = deck.run; deck.run = lambda net, an, vecs, **q: g_(net, an, vecs, pre="save "+" ".join(vecs), **q)          # keep only what is needed: all nodes would take over 6 GB per segment
    rx.N = len(w); rx.txspec = lambda *a, **q: np.fft.rfft(w); r = deck.tran(D, dt=.4e-12, lead=LEAD); np.save(f+".tmp.npy", r["dphi"][:len(body)].astype(np.float32)); os.replace(f+".tmp.npy", f); print(tag, k, "junction %.2f .. %.2f V" % (r["vj"][0]-D["Va"], r["vj"][1]-D["Va"]), flush=True)
def lf(tag, lx=0.):
    """response at low frequency with the choke against without it"""
    import deck, model as M; D = load(tag); f1, e1, *_ = deck.ac(D, fmax=1.6e6*250, n=250) if False else (None, None); C = dict(M.CHK); out = []
    for L, R in ((C["Lc"]+lx, C["Rc"] if not lx else 1e4), (1e-3, 1e6)): M.CHK["Lc"], M.CHK["Rc"] = L, R; g = [deck.ac(D, fmax=a, n=100) for a in (2e7, 1e9)]; out.append((np.r_[g[0][0], g[1][0][2:]], np.r_[g[0][1], g[1][1][2:]]))
    M.CHK.update(C); f = out[0][0]; return f, out[0][1]/out[1][1]
def evaluate(tag, lx):
    import tdecq, rx, deck, time; t0 = time.time(); D = load(tag); ix = pattern(); L = ix*2/3-1; n = len(ix)*rx.OS; o = os.environ.get("OUT", tag); ph = np.concatenate([np.load(f"{RS_}/{o}_{k}.npy") for k in range(int(np.ceil(len(ix)/SEG)))]).astype(float); assert len(ph) == n, (len(ph), n)
    F = np.fft.rfftfreq(n, rx.TS/rx.OS)
    if lx != "inf": f, h = lf(tag, float(lx)); m = (F < 1e9); Hq = np.ones(len(F), complex); Hq[m] = np.interp(F[m], np.r_[0, f], np.r_[0, h.real])+1j*np.interp(F[m], np.r_[0, f], np.r_[0, h.imag]); ph = np.fft.irfft(np.fft.rfft(ph)*Hq, n)
    P = 10**(-deck.loss(D)/10)*.5*(1+np.sin(ph-np.radians(D["off"]))); z = np.fft.irfft(np.fft.rfft(P)*tdecq.rx(F, rx.BAUD), n); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*np.conj(np.fft.rfft(np.kron(L, np.eye(1, rx.OS)[0]))), n))); t = np.arange(n+1)/rx.OS; zz = np.r_[z, z[0]]; S = np.arange(len(ix))
    run_ = lambda v, m: [i for i in range(1, len(ix)-m-1) if (ix[i:i+m] == v).all() and ix[i-1] != v and ix[i+m] != v]          # exact runs of seven 3s and six 0s for the OMA
    a, b = ([60], [67]) if os.environ.get("SHORT") else (run_(3, 7), run_(0, 6)); print("runs of seven 3s: %d, of six 0s: %d" % (len(a), len(b))); smp = lambda d: np.interp((S+d+i0/rx.OS) % len(ix), t, zz)
    tdecq.K3, tdecq.K0_ = a[0]+3, b[0]+2; r = tdecq.tdecq(smp, L, np.arange(14, len(ix)-14), np.array([float(x) for x in os.environ.get("PH", "-.15,-.08,0,.08").split(",")]), "dj")
    if r is None: print("no solution"); return
    q = {k: float(r[k]) for k in ("tdecq", "oma_dB", "er", "d", "b")}; print("%s SSPRQ, extra L %s: TDECQ %.2f relOMA %.2f relOMA-TDECQ %.2f ER %.1f (%.0f s)" % (o, lx, q["tdecq"], q["oma_dB"], q["oma_dB"]-q["tdecq"], q["er"], time.time()-t0), flush=True); json.dump(q, open(f"{RS_}/{o}_L{lx}.json", "w")); return q
if __name__ == "__main__":
    if A[1] == "run": [run(A[2], int(k)) for k in A[3:]]
    elif A[1] == "eval": evaluate(A[2], A[3] if len(A) > 3 else "0")
    elif A[1] == "pat": x = pattern(); print(len(x), np.bincount(x), "levels at the start", x[:20], "transitions %.3f" % np.mean(np.diff(x) != 0)); y = np.fft.irfft(np.fft.rfft(x*2/3-1)*(1/(1-1j/np.maximum(1e-9, np.fft.rfftfreq(len(x))*1e4))), len(x)); print("baseline wander at Baud/10000: %.1f .. %.1f %%" % (50*y.min(), 50*y.max()))
