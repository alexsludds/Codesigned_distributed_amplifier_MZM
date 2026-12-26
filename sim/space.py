import full, off2, json, sys; from off2 import *
B = json.load(open("../results/D_fd1.json")); NS = B["NS"]; H_ = B["pitch"][:NS-1]; T = sum(B["pitch"][NS-1:])+B["Ltail"]
for k, v in dict(Rbs=4., Rbk=20.).items(): B[k] = v
B["Rz"] = max(B["Rz"], 20.); full.D = B; print("fd1: NJ %.3f" % B["NJ"], B["pitch"][NS-1:], round(B["Ltail"]), "total", round(T), "Rz", B["Rz"])
def sp(r): r = np.array(r, float); r = r/r.sum()*T; return dict(pitch=H_+[round(x) for x in r[:4]], Ltail=float(r[4]))
A = json.load(open("../results/D_geoA.json")); A.update(Rbs=4., Rbk=20., Rz=20.); A.update(json.load(open("../results/tx.json")))
if __name__ == "__main__":
    full.show({"gapped design, same loss rule": A, "full, as optimised (illegal 324)": {}, "full, even": sp((1, 1, 1, 1, 1)), "full, chirp down 1.4..0.6": sp((1.4, 1.2, 1., .8, .6)), "full, chirp up 0.6..1.4": sp((.6, .8, 1., 1.2, 1.4)), "full, chirp down 1.2..0.8": sp((1.2, 1.1, 1., .9, .8)), "full, uneven legal": sp((1109, 470, 800, 900, 900))}, 4)
