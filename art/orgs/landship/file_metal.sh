#!/bin/sh
# 渲回形针和笔，再转成网页用的 webp
cd "$(dirname "$0")" || exit 1
PYTHONDONTWRITEBYTECODE=1 "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python file_metal.py | grep 拍好 || exit 1
exec ../../r.sh file_webp.py
