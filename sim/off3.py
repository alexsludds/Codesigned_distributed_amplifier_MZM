"""independent TDECQ: fast corner with finer phases, and the high-OMA operating point (gentler Tx FFE)"""
from off2 import *
def o3(P):
    for ph in (np.linspace(-.3, .3, 7), np.linspace(-.2, .2, 9), np.linspace(-.12, .12, 7), np.linspace(-.35, .05, 9)):
        z = np.fft.irfft(np.fft.rfft(P)*tdecq.rx(rx.FR, rx.BAUD), rx.N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*rx.LC, rx.N))); t = np.arange(rx.N+1)/rx.OS; zz = np.r_[z, z[0]]; S = np.arange(len(rx.LV)); r = tdecq.tdecq(lambda d: np.interp((S+d+i0/rx.OS) % len(rx.LV), t, zz), rx.LV, rx.K0, ph, "dj")
        if r: return r
c = D["c"]; V = {"fast": (D, CORN["fast"]), "high OMA c-1 -.17": ({**D, "c": [c[0], -.17, .02, 0.]}, {}), "high OMA c-1 -.20": ({**D, "c": [c[0], -.20, .02, 0.]}, {}), "high OMA CTLE off": ({**D, "c": [c[0], -.17, .02, 0.]}, dict(boost=.02))}; R = {}
with ThreadPoolExecutor(4) as ex:
    for n, P in zip(V, ex.map(lambda v: tran(v[0], dt=.3e-12, **v[1])["P"], V.values())):
        q = o3(P)
        if q is None: print(n, "independent solver did not converge"); continue
        R[n] = [float(q[a]) for a in ("tdecq", "oma_dB", "er")]; print("%-20s TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (n, *R[n], R[n][1]-R[n][0]), flush=True)
json.dump(R, open("../results/official2.json", "w"), indent=1)
