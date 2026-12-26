"""line tables over rail width w, light gap g and stub depth d for each surrounding -> data/lt_line.json. tables.py SHARD OF"""
import sys, json, itertools, em; from em import *; os.makedirs(H+"/data", exist_ok=True)
W, GL, DL, EN = (10., 16., 24., 36.), (4.5, 5.5, 7., 9.), (0., 2., 5.), ("span", "slot", "head", "open")
if __name__ == "__main__":
    a, n = int(sys.argv[1]), int(sys.argv[2])
    J = list(itertools.product(EN, W, GL, DL))[a::n]; json.dump([line(w=w, g=g, d=d, G=30., env=e) for e, w, g, d in J], open(H+"/data/lt_%d.json" % a, "w"))
