#!/bin/sh
# 看构图：造地形、快速渲染、把人贴上去。用法：draft.sh [places 参数，默认 none]
cd "$(dirname "$0")" && ./r.sh world.py && ./render.sh ../out/draft.npz --w 1600 --samples 24 --places "${1:-none}" 2>&1 | grep -E 'Error|error' ; ./r.sh peek.py ../out/draft.npz ../out/_look/draft.jpg && ./r.sh place.py ../out/_look/draft.jpg ../out/draft.npz ../out/_look/comp.jpg | tail -1
