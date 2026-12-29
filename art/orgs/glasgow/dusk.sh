#!/bin/sh
# 黄昏的钢梁从头出一遍：art/orgs/glasgow/dusk.sh [宽，默认 3200] [采样，默认 64]。看 out/orgs/glasgow/dusk/dusk.png
cd "$(dirname "$0")/../../.." || exit 1; O=out/orgs/glasgow/dusk; mkdir -p $O; [ -f $O/rust.png ] || art/r.sh art/orgs/glasgow/dusk_look.py rust || exit 1
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/glasgow/dusk.py -- "${1:-3200}" "${2:-64}" > $O/dusk.log 2>&1 || { grep -A12 -E 'Traceback|Error' $O/dusk.log | head -20; exit 1; }
grep 出图 $O/dusk.log; art/r.sh art/orgs/glasgow/dusk_look.py look $O
