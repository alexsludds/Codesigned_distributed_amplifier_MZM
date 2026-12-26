"""Small-signal 3-port (base of Q1, emitter of Q1, collector of the cascode) of the PDK gain device, extracted once per output bias and stored in data/hbt.npz.
Unit half cell: npn13G2 Nx=6 + npn13G2v Nx=4 le=5 at 6.25 mA; other sizes scale by m (all currents, areas and admittances)."""
import numpy as np, os; from concurrent.futures import ThreadPoolExecutor
from ng import run, lib
H = os.path.dirname(os.path.abspath(__file__)); F = np.r_[.05, np.arange(1, 161)]*1e9
def deck(vc, src, T=60, corner="typ", I=6.25e-3, vcas=2.35):
    """the emitter is biased by an ideal current source; base at 1.6 V. src: port that gets the 1 V ac source, the others are ac shorts (large C would add a pole, so the emitter port is driven through a 1 GH / 1 F bias tee)"""
    a = [1 if src == k else 0 for k in range(3)]
    return f"""{lib(corner)}
.temp {T}
Vb b 0 dc 1.6 ac {a[0]}
XQ1 m b e 0 npn13G2 Nx=6
XQ2 c vb m 0 npn13G2v Nx=4 le=5e-6
Rcb vb vb1 1
Lcb vb1 vb2 5p
Ccb vb2 0 0.9p
Rvc vb2 vcas 20
Vcas vcas 0 {vcas}
Cwm m 0 5f
Le e eb 1
Ie eb 0 {I}
Ce e ex 1
Ve ex 0 dc 0 ac {a[1]}
Vc c 0 dc {vc} ac {a[2]}"""
def y3(vc, **k):
    n = len(F); Y = np.zeros((n, 3, 3), complex)
    for s in range(3):
        d = run(deck(vc, s, **k), f"ac lin 160 1g 160g", [f"{q}(i({v}))" for v in ("vb", "ve", "vc") for q in ("real", "imag")]); d0 = run(deck(vc, s, **k), "ac lin 1 0.05g 0.05g", [f"{q}(i({v}))" for v in ("vb", "ve", "vc") for q in ("real", "imag")]); d = np.vstack([np.atleast_2d(d0), d])
        for i in range(3): Y[:, i, s] = -(d[:, 1+2*i]+1j*d[:, 2+2*i])
    return Y
if __name__ == "__main__":
    V = np.array([2.2, 2.6, 3.0, 3.4, 3.8]); 
    with ThreadPoolExecutor(5) as ex: Y = np.array(list(ex.map(y3, V)))
    np.savez(H+"/../data/hbt.npz", f=F, v=V, Y=Y)
    for v, y in zip(V, Y):
        for f in (1, 53, 100):
            q = y[f]; w = 2*np.pi*F[f]; print(f"Vc {v} f {f:3d}: gm {abs(q[2,0])*1e3:.0f} mS arg {np.degrees(np.angle(q[2,0])):.0f}  Cin(e shorted) {q[0,0].imag/w*1e15:.1f} fF  Rin {1/q[0,0].real:.0f}  Cout {q[2,2].imag/w*1e15:.1f} fF  gout {q[2,2].real*1e3:.2f} mS")
