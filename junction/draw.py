"""Picture of the junction as drawn (mask recipe in junction.json, body dose scale from layout/design.json): docs/junction.png"""
import sys, json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LinearSegmentedColormap
from optj import *; from pn import *; import pn
B = json.load(open(H+"/junction.json"))["recipe"]; js = json.load(open(H+"/../layout/design.json"))["js"]; hs, h1, d1, d2, hw = B["hs"], B["h1"], B["d1"], B["d2"], B["W"]/2
import os; os.environ["W"], os.environ["HS"] = str(B["W"]), str(hs); from optj2 import imp2, geo2; g = geo2(B, True); I = imp2(B, js)
Nd, Na = doping(g, I); w = modew(g)/np.maximum(g.vol.ravel(), 1e-9); w = w.reshape(g.nx, g.nz); net = np.where(g.vol > 0, Nd-Na, np.nan); s = np.sign(net)*np.clip(np.log10(np.maximum(abs(net), 1e15))-15, 0, 5.5)
n, p, psi = carriers(g, Nd, Na, 1.2); n, p = n.reshape(g.nx, g.nz), p.reshape(g.nx, g.nz); fr = np.where(g.vol > 0, (n+p)/np.maximum(abs(Nd-Na), 1e15), np.nan)
ink, mut = "#191919", "#666666"; plt.rcParams.update({"font.size": 10, "font.family": "Helvetica", "text.color": ink, "axes.labelcolor": mut, "xtick.color": mut, "ytick.color": mut, "axes.edgecolor": "#cccccc"})
cm = LinearSegmentedColormap.from_list("d", ["#a8431a", "#f47230", "#fbd3bf", "#f1f1f1", "#bcd8f8", "#257de0", "#12498a"]); fig, a = plt.subplots(figsize=(11, 3.1)); im = a.pcolormesh(g.x*1e3, g.z*1e3, s.T, cmap=cm, vmin=-5.5, vmax=5.5, shading="gouraud")
a_, b_ = 1e3*hw, 1e3*(hw+d1); xs = [-1150, -b_, -b_, -a_, -a_, a_, a_, b_, b_, 1150]; zs = [1e3*h1, 1e3*h1, 1e3*hs, 1e3*hs, 220, 220, 1e3*hs, 1e3*hs, 1e3*h1, 1e3*h1]; a.plot(xs, zs, color=ink, lw=1.2); a.plot([-1150, 1150], [0, 0], color=ink, lw=1.2); m = abs(g.x) < .6
a.contour(g.x[m]*1e3, g.z*1e3, np.where(g.vol[m] > 0, fr[m], 1).T, levels=[.5], colors=[ink], linewidths=1.6, linestyles="--"); 
c = a.contour(g.x*1e3, g.z*1e3, (w/w.max()).T, levels=[.1, .5], colors="#00866b", linewidths=1.2)
for x, t in ((-480, "P+"), (480, "N+"), (-1050, "P++"), (1050, "N++")): a.text(x, 1e3*h1+10 if abs(x) > 900 else 1e3*hs+10, t, ha="center", color=ink)
a.text(-120, 232, "P body", ha="center", color=ink); a.text(130, 232, "N body", ha="center", color=ink)
a.set(xlim=(-1150, 1150), ylim=(-8, 262), xlabel="Distance from the rib centre (nm)", ylabel="Height (nm)"); [a.spines[q].set_visible(False) for q in ("top", "right")]; cb = fig.colorbar(im, ax=a, pad=.015, ticks=[-5, -3, 0, 3, 5]); cb.ax.set_yticklabels(["P 1e20", "P 1e18", "", "N 1e18", "N 1e20"]); cb.outline.set_visible(False)
a.set_title("Net doping (cm$^{-3}$). Dashed: depletion edge at 1.2 V. Green: optical mode at 10 % and 50 %", loc="left", fontsize=10.5); plt.tight_layout(); plt.savefig(H+"/../docs/junction.png", dpi=170)
i = g.nz//2; j = np.argmin(abs(g.z-.11)); print("peak body doping in the rib: P %.2g, N %.2g" % ((Na-Nd)[abs(g.x) < .2].max(), (Nd-Na)[abs(g.x) < .2].max())); q = np.flatnonzero(abs(g.x) < .21); print("depleted width at mid height %.0f nm" % (1e3*(g.x[q][fr[q, j] < .5].max()-g.x[q][fr[q, j] < .5].min()) if (fr[q, j] < .5).any() else 0))
