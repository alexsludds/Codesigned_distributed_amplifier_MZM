#!/bin/bash
# final DRC: every table on the full filled chip except metal1 / metaln, which drc_win.py runs on overlapping windows
D=$(cd "$(dirname "$0")" && pwd); export PDK_ROOT=${PDK_ROOT_IHP:-$HOME/eda/IHP-Open-PDK} PDK=ihp-sg13g2 PATH=$D/klbin:$PATH; T=""; R=$PDK_ROOT/ihp-sg13g2/libs.tech/klayout/tech/drc
for t in $(grep -o "TABLES.include?('[a-z0-9]*')" -rh $R/rule_decks | sed "s/.*('//;s/')//" | sort -u | grep -vE '^(metal1|metaln|main|sg13g2_maximal)$'); do T="$T --table=$t"; done; for t in offgrid angle forbidden pin; do case "$T" in *"=$t"*) ;; *) T="$T --table=$t";; esac; done
nice -n 10 "$HOME/eda/venv/bin/python" $R/run_drc.py --path="$D/out/eic_fill.gds" --topcell=codesign_da_eic --run_dir="$D/out/drcfull" --run_mode=flat --mp=2 --density_thr=2 $T > "$D/out/drcfull.log" 2>&1
