#!/bin/sh
# 带 numpy scipy scikit-image pillow opencv openexr 的 python；在项目最上层跑
export PYTHONDONTWRITEBYTECODE=1
exec uv run --no-project --python 3.12 --with numpy --with scipy --with scikit-image --with pillow --with opencv-python-headless --with openexr python "$@"
