#!/bin/bash
# space-mapping loop: loop.sh PREFIX START NB ITER GENS
export OMP_NUM_THREADS=1 ITOT=.12 BMIN=.33 LXMAX=8 PMAX=250 FW=.1 S0=.03; P=~/eda/venv/bin/python; c=$2
$P smap.py $c $1_0
for i in $(seq 1 $4); do CORR=../data/corr_$1_$((i-1)).npy $P ctle.py $1$i $((40+i)) $5 $3 0 $c | tail -1; c=$1$i; $P smap.py $c $1_$i; done
echo done
