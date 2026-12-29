#!/bin/sh
# 远景 C 版：go.sh 输出名 [宽] [采样] [跳过地形]
cd "$(dirname "$0")/../.."; W=${2:-1600}; S=${3:-24}
[ -n "$4" ] || art/r.sh art/c/terra_world_c.py || exit 1
art/render.sh out/tc.npz --w "$W" --samples "$S" --layout art/c/terra_c.json --world out/terra_world_c.npz --nopeople 2>&1 | grep -E 'Error|Trace'
art/r.sh art/c/terra_comp_c.py out/tc.npz "out/_look/$1.png" && ffmpeg -v error -y -i "out/_look/$1.png" -vf "scale='min(1600,iw)':-1" -q:v 3 "out/_look/$1.jpg"
