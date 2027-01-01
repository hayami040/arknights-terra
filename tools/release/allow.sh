#!/bin/sh
# 用户说了可以推送以后跑：记下“这一版可以推”。没有这条记录，git push 会被推送闸门（.git/hooks/pre-push）拦下。
# 用法（在项目文件夹里）：
#   tools/release/allow.sh "<用户的原话>"                        这一版改过的几家（或整套）自测全过时
#   tools/release/allow.sh "<用户的原话>" --partial              只测了一部分也推（记录里会写明）
#   tools/release/allow.sh "<用户的原话>" --untested "为什么"     这一版没跑过自测也推，比如只改了 README（记录里会写明）
# 记录只认这一版：之后再提交，要重新测、重新问。原话照抄用户说的，不替用户概括。
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT" || exit 1
REC="$(git rev-parse --absolute-git-dir)/release"; mkdir -p "$REC"
H="$(git rev-parse HEAD)"; S="$(git rev-parse --short HEAD)"
WORDS="$1"; [ -n "$WORDS" ] || { sed -n '2,7p' "$0"; exit 2; }; shift
PARTIAL=; WHY=
while [ $# -gt 0 ]; do case "$1" in --partial) PARTIAL=1;; --untested) WHY="$2"; [ -n "$WHY" ] || { echo "--untested 后面写上为什么不测" >&2; exit 2; }; shift;; *) echo "不认识 $1" >&2; exit 2;; esac; shift; done
field() { sed -n "s/^$1=//p" "$REC/tested" 2>/dev/null | head -1; }

if [ "$(field commit)" != "$H" ]; then
  [ -n "$WHY" ] || { echo "$S 这一版没有自测记录（现有的记录是 $(git rev-parse --short "$(field commit)" 2>/dev/null || echo 没有) 的）。先跑 tools/release/test.sh。" >&2; exit 1; }
  NOTE="没有自测：$WHY"
else
  [ "$(field failed)" = "0" ] || { echo "$S 这一版自测还有 $(field failed) 行没过，不能记成可以推。看 $(field log)" >&2; exit 1; }
  case "$(field scope)" in
    整套) NOTE="整套自测全过（$(field when)，过 $(field passed) 行）";;
    改过的几家*) NOTE="$(field scope)，自测全过（$(field when)，过 $(field passed) 行）";;
    *) [ -n "$PARTIAL" ] || { echo "$S 这一版$(field scope)，不是整套。要么跑整套，要么加 --partial 写明只测了一部分。" >&2; exit 1; }
       NOTE="$(field scope)，全过（$(field when)）";;
  esac
  [ -n "$WHY" ] && NOTE="$NOTE；另注：$WHY"
fi
{ echo "commit=$H"; echo "when=$(date '+%Y-%m-%d %H:%M')"; echo "words=$WORDS"; echo "note=$NOTE"; } > "$REC/allowed"
echo "$(date '+%Y-%m-%d %H:%M') $S 用户：“$WORDS” $NOTE" >> "$REC/history"
echo "已记下：$S 可以推。$NOTE"
echo "这次会推上去的："; git log --oneline origin/main..HEAD 2>/dev/null | sed 's/^/  /'
git diff --shortstat origin/main HEAD 2>/dev/null
[ -n "$(field shared)" ] && [ "$(field commit)" = "$H" ] && echo "提醒：这一版动了共用代码（$(field shared)），逐像素比和限速点开做过了吗。"
exit 0
