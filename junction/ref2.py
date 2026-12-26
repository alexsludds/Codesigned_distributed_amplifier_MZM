from pn import *; from ref import lateral
g = Geo(); V = (0., .25, .5, 1., 1.5, 2., 3., 4., 5., 6.); ref = dict(avg=np.interp([.25, .5, 1, 2, 3, 4, 5, 6], [0, 1, 2, 3, 4, 5, 6.], np.array([.75, 1.02, 1.26, 1.56, 1.78, 1.88, 1.90])))
print("bias V                        ", [.25, .5, 1, 2, 3, 4, 5, 6]); print("reference TCAD curve (paper)  ", ref["avg"].round(2), " loss 16.4, C 325 -> 200 -> 175 fF/mm at 0, 3, 6 V")
for P, N in ((.8, 1.), (1., 1.2), (1.2, 1.5)):
    R, Nd, Na, K = evaluate(g, lateral(P, N), Vs=V, full=True); n = R["neff"]; av = LAM*1e-4/2/(abs(n-n[0])/np.maximum(R["V"], 1e-9)); Q = np.array([q*1e6*1e-12*(p*g.vol.ravel()).sum() for _, p in K]); Cq = -np.gradient(Q, R["V"])*1e12; ii = [1, 2, 3, 5, 6, 7, 8, 9]
    print(f"P {P} N {N}: average from 0 V  ", av[ii].round(2), f"  loss {R['loss'][0]:.1f}"); print("               local slope    ", R["VpiL"][ii].round(2)); print("               C dQ/dV fF/mm  ", Cq[[0, 3, 5, 6, 9]].round(0), "at 0,1,2,3,6 V;  Rs %.1f" % R["Rs"][6])
