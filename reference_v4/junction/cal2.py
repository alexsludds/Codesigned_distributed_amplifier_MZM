import pn; from pn import *
def paper(g, dplus):
    Nd = np.where(g.X > 0, 6.7e17, 0.); Na = np.where(g.X <= 0, 6.7e17, 0.); a = g.W/2+dplus; b = g.W/2+.5; Nd = np.where(g.X > a, 2e19, Nd); Na = np.where(g.X < -a, 2e19, Na); return np.where(g.X > b, 1e20, Nd), np.where(g.X < -b, 1e20, Na)
for d in (.10, .14, .18, .22, .26, .30):
    g = Geo(W=.38, hs=.07, step=(.5, .22, .6), xc=1.19); D_ = paper(g, d); pn.doping = lambda g_, I: D_; R = evaluate(g, None, Vs=(0., 1., 2., 3., 4.)); print("N+/P+ %.2f um from the rib: VpiL(1,2,3) %s loss(0,3) %s C(0,3) %s Rs(3) %.2f" % (d, R["VpiL"][1:4].round(2), R["loss"][[0, 3]].round(1), R["C"][[0, 3]].round(0), R["Rs"][3]))
