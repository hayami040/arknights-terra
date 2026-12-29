#!/bin/sh
# 排队拍陶片：art/orgs/athenus/clay/shoot.sh 清单.json
# 每张图单独起一次 Blender：一次拍一串时显存只涨不还（2026-12-29 实测十几张涨到 26 GB，把别的会话都拖停了）
ROOT="$(cd "$(dirname "$0")/../../../.." && pwd)"; cd "$ROOT" || exit 1; . art/near/common/queue.sh; take small 6 || exit 3
n=$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["jobs"]))' "$1"); i=0
while [ "$i" -lt "$n" ]; do
  "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python art/orgs/athenus/clay/shoot.py -- "$1" "$i" 2>&1 | grep -E '^(出图|用处理器)|Error|Traceback|line '
  i=$((i + 1))
done
