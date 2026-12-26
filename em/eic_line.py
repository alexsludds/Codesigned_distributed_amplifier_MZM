"""EIC input pair: two TopMetal2 lines at +/-30 um over solid Metal1, odd mode, per side; table over line width."""
import sys, os, json, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from ms2d import rlgc, modes
o = []
for w in (2., 2.5, 3., 4., 5., 7., 9., 12.):
    C, L, Rdc, Rs = rlgc([(-30-w/2, -30+w/2, "TM2"), (30-w/2, 30+w/2, "TM2")], 1.46, xmax=150); zo, _, Lo, Co = modes(C, L); o.append(dict(w=w, L=Lo, C=Co, Rdc=Rdc[0], R30=Rs[0, 0]-Rs[0, 1])); print(w, "L %.3f nH/mm C %.1f fF/mm Z %.0f Rdc %.1f R30 %.1f ohm/mm" % (Lo*1e6, Co*1e12, zo, Rdc[0]/1e3, o[-1]["R30"]/1e3))
json.dump(o, open(H+"/../data/eic_line.json", "w"), indent=1)
