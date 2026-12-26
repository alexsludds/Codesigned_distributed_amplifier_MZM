#!/bin/bash
# space-mapping loop for the undercut / new junction design: uloop.sh PREFIX START NB ITER GENS ; low priority, NP workers
export OMP_NUM_THREADS=1 ITOT=${ITOT:-.12} WT=${WT:-1.1} BMIN=${BMIN:-.33} LXMAX=8 PMAX=${PMAX:-250} FW=.03 S0=${S0:-.05} UC=.8; P="nice -n 10 $HOME/eda/venv/bin/python"; c=$2
for i in $(seq 1 $4); do C=../data/corr_$1_$((i-1)).npy; [ -f $C ] && export CORR=$C || unset CORR; $P ctle.py $1$i $((60+i)) $5 $3 0 $c | tail -1; c=$1$i; S0=.03; $P smap.py $c $1_$i; done; echo done
