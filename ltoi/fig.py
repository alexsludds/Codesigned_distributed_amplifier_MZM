"""Pictures of the layout: fig.py OUTDIR PICDIR"""
import sys, json, klayout.db as db, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection; from matplotlib.patches import Patch
O, D = sys.argv[1:3]; l = db.Layout(); l.read(O+"/pic.gds"); t = l.top_cell(); Q = json.load(open(O+"/pic.json")); xe = Q["xe"]
ST = [("M1", (20, 0), "#e3b23c", .75, "Metal1"), ("SLAB", (3, 10), "#9ec5e8", .8, "tantalate slab"), ("RIDGE", (2, 10), "#1f5fa8", 1, "light guide"), ("HRL", (23, 0), "#7a3b9a", .9, "resistor / heater"), ("M2", (22, 0), "#c8553d", .42, "Metal2"), ("UBM", (100, 0), "#333333", .85, "copper pillar")]
def draw(ax, x0, y0, x1, y1, asp="equal"):
    w = db.Region(db.DBox(x0, y0, x1, y1).to_itype(.001))
    for _, ly, c, a, _n in ST:
        r = db.Region(t.begin_shapes_rec_overlapping(l.layer(*ly), db.DBox(x0, y0, x1, y1))).merged() & w; P = [[(p.x*1e-3, p.y*1e-3) for p in q.each_point_hull()] for q in r.decompose_trapezoids_to_region().each()]; ax.add_collection(PolyCollection(P, facecolors=c, alpha=a, linewidths=0))
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(asp); ax.set_ylabel("y (um)")
f, A = plt.subplots(2, 1, figsize=(15, 7.2), height_ratios=[1, 2.1]); draw(A[0], Q["box"][0], Q["box"][1], Q["box"][2], Q["box"][3], "auto"); b = json.load(open("driver/layout/out/eic.json"))["box"]; A[0].add_patch(plt.Rectangle((b[0], -b[3]), b[2]-b[0], b[3]-b[1], fill=False, ec="k", ls="--", lw=1.2)); A[0].text(b[0]+60, -b[3]+25, "driver chip", fontsize=9); A[0].set_title("Whole chip (height stretched)", fontsize=11, loc="left")
draw(A[1], -820, -420, 1000, 420); A[1].set_title("Light and signal input, first head cells", fontsize=11, loc="left"); A[1].set_xlabel("x (um)"); A[1].legend(handles=[Patch(fc=c, alpha=a, label=n) for _, _, c, a, n in ST], loc="lower left", fontsize=8, ncol=2); plt.tight_layout(); plt.savefig(D+"/layout_overview.png", dpi=130); plt.close()
f, A = plt.subplots(1, 2, figsize=(15, 6)); draw(A[0], 600, -160, 960, 160); A[0].set_title("Head cells 4 and 5: pillars, rails, light, supply leads", fontsize=11, loc="left"); draw(A[1], xe-150, -420, xe+1500, 420); A[1].set_title("End: terminations, heaters, combiner", fontsize=11, loc="left"); [a.set_xlabel("x (um)") for a in A]; plt.tight_layout(); plt.savefig(D+"/layout_detail.png", dpi=130)
