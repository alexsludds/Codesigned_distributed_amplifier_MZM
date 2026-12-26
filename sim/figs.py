"""Response with the CTLE bias off / half / on: docs/response.png. Eyes: eyes.py"""
import json, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from final import *
D = asbuilt(); ink, mut = "#191919", "#666666"; plt.rcParams.update({"font.size": 10, "font.family": "Helvetica", "text.color": ink, "axes.labelcolor": mut, "xtick.color": mut, "ytick.color": mut, "axes.edgecolor": "#cccccc"})
fig, a = plt.subplots(figsize=(7.5, 3.9))
for (n, bo), c in zip((("CTLEs off", .02), ("CTLEs half bias", .5), ("CTLEs on", 1.)), ("#f47230", "#00b894", "#257de0")): f, e, s, _, _ = ac(D, fmax=80e9, n=80, boost=bo); y = 20*np.log10(abs(e/e[0])); a.plot(f/1e9, y, color=c, lw=2, label=n)
a.axvline(53.1, color=mut, lw=1, ls=(0, (3, 4))); a.text(54, .35, "Nyquist 53 GHz", color=mut, fontsize=9); a.set(xlim=(0, 80), ylim=(-12, 1), xlabel="Frequency (GHz)", ylabel="Driver input to light (dB)"); a.grid(axis="y", color="#e8e8e8"); a.legend(frameon=False, loc="lower left"); a.set_title("Electro-optic response, transistor level, as drawn", loc="left", fontsize=11, color=ink)
[a.spines[k].set_visible(False) for k in ("top", "right")]; plt.tight_layout(); plt.savefig(H+"/../docs/response.png", dpi=150)
