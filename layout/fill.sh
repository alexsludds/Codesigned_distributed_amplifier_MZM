#!/bin/bash
# PDK Activ / GatPoly / metal fill (official macros) with the native KLayout: fill.sh in.gds out.gds
D=$(cd "$(dirname "$0")" && pwd); export PDK_ROOT=${PDK_ROOT_IHP:-$HOME/eda/IHP-Open-PDK} PDK=ihp-sg13g2; unset KLAYOUT_PATH; export KLAYOUT_HOME=$(mktemp -d)
/Applications/KLayout/klayout.app/Contents/MacOS/klayout -zz -r "$D/filler.rb" -rd output_file="$D/out/$2" "$D/out/$1" && "$HOME/eda/venv/bin/python" "$D/actfill.py" "$2"
