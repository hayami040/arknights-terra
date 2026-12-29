#!/bin/sh
# 跑布料模拟，再收拾成网页用的：art/orgs/reunion/blow.sh wide|tall [--look] [--pack-only] [别的参数见 blow.py、pack.py]
cd "$(dirname "$0")/../../.." || exit 1
py() { uv run --no-project --python 3.12 --with pillow --with numpy --with scipy --with opencv-python-headless --with numba python "$@"; }
export NUMBA_CACHE_DIR="$PWD/out/orgs/reunion/blow/numba"
case " $* " in *" --pack-only"*) ;; *) py art/orgs/reunion/blow.py "$@" || exit 1;; esac
py art/orgs/reunion/pack.py "$@" || exit 1
case " $* " in *" --look"*) py art/orgs/reunion/look.py "$@";; esac
