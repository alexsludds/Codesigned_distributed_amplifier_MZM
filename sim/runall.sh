#!/bin/bash
# all checks of the silicon design as drawn, three independent lanes of two jobs; a finished part is not repeated. runall.sh
export OMP_NUM_THREADS=1 FTX=70e9; P="nice $HOME/eda/venv/bin/python"; R=../results
part() { o=$1; shift; [ -f $R/$o.done ] || { "$@" > $R/$o.txt 2>&1 && touch $R/$o.done; }; }
(NP=2 part si_corners_0 $P linkchk.py asbuilt corners 0 2; NP=2 part si_nominal $P linkchk.py asbuilt nominal; NP=2 part si_taps $P tapscan.py) &
(NP=2 part si_corners_1 $P linkchk.py asbuilt corners 1 2; PATSEED=1 part si_pattern1 $P linkchk.py asbuilt pattern; PATSEED=2 part si_pattern2 $P linkchk.py asbuilt pattern; FTX=55e9 part si_ftx55 $P linkchk.py asbuilt pattern; part si_eyes $P eyes.py run si) &
(NP=2 part si_stability $P stabab.py asbuilt; NP=2 part si_mirror $P linkchk.py asbuilt mirror) &
wait; ls $R/*.done
