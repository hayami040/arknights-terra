#!/bin/sh
# 推送前那一关：把要推的那一版（已经提交的 HEAD）原样取出一份，在那一份上跑自测。
# 几个会话共用这个文件夹，工作文件夹里总有别人没提交的改动；直接在这里跑，测到的不是要推上去的东西。
# 用法（在项目文件夹里）：
#   tools/release/test.sh               只测这一版比线上改过的那几家；动了共用代码、地图数据，自动改跑整套（2026-12-31 用户定：“改，以后只测改过的那几家”）
#   tools/release/test.sh --all         整套：地图加全部各家，分三份、同时最多两份，约 20 多分钟，放后台跑
#   tools/release/test.sh rhine --map   只跑写的这些（写法同 check.mjs），记录里会写明只测了一部分
# 没过的会单独再跑一遍（机器挤的时候会有误报），两遍的结果都留在记录里。
# 结果记在 .git/release/tested，全文在 docs/开源/检查/推送前/。全过以后把结果告诉用户，用户说可以，再跑 tools/release/allow.sh。
# 取出来的那一份在 _tmp_release/snap/（约 370 MB，下次接着用，只换有变化的文件；不进仓库，不用时可以整个移走）。
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT" || exit 1
GD="$(git rev-parse --absolute-git-dir)"; REC="$GD/release"; mkdir -p "$REC"
H="$(git rev-parse HEAD)"; S="$(git rev-parse --short HEAD)"
SNAP="$ROOT/_tmp_release/snap"; LOGS="$ROOT/docs/开源/检查/推送前"; mkdir -p "$SNAP" "$LOGS"
LOG="$LOGS/$(date +%Y-%m-%d_%H%M)_$S.log"; WORK="$ROOT/_tmp_release/run_$$"; mkdir -p "$WORK"
say() { echo "$@" | tee -a "$LOG"; }
fails() { grep '^没过 ' "$@" | grep -v -E '^没过 [0-9]+ 项，用了'; }          # 一行一个没过的；末尾“没过 3 项，用了…”那行是合计，不算

cmp -s tools/release/pre-push "$GD/hooks/pre-push" || say "注意：推送闸门没装上，或者和 tools/release/pre-push 不是同一份。装法在那个文件开头。"
say "要推的这一版：$S $(git log -1 --format=%s)"
ahead="$(git rev-list --count origin/main..HEAD 2>/dev/null)"; say "比线上多 ${ahead:-?} 次提交：$(git diff --shortstat origin/main HEAD 2>/dev/null)"
dirty="$(git status --porcelain | wc -l | tr -d ' ')"
[ "$dirty" -gt 0 ] && say "工作文件夹里还有 $dirty 处没提交的改动：不在这一版里，不会被测，也不会被推上去。"

# ---------- 取出这一版 ----------
snap() { ( cd "$SNAP" && GIT_DIR="$GD" GIT_WORK_TREE="$SNAP" GIT_INDEX_FILE="$REC/snap.index" git "$@" ); }
[ -d "$SNAP/site" ] || snap read-tree --empty
snap read-tree --reset -u HEAD || { say "取不出这一版"; exit 1; }
snap update-index -q --refresh
[ -z "$(snap status --porcelain --untracked-files=no)" ] || { say "取出来的那份和这一版对不上。把 _tmp_release/snap 整个移到废纸篓再跑一次。"; exit 1; }
[ -L "$SNAP/tools/site/_tmp" ] || ln -s "$ROOT/tools/site/_tmp" "$SNAP/tools/site/_tmp"          # 浏览器、它的锁、谁在用，都和平时的自测共用一份
say "取出来的那份和这一版逐个文件相同：$(snap ls-files | wc -l | tr -d ' ') 个"

# ---------- 起服务 ----------
PORT=8894; while nc -z 127.0.0.1 "$PORT" 2>/dev/null; do PORT=$((PORT + 1)); done
python3 -I -c "
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler as S, ThreadingHTTPServer as T
class H(S):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache, no-store'); super().end_headers()
    def log_message(self, *a): pass
T(('127.0.0.1', int(sys.argv[1])), partial(H, directory=sys.argv[2])).serve_forever()
" "$PORT" "$SNAP/site" 2>/dev/null & SERVER=$!
trap 'kill $SERVER 2>/dev/null' EXIT; trap 'exit 130' INT TERM HUP
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20; do nc -z 127.0.0.1 "$PORT" 2>/dev/null && break; sleep 0.2; done
say "服务开在 http://127.0.0.1:$PORT/（只给这次自测用）"

