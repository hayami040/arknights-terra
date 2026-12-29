#!/bin/bash
# 画.sh [件…]：搭好、拍、转成铅笔稿。不写就是全部十五件。试看加 TRY=1（小图）。出到 out/orgs/curia/things/，进网页用 pack_things.py
cd "$(dirname "$0")/../../../.." || exit 1
B="$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender"; T=art/orgs/curia/things; O=out/orgs/curia/things; mkdir -p "$O/raw"
ALL=(pope velliv lemuen spuria amos executor fiammetta enforcer insider mostima oren mixer andoain parents bettoni); [ $# = 0 ] || ALL=("$@")
if [ -n "$TRY" ]; then W=1500; N=16; L=1000; else W=3000; N=64; L=1600; fi
one() { "$B" -b --factory-startup --python "$T/things.py" -- "$1" "$PWD/$O/raw" $W $N 2>&1 | grep -E '拍好|Error|error|line [0-9]' ; uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless --with openexr python -I "$T/pencil.py" "$O/raw/$1" "$O" $L; }
export -f one; export B T O W N L; printf '%s\n' "${ALL[@]}" | xargs -P 4 -I{} bash -c 'one {}'
