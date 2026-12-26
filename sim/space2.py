import full; from space import *
C = {**B, **sp((1.4, 1.2, 1., .8, .6))}; NSb = lambda f, b: dict(Cz=[c*(f if k < NS else b) for k, c in enumerate(B["Cz"])]); full.D = C; print("Cc %.1f fF" % (C["Cc"]*1e15), "Czb", [round(c*1e15) for c in C["Cz"][NS:]], "taps", np.round(C["c"], 3), "off", C["off"])
if __name__ == "__main__":
    full.show({"chirp": {}, "Cc x2": dict(Cc=2*C["Cc"]), "Cc x2.5, Czb x2": dict(Cc=2.5*C["Cc"], **NSb(1, 2)), "gap 100": dict(gst=100.), "gap 100, Cc x2": dict(gst=100., Cc=2*C["Cc"]), "gap 150, Cc x1.5": dict(gst=150., Cc=1.5*C["Cc"]), "gap 100, Cc x2, NJ x.85": dict(gst=100., Cc=2*C["Cc"], NJ=.85*C["NJ"]), "gap 100, Cc x2, head Cz x1.3": dict(gst=100., Cc=2*C["Cc"], **NSb(1.3, 1)), "gap 200, Cc x1.5": dict(gst=200., Cc=1.5*C["Cc"])}, 5)