# ---------- 跑 ----------
run() { out="$1"; shift; ( cd "$SNAP" && QUEUE_WAIT="${QUEUE_WAIT:-7200}" SITE="http://127.0.0.1:$PORT/" "$ROOT/tools/site/line.sh" test node tools/site/check.mjs "$@" ) > "$WORK/$out" 2>&1; }
# 不写名字：看这一版比线上改了哪些文件，只测那几家。认不出归谁的文件只要会影响网页或自测，就当成共用的，跑整套
ALL=; ORGS=
if [ "${1:-}" = "--all" ]; then ALL=1; shift; WHYALL="写了 --all"
elif [ $# -eq 0 ]; then
  git rev-parse -q --verify origin/main > /dev/null || { ALL=1; WHYALL="不知道线上是哪一版"; }
  known=" $(cd "$SNAP/tools/site" && ls check_*.mjs | sed 's/^check_//; s/\.mjs$//' | tr '\n' ' ')"
  for f in $(git -c core.quotepath=false diff --name-only origin/main HEAD 2>/dev/null | tr ' ' '?'); do
    c=
    case "$f" in
      site/orgs/*/*) c="${f#site/orgs/}"; c="${c%%/*}";;
      site/data/people/*.json) c="${f##*/}"; c="${c%.json}";;
      site/data/orgs/*.json) c="${f##*/}"; c="${c%.json}"; c="${c%_entry}";;
      site/places/*|site/data/places/*) c=places;;
      tools/site/check_*.mjs) c="${f##*/check_}"; c="${c%.mjs}";;
      site/*|tools/site/check.mjs|tools/site/browser.mjs|tools/site/org_checks.mjs|tools/site/story_checks.mjs) ALL=1; WHYALL="动了共用的 $f"; continue;;
      *) continue;;
    esac
    case "$known" in *" $c "*) case " $ORGS " in *" $c "*) ;; *) ORGS="$ORGS $c";; esac;; *) ALL=1; WHYALL="$f 认不出是哪一家的";; esac
  done
  [ -z "$ALL" ] && [ -z "$ORGS" ] && { say "这一版没有改网页，不用跑自测。推送前记一笔：tools/release/allow.sh \"<用户的原话>\" --untested \"没有改网页\""; exit 0; }
fi
WANT=1
if [ $# -gt 0 ]; then
  SCOPE="只测了：$*"; run 1.txt "$@"
elif [ -z "$ALL" ]; then
  SCOPE="改过的几家：$(echo $ORGS)"; say "$SCOPE"
  set -- $ORGS; half=$((($# + 1) / 2)); one=; two=; i=0
  for c in "$@"; do i=$((i + 1)); if [ "$i" -le "$half" ]; then one="$one $c"; else two="$two $c"; fi; done
  run 1.txt $one & A=$!; B=; [ -n "$two" ] && { WANT=2; run 2.txt $two & B=$!; }
  wait $A $B; [ -f "$WORK/2.txt" ] || : > "$WORK/2.txt"; : > "$WORK/3.txt"
else
  WANT=3; SCOPE="整套"; say "跑整套：$WHYALL"
  codes="$(cd "$SNAP/tools/site" && ls check_*.mjs | sed 's/^check_//; s/\.mjs$//')"; n="$(echo "$codes" | wc -l)"; half=$(((n + 1) / 2))
  run 1.txt --map & A=$!; run 2.txt $(echo "$codes" | head -n "$half") & B=$!; run 3.txt $(echo "$codes" | tail -n +$((half + 1))) & C=$!
  wait $A $B $C          # 只等这三份；光写 wait 会连上面那个服务一起等，永远等不完
fi
cat "$WORK"/[123].txt >> "$LOG" 2>/dev/null
passed="$(cat "$WORK"/[123].txt | grep -c '^  过 ')"
# 没过的行往上找到它那一项的名字（顶格的那一行），只把这几项再跑一遍
cat "$WORK"/[123].txt | awk '/^没过 [0-9]+ 项，用了/ { next } /^[^ ]/ && !/^没过 / && !/^排队：/ && !/^全部通过/ { head = $0 } /^没过 / { print head }' | sort -u > "$WORK/again.txt"
ran="$(cat "$WORK"/[123].txt | grep -c -E '^(全部通过|没过 [0-9]+ 项)，用了')"; want="$WANT"
first="$(cat "$WORK"/[123].txt | fails | wc -l | tr -d ' ')"; failed=0
if [ "$ran" -ne "$want" ]; then
  say "有一份自测没跑到底（应有 $want 份报结果，只有 $ran 份），算没过。看 $LOG"; failed=1
elif [ -s "$WORK/again.txt" ]; then
  say "第一遍有没过的，这几项单独再跑一遍：$(tr '\n' ' ' < "$WORK/again.txt")"
  # shellcheck disable=SC2046
  ( IFS='
'; set -f; set -- $(cat "$WORK/again.txt"); cd "$SNAP" && SITE="http://127.0.0.1:$PORT/" "$ROOT/tools/site/line.sh" test node tools/site/check.mjs --serial "$@" ) > "$WORK/again_out.txt" 2>&1
  cat "$WORK/again_out.txt" >> "$LOG"
  failed="$(fails "$WORK/again_out.txt" | wc -l | tr -d ' ')"; grep -q -E '^(全部通过|没过 [0-9]+ 项)，用了' "$WORK/again_out.txt" || failed=1
fi

shared="$(git diff --name-only origin/main HEAD -- site/js site/style.css site/index.html 2>/dev/null | tr '\n' ' ')"
{ echo "commit=$H"; echo "when=$(date '+%Y-%m-%d %H:%M')"; echo "scope=$SCOPE"; echo "passed=$passed"; echo "failed=$failed"; echo "first=$first"; echo "shared=$shared"; echo "log=${LOG#"$ROOT/"}"; } > "$REC/tested"
say ""
if [ "$first" -eq 0 ] && [ "$failed" -eq 0 ]; then say "$S $SCOPE：$passed 行全过。"
else say "$S $SCOPE：过 $passed 行；第一遍没过 $first 行，单独重跑以后还没过 $failed 行。"; fi
[ "$failed" -gt 0 ] && [ -f "$WORK/again_out.txt" ] && fails "$WORK/again_out.txt"
[ -n "$shared" ] && say "这一版动了共用代码（$shared）：自测以外还要拿线上那版逐像素比（tools/site/same.mjs），动过等图、缓存的再在限速下点开几家（脚本在 docs/开源/检查/第三版对第四版_2026-12-30/脚本/）。"
say "全文：${LOG#"$ROOT/"}"
trash "$WORK" 2>/dev/null
[ "$failed" -eq 0 ]
