#!/bin/sh
# 自测和量帧率排队。接在渲染那套排队上（art/near/common/queue.sh），位子同在 out/near/_queue/。
# 用法（在项目文件夹里）：
#   tools/site/line.sh test node tools/site/check.mjs reunion      自测：全机同时最多 2 份，没走排队直接跑的也算在内
#   tools/site/line.sh perf node tools/site/perf_org.mjs reunion   量帧率：等渲染、上色、自测都停了、负荷降下来才开始；
#                                                                  量的时候有别的活插进来，这次的数不算，自动重量，最多三次
# check.mjs 和 perf_org.mjs 开头自己会来这里排（tools/site/line.mjs），直接 node tools/site/check.mjs … 就行；
# 别的要开浏览器的脚本（截图、录帧）照上面的写法在命令前加。这里起的命令带着 LINE_HELD=1，表示已经排过，不会排两次。
# 退出码：命令自己的；3 是等太久没排上，4 是量了三次都被插进来。
# 可以改的：LINE_TESTS 自测同时几份（默认 2）；LINE_LOAD 一分钟平均负荷低于多少才算空（默认 4）；QUEUE_WAIT 最多等几秒（默认 3600）。
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../.." && pwd)"
KIND="$1"; [ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }; shift
. "$ROOT/art/near/common/queue.sh"
USERS="${LINE_USERS:-$HERE/_tmp/users}"          # 自测共用的浏览器记着谁在用（browser.mjs）；LINE_USERS 只给试这份脚本时用
MAX="${LINE_TESTS:-2}"; LIMIT="${LINE_LOAD:-4}"; T0=$(date +%s)
export LINE_HELD=1

testers() { n=0; for u in "$USERS"/*; do [ -d "$u" ] && kill -0 "${u##*/}" 2>/dev/null && n=$((n + 1)); done; echo "$n"; }
load() { sysctl -n vm.loadavg | awk '{ print $2 }'; }
calm() { awk -v a="$(load)" -v b="$LIMIT" 'BEGIN { exit !(a < b) }'; }
late() { [ $(($(date +%s) - T0)) -gt "${QUEUE_WAIT:-3600}" ]; }
# 说出一个正占着机器的活；都没有就不出声
others() {
  for s in "$QDIR"/big_* "$QDIR"/small_* "$QDIR"/paint_* "$QDIR"/test_*; do
    [ -d "$s" ] || continue
    for q in "$s"/pid_*; do [ -d "$q" ] && kill -0 "${q##*/pid_}" 2>/dev/null && { echo "${s##*/}"; return; }; done
  done
  pgrep -xq Blender && { echo "Blender"; return; }
  [ "$(testers)" -gt 0 ] && echo "自测"
}

case "$KIND" in
  test)
    take test "$MAX" || exit 3
    told=; while [ "$(testers)" -ge "$MAX" ]; do
      late && { echo "排队：等了太久，一直有 $MAX 份自测在跑" >&2; exit 3; }
      [ -z "$told" ] && { echo "排队：已经有 $(testers) 份自测在跑，等着" >&2; told=1; }; sleep 3
    done
    "$@"; exit $?;;
  perf)
    take perf 1 || exit 3
    try=1; while :; do
      told=; while who="$(others)"; [ -n "$who" ] || ! calm; do
        late && { echo "排队：等了太久，机器一直没空下来（${who:-负荷 $(load)}）" >&2; exit 3; }
        [ -z "$told" ] && { echo "排队：等机器空下来再量（现在：${who:-没有别的活}，负荷 $(load)，要低于 $LIMIT）" >&2; told=1; }; sleep 10
      done
      before="$(load)"; "$@"; r=$?; who="$(others)"
      [ -z "$who" ] && { echo "排队：量的时候没有别的活，负荷 前 $before 后 $(load)" >&2; exit $r; }
      [ "$try" -ge 3 ] && { echo "排队：量了三次都有别的活插进来（$who），这次的数不算" >&2; exit 4; }
      echo "排队：量的时候 $who 开始了，这次的数不算，重量" >&2; try=$((try + 1))
    done;;
  *) echo "只有 test 和 perf 两种，写的是：$KIND" >&2; exit 2;;
esac
