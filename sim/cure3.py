from stab import *; from final import asbuilt; D = asbuilt(); B = D["pitch"][0]
V = {"uniform": [249]*5, "uniform 200": [200]*5, "uniform 170": [170]*5, "gradient -25%..+25%": [187, 218, 249, 280, 311], "alternate 170/330": [170, 330, 170, 330, 170], "alternate 170/280": [280, 170, 280, 170, 280], "shuffled": [170, 260, 200, 330, 230], "pairs 165/250": [165, 250, 165, 250, 165]}
S = dict(FAST, Rcb=3.); T = dict(FAST, Rcb=3., Lcb=8e-12, Lgnd=5e-12)
def f(v): E = {**D, "pitch": V[v], "Rbs": 0.}; return [kick(E, "dm", 2.5e-9, **k) for k in (S, T)], score(tran(E, Rcb=2.)["P"])
if __name__ == "__main__":
    with ThreadPoolExecutor(7) as ex:
        for v, (r, s) in zip(V, ex.map(f, V)): print("%-22s" % v, " ".join("| %s 1ns %.3f end %.4f mV %.0f GHz" % (m, q[1]*1e3, q[3]*1e3, fr) for m, (q, fr, _) in zip(("Rcb3", "stress"), r)), {k: round(float(z), 2) for k, z in s.items()}, flush=True)
