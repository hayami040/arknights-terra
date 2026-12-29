#!/bin/sh
# 占一个渲染的位子，把几档接着渲完，再一档一档上色。机器上排队的人多时，比一档排一次快得多。
# 用法：art/near/_autonomy/batch.sh 2 3 4 …        地形要先造好（go.sh _autonomy ground --tag N --w 3200）
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; cd "$ROOT" || exit 1
B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"
for t in "$@"; do art/near/common/go.sh _autonomy ground --tag "$t" --w 3200 || exit 1; done
( . art/near/common/queue.sh; take big 3 || exit 3
  for t in "$@"; do "$B" -b --factory-startup --python-exit-code 1 --python "$HERE/scene.py" -- _autonomy --tag "$t" --w 3200 --samples 64 > "out/near/_autonomy/batch_$t.log" 2>&1 || { grep -A12 -E 'Traceback|Error' "out/near/_autonomy/batch_$t.log"; exit 1; }; echo "渲好 $t $(date +%H:%M)"; done ) || exit 1
for t in "$@"; do art/near/common/go.sh _autonomy paint --tag "$t" --w 3200 | tail -1; done; echo 这批跑完了
