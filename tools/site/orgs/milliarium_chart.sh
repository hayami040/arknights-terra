#!/bin/sh
# 出海图的数据，参数是预览图存哪（可以不写）。比 art/r.sh 多一个描等高线的包 contourpy
exec uv run --no-project --python 3.12 --with numpy --with opencv-python-headless --with contourpy python -I "$(dirname "$0")/milliarium_chart.py" "$@"
