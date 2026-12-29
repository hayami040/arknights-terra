#!/bin/sh
# 带 numpy scipy pillow opencv 的 python
exec uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless python -I "$@"
