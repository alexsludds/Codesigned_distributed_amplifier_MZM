#!/bin/bash
# fast-model runs with cross capacitors: zrun.sh GENS "tag:pattern(ls = line sensing):start:AB:seed:ITOT:NB:extra env" ...
export OMP_NUM_THREADS=1 CHK=1 MMAX=1.34 RBS=4 S11T=-13 LJMAX=6500 S0=${S0:-.05} WT=1.1 LXMAX=8 PMAX=250 FW=.03 UC=.8 NP=${NP:-2} CORR=${CORR:-../data/corr_zb_0.npy}; G=$1; shift
for a in "$@"; do
  IFS=: read t f s b r i n x <<< "$a"; if [ "$f" = ls ]; then f=; fi
  env BMIN=.33 $x ITOT=$i FF=$f AB=$b nice -n 10 "$HOME/eda/venv/bin/python" ctle.py $t $r $G $n 0 $s > ../results/$t.log 2>&1 &
done
wait; for a in "$@"; do tail -n 1 ../results/${a%%:*}.log; done
