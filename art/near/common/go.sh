#!/bin/sh
# 一国近景的总入口：art/near/common/go.sh <国> <步骤> [参数]
#   new      建骨架：从人物关系表和远景抄出 nation.json（已有就不动）
#   ground   造地形                 约 5 秒      加 --draft 只要共用部分
#   render   渲染                   1600 约 10 秒，3200 约 25 秒（排队另算）   --draft 用粗体块
#   seat     排头像、城名、线        约 30 秒    写回 nation.json
#   paint    上色到成品              1600 约 12 秒，3200 约 40 秒   --nopaint 不上笔触
#   check    程序检查                几秒        --break 应报 1 条没有依据
#   match    和远景对位              几秒
#   look     出缩小到 400 宽的图和放大的分块图，给眼睛看
#   city     看一座城：go.sh <国> city <代号> <官方图> <名字>
#   all      ground → render → paint → check → match（不含 seat）
#   deliver  成品检查通过后，把 3200 的四个文件放到 out/near/<国>/，成品抄到 粗样/
#   freeze   （只给维护 common 的人）记下共用脚本的指纹
# 参数：--w 1600|3200（默认 1600） --samples 24|64 --tag 取景代号 --draft
# 换个取景试：写 art/near/<国>/view_甲.json（只写和 nation.json 不同的），每一步都加 --tag 甲，出图在 out/near/<国>/view_甲/
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(cd "$HERE/../../.." && pwd)"; cd "$ROOT" || exit 1
[ $# -lt 2 ] && { sed -n '2,17p' "$0"; exit 2; }
N="$1"; S="$2"; shift 2
case "$N" in common|versions|*/*|.*) echo "国家文件夹名不对：$N" >&2; exit 2;; esac
W=1600; P=; for a in "$@"; do [ "$P" = "--w" ] && W="$a"; P="$a"; done
own() { [ -f "$HERE/../$N/$1" ] && echo "art/near/$N/$1" || echo "art/near/common/$1"; }          # 本国文件夹里有同名脚本就用本国的
py() { f="$(own "$1")"; shift; art/r.sh "$f" "$N" "$@"; }
rend() { art/near/common/render.sh "$N" "$@" > "out/near/$N/_render_$$.log" 2>&1; r=$?; grep -E '^(出图|放大|注意|停下|排队)' "out/near/$N/_render_$$.log"; if [ $r -ne 0 ]; then grep -B2 -A14 -E 'Traceback|Error' "out/near/$N/_render_$$.log"; echo "渲染没成，全文在 out/near/$N/_render_$$.log" >&2; else mv "out/near/$N/_render_$$.log" "out/near/$N/_render.log"; fi; return $r; }
paint() { if [ "$W" -ge 3000 ]; then . "$HERE/queue.sh"; take paint 4 || return 3; py compose.py "$@"; r=$?; give; return $r; else py compose.py "$@"; fi; }          # 3200 上色一次吃约 5 GB 内存，全机同时最多 4 个
[ -f "art/near/$N/nation.json" ] && mkdir -p "out/near/$N"
case "$S" in
  new) art/r.sh art/near/common/new.py "$N" "$@";;
  ground) py ground.py "$@";;
  render) case " $* " in *" --samples "*) rend "$@";; *) [ "$W" -ge 3000 ] && rend "$@" --samples 64 || rend "$@" --samples 24;; esac;;
  seat) py seat.py "$@";;
  paint) paint "$@";;
  check) py check.py "$@";;
  match) py match.py "$@";;
  look) py look.py "$@";;
  city) C="$1"; REF="$2"; V="${3:-v1}"; [ -f "$REF" ] || { echo "没有这张官方图：$REF" >&2; exit 2; }; shift 3 2>/dev/null
        if [ -f "out/near/$N/ground.npz" ]; then D=; else D=--draft; [ -f "out/near/$N/ground_draft.npz" ] || py ground.py --draft || exit 1; fi
        art/near/common/render.sh "$N" --w 1400 --samples 24 --only "$C" --name "$V" $D ${D:+--models} > "out/near/$N/_h_$C.log" 2>&1 || { grep -E '^(停下|注意)' "out/near/$N/_h_$C.log"; grep -A14 -E 'Traceback|Error' "out/near/$N/_h_$C.log"; exit 1; }
        grep -E '^(放大|注意)' "out/near/$N/_h_$C.log"; O="out/near/$N/h_$C/$V"; art/r.sh art/near/common/city_look.py "$O.npz" "$REF" "$O.jpg" "$(grep '^放大' "out/near/$N/_h_$C.log" | sed 's/.*宽 //; s/ 像素.*//')" && echo "看 $O.jpg";;
  all) py ground.py "$@" && "$0" "$N" render "$@" && paint "$@" && { py check.py "$@"; r=$?; py match.py "$@"; exit $r; };;
  deliver) py deliver.py "$@";;
  freeze) art/r.sh art/near/common/freeze.py;;
  *) sed -n '2,17p' "$0"; exit 2;;
esac
