"""Calibration against the measured 300 mm device of arXiv 2611.35453: 380 nm rib, 70 / 150 / 220 nm stepped slab (trench 500 nm), body 6.7e17 both sides, + 2e19, ++ 1e20, contacts 1000 nm from the rib edge"""
import pn; from pn import *
def paper(g, trench=.5):
    Nd = np.where(g.X > 0, 6.7e17, 0.); Na = np.where(g.X <= 0, 6.7e17, 0.); a = g.W/2+trench; b = g.W/2+.8; Nd = np.where(g.X > a, 2e19, Nd); Na = np.where(g.X < -a, 2e19, Na); return np.where(g.X > b, 1e20, Nd), np.where(g.X < -b, 1e20, Na)
if __name__ == "__main__":
    V = (0., .5, 1., 2., 3., 4., 5., 6.); print("paper: VpiL 0.75 1.02 1.26 1.56 1.78 1.88 1.90 at 0,1,2,3,4,5,6 V (measured 1.50 at 3 V); loss 18.5 stepped, 16.4 plain; C 325 at 0, 200 at 3 V; Rs 2.1")
    for nm, st in (("plain slab", None), ("stepped", (.5, .15, .8))):
        g = Geo(W=.38, hs=.07, step=st, xc=1.19); D_ = paper(g); pn.doping = lambda g_, I: D_; R = evaluate(g, None, Vs=V)
        print(nm, "VpiL", R["VpiL"][[0, 2, 3, 4, 5, 6, 7]].round(2), "loss(0,3)", R["loss"][[0, 4]].round(1), "C(0,1,3,6)", R["C"][[0, 2, 4, 7]].round(0), "Cy(3)", R["Cy"][4].round(0), "Rs(3) %.2f" % R["Rs"][4])
