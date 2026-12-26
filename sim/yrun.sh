#!/bin/bash
# feed-forward station runs: yrun.sh GENS "tag:pattern:start:AB:seed" ...   one worker each
export OMP_NUM_THREADS=1 CHK=1 MMAX=1.34 RBS=4 S11T=-13 ITOT=${ITOT:-.15} LJMAX=6500 S0=${S0:-.05} WT=1.1 BMIN=.33 LXMAX=8 PMAX=250 FW=.03 UC=.8 NP=1 CORR=${CORR:-../data/corr_wb_1.npy}; G=$1; shift
for a in "$@"; do IFS=: read t f s b r <<< "$a"; FF=$f AB=$b nice -n 10 "$HOME/eda/venv/bin/python" ctle.py $t $r $G ${NB:-4} 0 $s > ../results/$t.log 2>&1 & done; wait; tail -n 1 -q $(for a in "$@"; do echo ../results/${a%%:*}.log; done)
