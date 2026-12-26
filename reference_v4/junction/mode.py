"""TE0 mode of the rib with femwell (vector FEM) -> perturbation weight on a grid, mode_W_hs.npz"""
import numpy as np, sys, os; from collections import OrderedDict; from shapely.geometry import box; from shapely.ops import unary_union; from skfem import Basis, ElementTriP0; from skfem.io.meshio import from_meshio
from femwell.mesh import mesh_from_OrderedDict; from femwell.maxwell.waveguide import compute_modes
H = os.path.dirname(os.path.abspath(__file__)); nsi, nox = 3.503, 1.447
def mode(W, hs, h=.22, lam=1.31):
    si = unary_union([box(-W/2, 0, W/2, h), box(-3, 0, 3, hs)]); env = box(-3, -1.2, 3, 1.4); P = OrderedDict(core=si, clad=env); m = from_meshio(mesh_from_OrderedDict(P, dict(core=dict(resolution=.025, distance=.4)), default_resolution_max=.12)); b0 = Basis(m, ElementTriP0()); eps = b0.zeros()
    for k, n in (("core", nsi), ("clad", nox)): eps[b0.get_dofs(elements=k)] = n**2
    M = compute_modes(b0, eps, wavelength=lam, num_modes=2, order=2); a = max(M, key=lambda q: q.te_fraction); x, z = np.linspace(-1.2, 1.2, 601), np.linspace(.0005, h-.0005, 111); X, Z = np.meshgrid(x, z, indexing="ij"); pts = np.array([X.ravel(), Z.ravel()]); (et, ez), (ht, hz) = a.basis.interpolate(a.E), a.basis.interpolate(a.H)
    pw = np.real(np.sum((et[0]*np.conj(ht[1])-et[1]*np.conj(ht[0]))*a.basis.dx))/1.; pr = a.basis.probes(pts) if False else None
    return m, a, x, z, X, Z, pts, abs(pw)
if __name__ == "__main__":
    from skfem import Functional
    for W, hs in [(float(v.split(",")[0]), float(v.split(",")[1])) for v in sys.argv[1:]]:
        m, a, x, z, X, Z, pts, pw = mode(W, hs); from scipy.interpolate import NearestNDInterpolator, LinearNDInterpolator
        (et, ez) = a.basis.interpolate(a.E); I = abs(et[0])**2+abs(et[1])**2+abs(ez)**2; q = a.basis.global_coordinates(); c = np.array([q[0].ravel(), q[1].ravel()]).T; inn = (c[:, 1] > 0) & (c[:, 1] < .22) & ((abs(c[:, 0]) < W/2) | (c[:, 1] < hs)); F = LinearNDInterpolator(c[inn], I.ravel()[inn])(X, Z); G = NearestNDInterpolator(c[inn], I.ravel()[inn])(X, Z); F = np.where(np.isnan(F), G, F); F[(abs(X) > W/2) & (Z > hs)] = 0
        w = nsi*F*(8.854e-12*2.998e8)/pw                              # d n_eff = n c eps0 int(dn |E|^2) / Re int(E x H*)
        dA = (x[1]-x[0])*(z[1]-z[0]); print(f"W {W} slab {hs}: n_eff {a.n_eff.real:.4f} TE {a.te_fraction:.2f}, silicon weight (d neff per d n) {w.sum()*dA:.3f}"); np.savez(f"{H}/mode_{W:.2f}_{hs:.2f}.npz", x=x, z=z, w=w, neff=a.n_eff.real)
