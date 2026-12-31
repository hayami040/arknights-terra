#!/bin/sh
exec uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with OpenEXR python "$(dirname "$0")/fall_layers.py" "$@"
