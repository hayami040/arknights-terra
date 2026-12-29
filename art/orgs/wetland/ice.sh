#!/bin/sh
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; . "$ROOT/art/near/common/queue.sh"; take small 6 || exit 3
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --factory-startup --python-exit-code 1 --python "$ROOT/art/orgs/wetland/ice.py" -- "$@"
