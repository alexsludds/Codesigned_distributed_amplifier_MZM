#!/bin/bash
# all checks of version 6 as drawn, three independent lanes of two jobs; a finished part is not repeated. v6run.sh
export OMP_NUM_THREADS=1 FTX=70e9; P="nice $HOME/eda/venv/bin/python"; R=../results
part() { o=$1; shift; [ -f $R/$o.done ] || { "$@" > $R/$o.txt 2>&1 && touch $R/$o.done; }; }
(NP=2 part v6_corners_0 $P v4chk.py asbuilt corners 0 2; NP=2 part v6_nominal $P v4chk.py asbuilt nominal; NP=2 part v6_taps $P tapscan.py) &
(NP=2 part v6_corners_1 $P v4chk.py asbuilt corners 1 2; PATSEED=1 part v6_pattern1 $P v4chk.py asbuilt pattern; PATSEED=2 part v6_pattern2 $P v4chk.py asbuilt pattern; FTX=55e9 part v6_ftx55 $P v4chk.py asbuilt pattern; part v6_eyes $P eyes.py run v6) &
(NP=2 part stability_v6 $P stabab.py asbuilt; NP=2 part v6_mirror $P v4chk.py asbuilt mirror) &
wait; ls $R/*.done
