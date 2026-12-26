"""independent TDECQ helper"""
import json, warnings; warnings.filterwarnings('ignore'); from final import *
def o3(P):
    import tdecq
    for ph in (np.linspace(-.3, .3, 7), np.linspace(-.2, .2, 9), np.linspace(-.12, .12, 7), np.linspace(-.35, .05, 9)):
        z = np.fft.irfft(np.fft.rfft(P)*tdecq.rx(rx.FR, rx.BAUD), rx.N); i0 = int(np.argmax(np.fft.irfft(np.fft.rfft(z)*rx.LC, rx.N))); t = np.arange(rx.N+1)/rx.OS; zz = np.r_[z, z[0]]; S = np.arange(len(rx.LV)); r = tdecq.tdecq(lambda d: np.interp((S+d+i0/rx.OS) % len(rx.LV), t, zz), rx.LV, rx.K0, ph, "dj")
        if r: return r
