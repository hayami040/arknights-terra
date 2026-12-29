#!/bin/sh
# 看一座城：art/near/city.sh 代号 官方图 输出文件夹 名字
cd "$(dirname "$0")/../.."; mkdir -p "$3"; art/near/render.sh "$3/$4.npz" art/near/yan_c.json --w 1400 --samples 24 --only "$1" > "$3/$4.log" 2>&1 || { grep -A12 -E 'Traceback|Error' "$3/$4.log"; exit 1; }
W=$(grep '放大' "$3/$4.log" | sed 's/.*宽 //; s/ 像素.*//'); grep '放大' "$3/$4.log"; art/r.sh art/near/city_look.py "$3/$4.npz" "$2" "$3/$4.jpg" "$W"
