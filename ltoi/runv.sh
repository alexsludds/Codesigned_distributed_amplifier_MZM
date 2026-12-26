#!/bin/bash
# all checks of one design, six jobs at a time (driver v5, see DRV in lt.py): runv.sh data/fz.json
export OMP_NUM_THREADS=1; P="nice -n 8 $HOME/eda/venv/bin/python"; D=$1
(FTX=55e9 $P verify.py $D nominal 0 1 > data/o_n55.log; PATSEED=1 $P verify.py $D nominal 0 1 > data/o_p1.log; PATSEED=2 $P verify.py $D nominal 0 1 > data/o_p2.log; $P verify.py $D nominal 0 1 > data/o_n70.log) 2>&1 &
for s in 0 1 2 3; do ($P verify.py $D corners $s 4 > data/o_c$s.log 2>&1; $P verify.py $D stab $s 4 > data/o_s$s.log 2>&1) & done
wait
