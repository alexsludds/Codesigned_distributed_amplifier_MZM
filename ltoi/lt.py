"""Link model: driver chip DRV (v5 by default; frozen copies in v5/ and v4/, transistor level) on the lithium tantalate electrode. Replaces the silicon electrode, junction, optical index and loss of DRV/sim/deck.py; the driver netlist is untouched.
design keys added: g light gap, d stub depth under the driver chip, d2 stub depth beyond its edge (um); wk rail widths at equidistant knots; Ltail electrode after the last station"""
import os, sys, json, glob, warnings, numpy as np; warnings.filterwarnings("ignore"); H = os.path.dirname(os.path.abspath(__file__)); DRV = os.environ.get("DRV", "v5"); sys.path.insert(0, H+"/"+DRV+"/sim"); _a = sys.argv; sys.argv = sys.argv[:1]
import deck, tapscan0, rx, model as M; from deck import tran, ac, dc, score, biasab; from scipy.interpolate import RegularGridInterpolator as RGI; sys.argv = _a
import tables as T_
K1 = .5209e-2*1e-6*1e6          # V m per um of gap over field factor (mode.py): single-arm V pi L = K1*g/f. .521 V cm; the kit's own figure is 9 % better
_E = json.load(open(H+"/"+DRV+"/layout/out/eic.json")); NG, LPROP, CBR, EDGE = 2.2, .2, 6e-12, _E["box"][2]          # optical group index, dB/cm (2.5 um rib), ground bridges F/m, end of the EIC (um, EIC frame)
_q = [q for f in sorted(glob.glob(H+"/data/lt_?.json")) for q in json.load(open(f))]; _ix = {(q["env"], q["w"], q["g"], q["d"]): q for q in _q}; KEY = ("Lo", "Le", "Co", "Ce", "R30")
TAB = {e: RGI((T_.W, T_.GL, T_.DL), np.array([[[[_ix[e, w, g, d][k] for k in KEY]+[np.mean(np.abs(_ix[e, w, g, d]["ex"]))] for d in T_.DL] for g in T_.GL] for w in T_.W]), bounds_error=False, fill_value=None) for e in T_.EN}
SEG = float(os.environ.get("SEG", 200))          # electrode section, um; 100 gives the same TDECQ within .001 dB
LRES = 25e-12          # series inductance of the 58 um termination resistors
G_ = dict(g=5.5, d=0., d2=0., k_eo=1., k_r=1., k_n=1., t=1.)          # geometry of the design under test; process-wide, one design per process
def picq(w, fill, bare, k_c=1., uc=0.):
    v = lambda e: TAB[e]([w, G_["g"], G_["d2" if e == "open" else "d"]])[0]; q = v(bare) if isinstance(bare, str) else .55*v("slot")+.45*v("head"); r = dict(zip(KEY, q)); r["Co"] = (r["Co"]+CBR)*k_c*G_["k_n"]; r["Ce"] = (r["Ce"]+CBR)*k_c*G_["k_n"]; r["R30"] *= G_["k_r"]; r["Rdc"] = G_["k_r"]/(4.1e7*w*1.8e-12); return r
def eo(): return np.pi*float(TAB["span"]([20., G_["g"], G_["d"]])[0][-1])/(.521*G_["g"])*G_["k_eo"]*.1          # rad per V and mm, one arm
def vpl(): return np.pi/eo()/10/2          # V cm, push-pull (differential voltage between the rails counts twice)
_s0 = deck.segs
XH1 = _E["XC"][7]+77.; XH2 = XH1+200.          # the rail is wh wide under the head cells (keeps the 104 GHz resonance of the collector line damped), then widens over 200 um
def width(x, w, wh): return w if not wh or x > XH2 else wh+(w-wh)*max(0., (x-XH1)/(XH2-XH1))
def segs(D, d=75.):
    S = _s0({**D, "gst": 0.}, SEG); x = 60.; o = []          # head electrode starts 30 um before the first pillar at x = 90
    f2 = float(TAB["open"]([20., G_["g"], G_["d2"]])[0][-1]/TAB["span"]([20., G_["g"], G_["d"]])[0][-1])          # field per volt in the stub section against the plain one
    for l, w, f, b, t in S: q = x+l/2 > EDGE; o.append([l, width(x+l/2, w, D.get('wh', 0.)), f2 if q else 1., ("open" if q else "span") if b else False, t]); x += l
    return o
deck.segs, deck.picq, deck.NG = segs, picq, NG
deck.junc = lambda D: (1e-18, .9, .3, .001, deck._vg*eo(), 0., eo())          # phase linear in voltage, no junction capacitance
deck.loss = lambda D: LPROP*sum(q[0] for q in deck.segs(D))*1e-4
_c0 = deck.core
def core(D, **k):
    net, p, J, z = _c0(D, **k)
    for s in "pn": a = f"\nRh{s} h{s} vtt "; assert a in net; net = net.replace(a, f"\nLh{s} h{s} h{s}l {LRES}\nRh{s} h{s}l vtt ")
    return net, p, J, z
deck.core = core
def base(): D = tapscan0.asbuilt(); D.update(Va=0., xj=0., F2=1., mx=0.); return D
def put(D, p):
    D = json.loads(json.dumps(D)); G_["g"], G_["d"], G_["d2"] = float(p["g"]), float(p["d"]), float(p.get("d2", 0.)); D["wk"] = [float(v) for v in p["wk"]]
    for k in ("Ltail", "Rt", "Rh", "Lt", "off"): D[k] = float(p[k])
    D["wh"] = float(p.get("wh", 0.)); D["c"] = [float(v) for v in p["c"]]; D["lut"] = p.get("lut", D["lut"]); D["p"] = p; return D
P0 = dict(g=6., d=1., wk=[16., 16., 16., 16., 16., 16.], Ltail=2315., Rt=48., Rh=28., Lt=0., off=0., c=[.009, -.196, -.004, -.006], scale=1., boost=1.)
def fast(p, full=False, **k):
    D = put(base(), p); r = tran(D, scale=p["scale"], dt=.5e-12, boost=p["boost"], **k); m = score(r["P"], full); m["pp"] = float(np.ptp(r["dphi"])); return m
if __name__ == "__main__":
    import time; t = time.time(); D = put(base(), P0); print("push-pull V pi L %.2f V cm, electrode %.2f mm, loss %.2f dB" % (vpl(), sum(q[0] for q in segs(D))/1e3, deck.loss(D)))
    for b in (False, "span", "open"): q = picq(16., 1, b); print(b, "Z %.1f n %.3f R30 %.2f ohm/mm" % ((q["Lo"]/q["Co"])**.5, 2.998e8*(q["Lo"]*q["Co"])**.5, q["R30"]/1e3))
    print(fast(P0), "%.0f s" % (time.time()-t)); t = time.time(); print(score(tran(D, dt=.4e-12)["P"]), "%.0f s" % (time.time()-t))
    from abt import f, fmt; print(fmt(f(D)), "%.0f s" % (time.time()-t))
