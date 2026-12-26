from pn import *; import time
def lateral(P, N, x0=0., pp=.55, npl=.55):
    """uniform-ish lateral junction: P, N mean body doping in 1e18"""
    I = []
    for E, f in ((10, .16), (25, .30), (50, .54)): I.append(("B", E, P*1e18*.22e-4*f*1.12, -3, x0, "pre"))
    for E, f in ((30, .20), (80, .32), (150, .50)): I.append(("P", E, N*1e18*.22e-4*f*1.12, x0, 3, "pre"))
    return I+[("B", 8, 8e13, -3, -pp, "post"), ("P", 25, 8e13, npl, 3, "post"), ("B", 8, 2e15, -3, -.9, "post"), ("P", 25, 2e15, .9, 3, "post")]
if __name__ == "__main__":
    g = Geo(); print(g.nx, g.nz)
    for P, N in ((.5, .5), (.7, .9), (1., 1.), (1.2, 1.5)):
        t = time.time(); R = evaluate(g, lateral(P, N)); i = 5; print(f"P {P} N {N}: VpiL(1,2,3V) {R['VpiL'][[2,4,5]].round(2)}  loss {R['loss'][[0,5]].round(1)} dB/cm  C(0,3) {R['C'][[0,5]].round(0)} fF/mm  Rs {R['Rs'][5]:.2f} ohm mm", round(time.time()-t, 1), "s")
