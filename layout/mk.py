"""design.json for the layout generators from the transistor-level result: mk.py TAG (results/TAG.json written by sim/polish.py); tail degeneration re-centred"""
import sys, json, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H+"/../sim"); import deck
D = json.load(open(H+f"/../results/{sys.argv[1]}.json"))["D"]; D, r = deck.calib(D); json.dump(D, open(H+"/design.json", "w"), indent=1); print({k: v for k, v in D.items()}, r["I"].round(4))
