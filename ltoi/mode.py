"""TE mode of the 2.5 um lithium tantalate rib at 1310 nm (semi-vectorial finite differences) and the single-arm V pi L that follows from the electrode field. Kit figure: 4.4 V cm at a 5.5 um gap."""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla
NE, NO, NOX, R33, LAM = 2.131, 2.128, 1.447, 30.5e-12, 1.31
def mode(w=2.5, lam=LAM, dn=0.):
    dx, dz = .04, .02; x = np.arange(-4, 4+1e-9, dx); z = np.arange(-1.2, 1.5, dz)+dz/2; X, Z = np.meshgrid(x, z, indexing="ij"); wz = w/2-(Z-.21)*np.tan(np.radians(20)); lt = ((Z > 0) & (Z < .12)) | ((Z > .12) & (Z < .30) & (abs(X) < wz)); s = 1e-4*(lam-1.31)*0; n = np.where(lt, NE+dn, NOX); e = n*n; nx, nz = e.shape; k = 2*np.pi/lam
    eh = lambda a, b: .5*(a+b); N = nx*nz; ix = np.arange(N).reshape(nx, nz); R, C, V = [], [], []; add = lambda r, c, v: (R.append(r.ravel()), C.append(c.ravel()), V.append(v.ravel())); D = k*k*e-2/dz**2          # d/dx [1/e d/dx (e Ex)] + d2/dz2 Ex + k2 e Ex
    a = 1/eh(e[1:], e[:-1])/dx**2; add(ix[1:], ix[:-1], a*e[:-1]); add(ix[:-1], ix[1:], a*e[1:]); D[1:] -= a*e[1:]; D[:-1] -= a*e[:-1]; o = np.ones((nx, nz-1))/dz**2; add(ix[:, 1:], ix[:, :-1], o); add(ix[:, :-1], ix[:, 1:], o); add(ix, ix, D)
    M = sp.coo_matrix((np.concatenate(V), (np.concatenate(R), np.concatenate(C))), shape=(N, N)).tocsc(); v, u = sla.eigs(M, 1, sigma=(k*1.95)**2); return np.sqrt(v[0].real)/k, abs(u[:, 0].reshape(nx, nz)), x, z, lt
if __name__ == "__main__":
    n0, u, x, z, lt = mode(); n1 = mode(dn=.005)[0]; G = (n1-n0)/.005; ng = n0-LAM*(mode(lam=1.32)[0]-mode(lam=1.30)[0])/.02; print("n_eff %.3f, group index %.3f without material dispersion, d n_eff / d n_LT %.3f, share of |E|2 in LT %.2f" % (n0, ng, G, (u**2)[lt].sum()/(u**2).sum()))
    p = (u**2*lt).sum(1); print("90 %% of the light within +/- %.2f um" % x[np.searchsorted(np.cumsum(p)/p.sum(), .95)])
    K = LAM*1e-6/(NE**3*R33*G)*1e2; print("single-arm V pi L = %.3f V cm per um of gap / field factor; at 5.5 um and factor .44: %.2f, needed for the kit's 4.4: %.3f" % (K*1e-6, K*5.5e-6/.44, K*5.5e-6/4.4))
