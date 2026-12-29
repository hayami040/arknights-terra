#!/bin/sh
# 重做十幅画：sh art/orgs/athenus/figures/run.sh [名字…]  不带名字就全部重做并写 figures.js
exec uv run --offline --no-project --python 3.12 --with pillow --with shapely --with resvg-py python -B "$(dirname "$0")/gen.py" "$@"
