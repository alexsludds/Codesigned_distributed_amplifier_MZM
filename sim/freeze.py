from space3 import *
D = {**C, **G, **NSb(2., 1)}; D["REl"] = [min(r, 36. if n >= 9 else 45.) if k < NS else r for k, (r, n) in enumerate(zip(D["REl"], D["nx1"]))]; D["cst"] = 60.; D = calib(D)[0]; json.dump(D, open("../layout/design.json", "w"), indent=1); json.dump(dict(c=D["c"], off=D["off"]), open("../results/tx.json", "w")); print(D["pitch"], D["Ltail"], D["NJ"], D["nx1"], D["VTT"])
