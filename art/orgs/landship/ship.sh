#!/bin/sh
cd "$(dirname "$0")" || exit 1
PYTHONDONTWRITEBYTECODE=1 exec "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python ship.py -- "$@"
