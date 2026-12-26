#!/bin/bash
# official IHP DRC and LVS decks with the native KLayout. usage: verify.sh in.gds [drc|lvs|all]
D=$(cd "$(dirname "$0")" && pwd); G=$1; W=${2:-all}; export PDK_ROOT=${PDK_ROOT_IHP:-$HOME/eda/IHP-Open-PDK} PDK=ihp-sg13g2; export PATH=/Applications/KLayout/klayout.app/Contents/MacOS:$PATH
KT=$PDK_ROOT/ihp-sg13g2/libs.tech/klayout/tech; PY=$HOME/eda/venv/bin/python
if [ "$W" != lvs ]; then rm -rf "$D/out/drc"; "$PY" "$KT/drc/run_drc.py" --path="$D/out/$G" --topcell=codesign_da_eic --run_dir="$D/out/drc" --run_mode=flat --density_thr=3 --mp=${DRCMP:-2} ${DRCOPT:-} > "$D/out/drc.log" 2>&1 & fi
if [ "$W" != drc ]; then for m in ${LVSMODE:-flat deep}; do rm -rf "$D/out/lvs_$m"; "$PY" "$KT/lvs/run_lvs.py" --layout="$D/out/$G" --netlist="$D/out/eic.cdl" --topcell=codesign_da_eic --run_dir="$D/out/lvs_$m" --run_mode=$m > "$D/out/lvs_$m.log" 2>&1 & done; fi          # both modes; run it on eic_fill.gds, fill can break devices
wait
