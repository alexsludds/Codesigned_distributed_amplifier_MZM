#!/bin/bash
# every picture at full size, then the small copies for the README. all.sh
cd "$(dirname "$0")/.." && R="nice $HOME/eda/blender/bin/python render/scene.py layout/out/pic.gds layout/out/eic.gds"
for v in undercut bond cell hbt hero end; do $R render/${v}_v6.png $v 160 2560 2>&1 | grep -E "rendered|Error"; done
for v in hero end; do BOND=1 $R render/${v}_bonded_v6.png $v 160 2560 2>&1 | grep -E "rendered|Error"; done
for f in render/*_v6.png; do n=${f##*/}; sips -s format jpeg -s formatOptions 85 -Z 1600 "$f" --out docs/renders/${n%_v6.png}.jpg >/dev/null; done
