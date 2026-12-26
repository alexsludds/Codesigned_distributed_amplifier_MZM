"""independent TDECQ code on several waveforms: CTLE bias off / half / on, slow, fast corner"""
from final import *; import tdecq, warnings; warnings.filterwarnings("ignore"); D = asbuilt()
def o(P): z = np.fft.irfft(np.fft.rfft(P)*tdecq.rx(rx.FR, rx.BAUD), rx.N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*rx.LC, rx.N))); t = np.arange(rx.N+1)/rx.OS; zz = np.r_[z, z[0]]; S = np.arange(len(rx.LV)); return tdecq.tdecq(lambda d: np.interp((S+d+i0/rx.OS) % len(rx.LV), t, zz), rx.LV, rx.K0, np.linspace(-.3, .3, 7), "dj")
if __name__ == "__main__":
  V = {"CTLE off": dict(boost=.02), "CTLE half": dict(boost=.5), "CTLE on": {}, "slow": CORN["slow"], "fast": CORN["fast"]}; R = {}
  with ThreadPoolExecutor(5) as ex:
      for n, r in zip(V, ex.map(lambda k: tran(D, dt=.3e-12, **k)["P"], V.values())): q = o(r); R[n] = [float(q[a]) for a in ("tdecq", "oma_dB", "er")]; print("%-10s TDECQ %.2f OMA %.2f ER %.2f OMA-TDECQ %.2f" % (n, *R[n], R[n][1]-R[n][0]), flush=True)
  json.dump(R, open("../results/official.json", "w"), indent=1)
