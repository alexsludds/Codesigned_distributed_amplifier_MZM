#!/bin/bash
# antenna rules on the filled chip
D=$(cd "$(dirname "$0")" && pwd); export PDK_ROOT=${PDK_ROOT_IHP:-$HOME/eda/IHP-Open-PDK} PDK=ihp-sg13g2 PATH=$D/klbin:$PATH
nice -n 10 "$HOME/eda/venv/bin/python" $PDK_ROOT/ihp-sg13g2/libs.tech/klayout/tech/drc/run_drc.py --path="$D/out/eic_fill.gds" --topcell=codesign_da_eic --run_dir="$D/out/drcant" --run_mode=flat --mp=1 --antenna_only > "$D/out/drcant.log" 2>&1
