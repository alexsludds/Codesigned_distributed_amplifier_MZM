#!/bin/bash
# the tables drc_full.sh had not reached, plus density
D=$(cd "$(dirname "$0")" && pwd); export PDK_ROOT=${PDK_ROOT_IHP:-$HOME/eda/IHP-Open-PDK} PDK=ihp-sg13g2 PATH=$D/klbin:$PATH; R=$PDK_ROOT/ihp-sg13g2/libs.tech/klayout/tech/drc; T=""
nice -n 10 "$HOME/eda/venv/bin/python" $R/run_drc.py --path="$D/out/eic_fill.gds" --topcell=codesign_da_eic --run_dir="$D/out/drcdens" --run_mode=flat --mp=1 --density_thr=2 --density_only > "$D/out/drcdens.log" 2>&1
