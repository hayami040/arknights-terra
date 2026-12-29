#!/bin/sh
# 新沃尔西尼推进用的两档近图：造地形、渲染、上色，再转成网页图、写镜头。第三档就是首屏那座城（art/orgs/nuova/town/），由 push_data.py 接上。
# 和共用的 run.sh 差在：不走 org_push.sh，它只认 view_*.json 有几份。用法：art/near/_nuova/web.sh [只要第几档]，没有参数就全部
set -eu
cd "$(dirname "$0")/../../.."
[ $# -gt 0 ] || art/r.sh art/near/_push/levels.py nuova
for level in ${1:-1 2}; do for step in ground render paint; do art/near/common/go.sh _nuova $step --tag $level --w 3200; done; done
art/r.sh art/near/_nuova/push_data.py
