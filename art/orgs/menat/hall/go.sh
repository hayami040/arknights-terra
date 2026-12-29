#!/bin/sh
# 渲一张再调色：go.sh 输出名 day|night 曝光 [hall.sh 的其他参数]
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../../.." && pwd)"; n=$1; m=$2; e=$3; shift 3; "$HERE/hall.sh" "$n" "$m" "$@" && "$ROOT/art/r.sh" "$HERE/tone.py" "$ROOT/out/orgs/menat/hall/$n.npy" "$ROOT/out/orgs/menat/hall/$n.jpg" "$e"
