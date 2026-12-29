#!/bin/bash
# 天使像从头出一遍：塑 → 手 → 搭 → 拍 → 裁成网页用的一层层。用法：art/orgs/curia/出图.sh [塑|拍|裁]，不写就全做。中间图在 out/orgs/curia/v3/（v2/ 是换手以前的）
# 手的模型要先下载，网址见 hands/rig.py
# 电脑空着时全做一遍约一分半；忙的时候自动改成一个一个拍，会慢
set -e
cd "$(dirname "$0")/../../.."
O="$PWD/out/orgs/curia/v3"; mkdir -p "$O"
B="${BLENDER:-$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender}"
if [ -z "$1" ] || [ "$1" = 塑 ]; then
  art/r.sh art/orgs/curia/form.py "$O/form.npz" 4
  HAND=$(ls "$PWD"/references/orgs/curia/人体基础模型_blender官方/*/*.blend)
  "$B" -b --factory-startup --disable-autoexec --python art/orgs/curia/hands/rig.py -- "$HAND" "$O" > "$O/手.log" 2>&1
  OMP_NUM_THREADS=1 art/r.sh art/orgs/curia/hands/pose.py "$O" 1.15 | tee "$O/姿势.log"
  "$B" -b --factory-startup --python art/orgs/curia/statue.py -- "$O/angel.blend" "$O/form.npz" "$O/hands.npz" > "$O/搭.log" 2>&1
fi
if [ -z "$1" ] || [ "$1" = 拍 ]; then
  # 电脑空着就四个进程一起拍；别的会话也在渲（负载高）就一个一个来，不把机器压垮
  N=4; [ "$(sysctl -n vm.loadavg | awk '{print int($2)}')" -gt 25 ] && N=1
  export O B
  printf '%s\n' n_key,n_fill n_hem,n_rim n_back n_gun,n_face | xargs -P $N -I{} sh -c '"$B" -b --factory-startup "$O/angel.blend" --python art/orgs/curia/shoot.py -- "$O" {} 4704 64 > "$O/拍_{}.log" 2>&1'
  ! grep -lE 'Error|Traceback' "$O"/拍_*.log
fi
if [ -z "$1" ] || [ "$1" = 裁 ]; then art/r.sh art/orgs/curia/pack.py "$O"; art/r.sh art/orgs/curia/needles.py "$O"; fi
