"""design.json for the layout generators: mk2.py results/D_xxx.json (transistor-level design file); damping resistors as drawn, tail degeneration re-centred"""
import sys, json, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../sim"); import deck
D = json.load(open(sys.argv[1])); D.update(Rbk=20., Rz=max(D["Rz"], 20.)); D, r = deck.calib(D); json.dump(D, open(H+"/design.json", "w"), indent=1); print(D["nx1"], D["pitch"], D["VTT"], r["I"].round(4), "supply currents", r["itt"], r["icas"], r["ibb"])
