"""PN phase-shifter cross-section simulator (220 nm SOI rib, O band, TE0).
 implants  : pre-etch, masked; species + energy -> range / straggle table (LSS / SRIM-type values), diffusion of the activation anneal added in quadrature
 carriers  : 2-D nonlinear Poisson, Boltzmann statistics, constant quasi-Fermi levels (reverse bias), finite volumes, Newton
 Y(w)      : div[(sigma + jw eps) grad v] = 0 on the biased carrier map -> junction C, series R, field-dependent mobility neglected
 optics    : mode from femwell (mode.py), plasma dispersion at 1.31 um (Nedeljkovic, Soref, Mashanovich 2011), first-order perturbation
All lengths in um, doping in cm^-3, x = 0 at the rib centre, z = 0 at the BOX."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, json, os; from scipy.special import erf
H = os.path.dirname(os.path.abspath(__file__)); q, e0, kT = 1.602e-19, 8.854e-12, .0287*333/333; NI = 1.2e11; ESI, EOX = 11.7, 3.9; LAM = 1.31            # 60 C: kT/q 28.7 mV, ni 1.2e11
# energy keV: projected range, vertical straggle, lateral straggle (um) in silicon
RNG = dict(B={5: (.019, .010, .010), 10: (.037, .017, .017), 15: (.055, .023, .023), 20: (.072, .028, .029), 30: (.106, .037, .039), 40: (.139, .044, .048), 50: (.171, .050, .056), 60: (.201, .055, .063)}, P={20: (.027, .012, .010), 30: (.040, .017, .014), 40: (.053, .022, .018), 60: (.079, .031, .026), 80: (.106, .039, .034), 100: (.133, .046, .042), 120: (.161, .053, .049), 150: (.202, .063, .060), 180: (.243, .071, .070)}, As={30: (.024, .009, .007), 60: (.041, .015, .011), 100: (.063, .022, .017), 150: (.091, .031, .024), 200: (.119, .039, .030), 280: (.165, .051, .040)})
def rng(sp_, E): T = RNG[sp_]; k = sorted(T); return [np.interp(E, k, [T[a][i] for a in k]) for i in range(3)]


class Geo:
    def __init__(s, W=.42, hs=.09, h=.22, xc=1.15, dx=.006, dz=.0055, step=None):          # step = (d1, h1, d2): slab thickness hs up to d1 from the rib edge, h1 up to d2, full height beyond
        s.W, s.hs, s.h, s.xc = W, hs, h, xc; u = np.arange(0, W/2+.12, dx); u = np.r_[u, u[-1]+np.cumsum(np.geomspace(dx, .035, 60))]; u = u[u < xc]; u = np.r_[u, xc]; u = np.unique(np.r_[u, W/2]); u = u[np.r_[True, np.diff(u) > 1e-3]]; s.x = np.r_[-u[::-1], u[1:]]; nz = round(h/dz); s.z = np.linspace(0, h, nz+1); s.ks = int(np.argmin(abs(s.z-hs))); s.z[s.ks] = hs
        s.nx, s.nz = len(s.x), len(s.z); s.X, s.Z = np.meshgrid(s.x, s.z, indexing="ij"); xm = (s.x[1:]+s.x[:-1])/2; zm = (s.z[1:]+s.z[:-1])/2; s.step = step; top = np.where(abs(xm) < W/2+1e-6, h, hs); top = top if not step else np.where(abs(xm) > W/2+step[2], h, np.where(abs(xm) > W/2+step[0], step[1], top)); s.topn = np.where(abs(s.x) < W/2+1e-6, h, hs) if not step else np.where(abs(s.x) > W/2+step[2], h, np.where(abs(s.x) > W/2+step[0], step[1], np.where(abs(s.x) < W/2+1e-6, h, hs))); s.si = zm[None] < top[:, None]          # silicon cells; oxide outside (its fringing field is added as a 60 nm surface layer in C only through the boundary = 0 flux)
        dx_, dz_ = np.diff(s.x), np.diff(s.z); s.vol = np.zeros((s.nx, s.nz)); a = s.si*dx_[:, None]*dz_[None]/4
        for i in (0, 1):
            for j in (0, 1): s.vol[i:s.nx-1+i, j:s.nz-1+j] += a
        gx = np.zeros((s.nx-1, s.nz)); gx[:, :-1] += s.si*dz_[None]/2; gx[:, 1:] += s.si*dz_[None]/2; s.gx = gx/dx_[:, None]; gz = np.zeros((s.nx, s.nz-1)); gz[:-1] += s.si*dx_[:, None]/2; gz[1:] += s.si*dx_[:, None]/2; s.gz = gz/dz_[None]
        ix = np.arange(s.nx*s.nz).reshape(s.nx, s.nz); s.ea = np.r_[ix[:-1].ravel(), ix[:, :-1].ravel()]; s.eb = np.r_[ix[1:].ravel(), ix[:, 1:].ravel()]; s.eg = np.r_[s.gx.ravel(), s.gz.ravel()]; k = s.eg > 0; s.ea, s.eb, s.eg = s.ea[k], s.eb[k], s.eg[k]
        s.act = s.vol.ravel() > 0; s.cl = np.zeros(s.nx*s.nz, bool); s.cl[ix[0, :s.ks+1]] = 1; kt = int(np.sum(s.z <= s.topn[0]+1e-6)); s.cl[ix[0, :kt]] = 1; s.cr = np.zeros(s.nx*s.nz, bool); s.cr[ix[-1, :kt]] = 1; s.n = s.nx*s.nz
    def lap(s, w): g = s.eg*w; return sp.coo_matrix((np.r_[g, g, -g, -g], (np.r_[s.ea, s.eb, s.ea, s.eb], np.r_[s.ea, s.eb, s.eb, s.ea])), shape=(s.n, s.n)).tocsr()


def doping(g, I, diff=.010, bg=1e15):
    """I: list of (species, energy keV, dose cm^-2, x0, x1, 'pre'|'post'). pre: into the flat 220 nm film before the rib etch; post: after the etch (depth counted from the local surface). returns donors, acceptors"""
    Nd, Na = np.zeros_like(g.X), np.full_like(g.X, bg)
    for s_, E, D, x0, x1, when in I:
        Rp, sv, sl = rng(s_, E); sv, sl = np.hypot(sv, diff), np.hypot(sl, diff); top = g.h if when == "pre" else g.topn[:, None]; d = top-g.Z
        v = np.exp(-(d-Rp)**2/2/sv**2)/(np.sqrt(2*np.pi)*sv*1e-4); l = .5*(erf((g.X-x0)/2**.5/sl)-erf((g.X-x1)/2**.5/sl))
        if diff > .005:  v = v+np.exp(-(d+2*0+Rp)**2/2/sv**2)/(np.sqrt(2*np.pi)*sv*1e-4)          # surface reflection during the anneal
        (Na if s_ == "B" else Nd)[...] += D*v*l
    return Nd, Na
MUN = lambda N: 65+(1340-65)/(1+(N/8.5e16)**.72); MUP = lambda N: 48+(460-48)/(1+(N/2.2e17)**.72)


def carriers(g, Nd, Na, V, psi=None):
    """p contact on the left at 0 V, n contact on the right at +V (reverse). returns n, p, psi"""
    C = (Nd-Na).ravel(); a = g.act; A = g.lap(ESI*e0*np.ones(len(g.eg)))                                 # F per m depth, lengths cancel (um/um)
    fp, fn = 0., V; vol = g.vol.ravel()*1e-12*1e6*q                                                            # C per m for 1 cm^-3
    eq = lambda c: kT*np.arcsinh(c/2/NI); pL, pR = eq(C), eq(C)+V
    if psi is None: psi = np.where(C > 0, pR, pL)
    psi = psi.copy(); psi[g.cl] = pL[g.cl]; psi[g.cr] = pR[g.cr]; fr = np.flatnonzero(a & ~g.cl & ~g.cr); As = A[fr][:, fr]
    for it in range(80):
        n = NI*np.exp(np.clip((psi-fn)/kT, -60, 60)); p = NI*np.exp(np.clip((fp-psi)/kT, -60, 60)); F = A@psi-vol*(p-n+C); J = As+sp.diags((vol*(n+p)/kT)[fr]); d = sla.spsolve(J.tocsc(), -F[fr]); m = abs(d).max(); d = np.clip(d, -.25, .25) if m > .25 else d; psi[fr] += d
        if m < 1e-5: break
    return NI*np.exp(np.clip((psi-fn)/kT, -60, 60)), NI*np.exp(np.clip((fp-psi)/kT, -60, 60)), psi


def admittance(g, n, p, Nd, Na, f):
    """Y per metre between the contacts at f"""
    N = (Nd+Na).ravel(); nd = abs(Nd-Na).ravel(); s = q*1e2*(MUN(N)*n*(n > .5*nd)+MUP(N)*p*(p > .5*nd)); w = 2*np.pi*f; k = s+1j*w*ESI*e0; ke = 2*k[g.ea]*k[g.eb]/(k[g.ea]+k[g.eb]); A = g.lap(ke); fx = g.cl | g.cr; fr = np.flatnonzero(g.act & ~fx); v = np.zeros(g.n, complex); v[g.cr] = 1; v[fr] = sla.spsolve(A[fr][:, fr].tocsc(), -(A[fr]@v)); return (A@v)[g.cr].sum()


def plasma(dn, dp): return -(2.98e-22*dn**1.016+1.25e-18*dp**.835), 3.48e-22*dn**1.229+1.02e-19*dp**1.089         # index change, absorption 1/cm at 1.31 um
def modew(g):
    """perturbation weight: sum(w * dn) = d n_eff"""
    M = np.load(f"{H}/mode_{g.W:.2f}_{g.hs:.2f}.npz"); from scipy.interpolate import RegularGridInterpolator as R; f = R((M["x"], M["z"]), M["w"], bounds_error=False, fill_value=0.); return (f(np.c_[g.X.ravel(), g.Z.ravel()])*g.vol.ravel())
def evaluate(g, I, Vs=(0., .5, 1., 1.5, 2., 3., 4.), f=30e9, full=False):
    Nd, Na = doping(g, I); w = modew(g); psi = None; R = dict(V=[], neff=[], loss=[], C=[], Rs=[]); keep = []
    for V in Vs:
        n, p, psi = carriers(g, Nd, Na, V, psi if psi is None else psi+0); n = np.where(g.act, n, 0); p = np.where(g.act, p, 0); dn, da = plasma(n, p); y = admittance(g, n, p, Nd, Na, f); z = 1/y; R["V"].append(V); R["neff"].append(float((w*dn).sum())); R["loss"].append(float((w*da).sum()/3.5*3.5*4.343)); R["C"].append(float(-1/(2*np.pi*f*z.imag)*1e12)); R["Rs"].append(float(z.real*1e3)); keep.append((n, p))
    R = {k: np.array(v) for k, v in R.items()}; Q = np.array([q*1e-6*(p_*g.vol.ravel()).sum() for _, p_ in keep]); R['Cy'] = R['C']; R['C'] = -np.gradient(Q, R['V'])*1e12 if len(Vs) > 2 else R['C']                                                               # C fF/mm, Rs ohm mm, loss dB/cm (free carriers only)
    dv = np.gradient(R["neff"], R["V"]); R["VpiL"] = LAM*1e-4/2/abs(dv)                                        # small-signal, V cm
    return (R, Nd, Na, keep) if full else R
