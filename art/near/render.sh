#!/bin/sh
exec "$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$(dirname "$0")/scene_near.py" -- "$@"
