#!/bin/sh
# 跑 march.py 用的 python（带显卡计算的 mlx）
exec uv run --no-project --python 3.12 --with mlx --with numpy --with openexr python "$(dirname "$0")/square/march.py" "$@"
