#!/bin/sh
# 算地形，十几秒。改过 world.py、land.py 以后跑：art/orgs/acahualla/forest/land.sh
exec uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with scikit-image python "$(dirname "$0")/land.py" "$@"
