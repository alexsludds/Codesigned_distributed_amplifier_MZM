"""2D field solve of the crossed capacitor: Metal3 plate (w wide) below the Metal4 base strap (ws wide), Metal5 strap above, Metal1 plane below. Prints the mutual capacitance per um and the widening per edge against the parallel-plate value"""
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
E0 = 8.854e-3; ER = 4.1; H = .045          # fF/um, oxide, grid (um)
Z = dict(M1=(.64, 1.06), M3=(2.62, 3.11), M4=(3.65, 4.14), M5=(4.68, 5.17))          # SG13G2 stack, um above silicon
def cm(w, ws, shift=0.):
    x = np.arange(-9, 9+H/2, H); z = np.arange(.64, 10, H); nx, nz = len(x), len(z); X, Y = np.meshgrid(x, z, indexing="ij"); C = -np.ones(X.shape, int); box = lambda n, a, b, k: C.__setitem__((X >= a-1e-9) & (X <= b+1e-9) & (Y >= Z[n][0]-1e-9) & (Y <= Z[n][1]+1e-9), k)
    box("M1", -99, 99, 0); box("M3", shift-w/2, shift+w/2, 1); box("M4", -ws/2, ws/2, 2); box("M5", -ws/2, ws/2, 2); idx = np.arange(nx*nz).reshape(nx, nz)
    G = sp.lil_matrix((nx*nz, nx*nz)); r, c = [], []
    for a, b in ((idx[:-1].ravel(), idx[1:].ravel()), (idx[:, :-1].ravel(), idx[:, 1:].ravel())): r += [a, b]; c += [b, a]
    r, c = np.concatenate(r), np.concatenate(c); A = sp.csr_matrix((-np.ones(len(r)), (r, c)), shape=(nx*nz,)*2); A = A-sp.diags(np.asarray(A.sum(1)).ravel()); f = C.ravel() < 0; V = np.where(C.ravel() == 1, 1., 0.); V[f] = sl.spsolve(A[f][:, f], -A[f][:, ~f]@V[~f]); q = A@V; return -q[C.ravel() == 2].sum()*ER*E0, -q[C.ravel() == 0].sum()*ER*E0
if __name__ == "__main__":
    pp = ER*E0/.54; print("parallel plate %.4f fF/um2" % pp)
    for w, ws in ((2.7, 3.1), (2.7, 6.2), (1., 3.1)): c, g = cm(w, ws); print("plate %.1f under %.1f um: mutual %.4f fF/um, widening per edge %.2f um, to ground %.4f fF/um" % (w, ws, c, (c/pp-w)/2, g))
