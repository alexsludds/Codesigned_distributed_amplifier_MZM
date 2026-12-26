import full; from space2 import *
G = dict(gst=100., Cc=2*C["Cc"])
if __name__ == "__main__":
    full.show({"Cz 1.3": dict(G, **NSb(1.3, 1)), "Cz 1.6": dict(G, **NSb(1.6, 1)), "Cz 2.0": dict(G, **NSb(2., 1)), "Cz 1.6, c1 -.19": dict(G, **NSb(1.6, 1), c=[C["c"][0], -.19, .02, 0.]), "Cz 2.0, c1 -.17": dict(G, **NSb(2., 1), c=[C["c"][0], -.17, .02, 0.]), "Cz 1.6, RE x.85": dict(G, **NSb(1.6, 1), REl=[r*(.85 if k < NS else 1) for k, r in enumerate(C["REl"])])}, 6)
