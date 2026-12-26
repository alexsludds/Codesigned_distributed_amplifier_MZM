#!/bin/bash
# embedded designs: junction from the first pillar to just past the last one; length, cell size, spacing, degeneration and peaking free along the line
export OMP_NUM_THREADS=1 NP=4 SP='{"pitch":[165,1100],"gp":[-1.6,1.6],"re1":[-1.2,1.2],"cz1":[-1.9,1.9],"Ltail":[40,1200],"F0":[0.6,0.93],"F1":[0.6,0.93],"lx":[0,600],"mx":[0,0.5],"NJ":[0.08,1.0],"Rh":[12,900],"w0":[8,56],"w1":[8,56]}'
for n in 6 8 10; do nohup ~/eda/venv/bin/python opt.py co+ e$n 8$n 160 100 1.5 "{\"N\":$n,\"xe\":0,\"cov\":100}" > ../results/o_e$n.log 2>&1 & done
