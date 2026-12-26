"""Independent check of the chosen junction: DEVSIM (drift-diffusion, gmsh mesh, small-signal ac) for C and Rs and the carrier maps, femwell re-solved with the carriers in place for VpiL and loss."""
import sys, os, json, numpy as np, gmsh, devsim as ds; from devsim.python_packages import simple_physics as sph, simple_dd; from devsim.python_packages.simple_physics import *; import pn; from pn import Geo, doping, plasma, LAM, H
MSH = f"/tmp/pn_devsim_{os.getpid()}.msh"
def mesh(W=.42, hs=.09, h=.22, xc=1.15, step=(.55, .15, 1.6)):
    gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0); gmsh.model.add("m"); a, b = W/2, W/2+step[0]; P = [(-xc, 0), (xc, 0), (xc, step[1]), (b, step[1]), (b, hs), (a, hs), (a, h), (-a, h), (-a, hs), (-b, hs), (-b, step[1]), (-xc, step[1])]; s = 1e-4
    p = [gmsh.model.geo.addPoint(x*s, z*s, 0, (.007 if abs(x) < .5 else .02)*s) for x, z in P]; l = [gmsh.model.geo.addLine(p[i], p[(i+1) % len(p)]) for i in range(len(p))]; c = gmsh.model.geo.addCurveLoop(l); f = gmsh.model.geo.addPlaneSurface([c]); gmsh.model.geo.synchronize()
    gmsh.model.addPhysicalGroup(2, [f], name="si"); gmsh.model.addPhysicalGroup(1, [l[-1]], name="pc"); gmsh.model.addPhysicalGroup(1, [l[1]], name="nc"); gmsh.option.setNumber("Mesh.MshFileVersion", 2.2); gmsh.option.setNumber("Mesh.MeshSizeMax", .02*s); gmsh.model.mesh.generate(2); gmsh.write(MSH); gmsh.finalize()
def run(I, VS=(0., .5, 1.4, 2.3), f=1e9, W=.42, hs=.09, step=(.55, .15, 1.6)):
    mesh(W, hs, step=step); d, r = "d", "si"; ds.create_gmsh_mesh(mesh="m", file=MSH); ds.add_gmsh_region(mesh="m", gmsh_name="si", region=r, material="Si"); [ds.add_gmsh_contact(mesh="m", gmsh_name=c, region=r, name=c, material="metal") for c in ("pc", "nc")]; ds.finalize_mesh(mesh="m"); ds.create_device(mesh="m", device=d)
    x = np.array(ds.get_node_model_values(device=d, region=r, name="x"))*1e4; z = np.array(ds.get_node_model_values(device=d, region=r, name="y"))*1e4; g = Geo(W=W, hs=hs, step=step); G = type("G", (), dict(X=x[:, None], Z=z[:, None], h=.22, hs=hs, W=W, topn=np.where(abs(x) < W/2+1e-6, .22, np.where(abs(x) > W/2+step[0]-1e-6, step[1], hs)))); Nd, Na = [q[:, 0] for q in doping(G, I)]
    SetSiliconParameters(d, r, 333.); ds.set_parameter(device=d, region=r, name="n_i", value=pn.NI); ds.set_parameter(device=d, region=r, name="taun", value=1e-7); ds.set_parameter(device=d, region=r, name="taup", value=1e-7)
    for n, v in (("Donors", Nd), ("Acceptors", Na), ("NetDoping", Nd-Na)): ds.node_solution(device=d, region=r, name=n); ds.set_node_values(device=d, region=r, name=n, values=v.tolist())
    N = Nd+Na
    for n, v in (("mu_nn", pn.MUN(N)), ("mu_pn", pn.MUP(N))): ds.node_solution(device=d, region=r, name=n); ds.set_node_values(device=d, region=r, name=n, values=v.tolist()); ds.edge_average_model(device=d, region=r, node_model=n, edge_model=n[:-1]+"e", average_type="arithmetic")
    CreateSolution(d, r, "Potential"); CreateSiliconPotentialOnly(d, r)
    for c in ("pc", "nc"): CreateSiliconPotentialOnlyContact(d, r, c, True)
    ds.circuit_element(name="Vn", n1="nc_bias", n2=0, value=0., acreal=1.); ds.circuit_element(name="Vp", n1="pc_bias", n2=0, value=0.); ds.solve(type="dc", absolute_error=1., relative_error=1e-9, maximum_iterations=60)
    for c in ("Electrons", "Holes"): CreateSolution(d, r, c); ds.set_node_values(device=d, region=r, name=c, init_from="Intrinsic"+c)
    CreateSiliconDriftDiffusion(d, r, mu_n="mu_ne", mu_p="mu_pe") if "mu_n" in CreateSiliconDriftDiffusion.__code__.co_varnames else CreateSiliconDriftDiffusion(d, r); [CreateSiliconDriftDiffusionAtContact(d, r, c, True) for c in ("pc", "nc")]; ds.solve(type="dc", absolute_error=1e11, relative_error=1e-8, maximum_iterations=60); O = []
    v = 0.
    for V in VS:
        while v < V-1e-9: v = min(V, v+.25); ds.circuit_alter(name="Vn", value=v); ds.solve(type="dc", absolute_error=1e11, relative_error=1e-8, maximum_iterations=60)
        ds.solve(type="ac", frequency=f); i = complex(ds.get_circuit_node_value(node="Vn.I", solution="ssac_real"), ds.get_circuit_node_value(node="Vn.I", solution="ssac_imag")); y = -i*1e2; zz = 1/y; n, p = [np.array(ds.get_node_model_values(device=d, region=r, name=q)) for q in ("Electrons", "Holes")]          # per cm -> per m
        O.append(dict(V=V, C=-1/(2*np.pi*f*zz.imag)*1e12, Rs=zz.real*1e3, x=x, z=z, n=n, p=p))
    return O
