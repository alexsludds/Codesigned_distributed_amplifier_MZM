from optj import *
import optj
for nj in (1., .27):                                                             # the junction used so far: old table, local slope at 1.4 V
    vp = np.interp(1.4, [0, 1, 2, 3], np.array([.75, 1.02, 1.26, 1.56])*1.5/1.56); k = np.pi/(vp*10)*nj**.5; C = 325*(1+1.4/.9)**-.304*nj**.5; al = 14.4*nj; print("old junction x%.2f: VpiL %.2f C %.0f Rs %.1f loss %.1f+passive  aVL %.1f CVL %.0f" % (nj, vp/nj**.5, C, 2.1/nj, al, al*vp/nj**.5, C*vp/nj**.5)); T0 = {q: np.array([b[q] for b in BR]) for q in T}
    for nm, t, ap in (("old line, 2 dB/cm", T0, 2.), ("old line, 0.5 dB/cm", T0, .5), ("undercut, 0.5 dB/cm", T, .5)): print("   %-22s score %.2f L %.1f w %d phase %.2f loss %.2f 53G %.1f dB Z %.0f n %.2f" % (nm, *link(k, C*1e-15, 2.1/nj, al, True, T=t, alp=ap)))