def modes(O, W=.42, hs=.09):
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator; import mode as md; from femwell.maxwell.waveguide import compute_modes; m, a0, *_ = md.mode(W, hs); b0 = a0.basis; R = []
    from skfem import Basis, ElementTriP1
    for o in O:
        pts = np.c_[o["x"], o["z"]]; b = Basis(m, ElementTriP1()); X = m.p.T; tri = m.p[:, m.t].mean(1).T; from skfem import ElementTriP0; e0 = Basis(m, ElementTriP0()); eps = e0.zeros(dtype=complex)
        for k, n in (("core", md.nsi), ("clad", md.nox)): eps[e0.get_dofs(elements=k)] = n**2
        el = m.subdomains["core"]; c = tri[el]; dn, da = plasma(np.maximum(NearestNDInterpolator(pts, o["n"])(c), 0), np.maximum(NearestNDInterpolator(pts, o["p"])(c), 0)); ins = abs(c[:, 0]) < 1.14; dn, da = np.where(ins, dn, 0), np.where(ins, da, 0); eps[el] = (md.nsi+dn-1j*da*LAM*1e-4/4/np.pi)**2; M = compute_modes(e0, eps, wavelength=LAM, num_modes=1, order=2, n_guess=a0.n_eff.real); R.append(M[0].n_eff)
    return np.array(R)
if __name__ == "__main__":
    from optj import implants, perf, KN; v = json.load(open(sys.argv[1]))["v"]; s = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
    for k in ("Dpd", "Dps", "Dnd", "Dns"): v[k] *= s
    I = implants(v, "lat"); r, R = perf(I, full=True); O = run(I); print("own solver V", R["V"], "C", R["C"].round(0), "Rs", R["Rs"].round(1), "(uncalibrated)"); [print("DEVSIM   V %.1f  C %.0f fF/mm  Rs %.2f ohm mm" % (o["V"], o["C"], o["Rs"])) for o in O]
    n = modes(O); s_ = (n[3].real-n[1].real)/1.8; print("femwell+DEVSIM  VpiL %.2f V cm (uncalibrated), loss %.2f dB/cm at 1.4 V | own solver %.2f, %.2f" % (LAM*1e-4/2/abs(s_), abs(n[2].imag)*4*np.pi/(LAM*1e-4)*4.343, r["VpiL"]*KN, r["loss"]))
