#!/bin/sh
# 给不进公开仓库的文字存一版：PROJECT_STATE.md，docs/ 里的 md txt tsv json，art/ 里给帮手写的说明，research/factions/ 里只在本机的几份。
# 这些文件几个会话都在写，又不在 git 里，写坏了、被盖掉了就没有旧版。这里给它们单独记一份历史，
# 只存在这台电脑上（docs/.history.git），和公开仓库互不相干，没有接任何远端，推不出去。图和渲染数据不存。
# 用法（在项目文件夹里）：
#   tools/state/save.sh "这次改了什么"          存一版；没有变化就不存
#   tools/state/save.sh --log [文件]            看历史（写了文件就只看它的）
#   tools/state/save.sh --diff [版本号] [文件]  现在和上一版（或那一版）差在哪；不写文件只列哪些文件变了
#   tools/state/save.sh --show <版本号> <文件>  把那一版的内容打出来。要取回就另存成新文件再比，不直接盖掉现在的
# 什么时候存：改完状态文件、收工之前；大改状态文件之前也先存一次。
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT" || exit 1
D="$ROOT/docs/.history.git"
g() { git --git-dir="$D" --work-tree="$ROOT" -c core.quotepath=false "$@"; }
if [ ! -d "$D" ]; then
  git init -q --bare "$D" && g config core.bare false && g config user.name "本机记录" && g config user.email "local@localhost" && g config commit.gpgsign false || exit 1
  echo "只在这台电脑上的状态文件历史，由 tools/state/save.sh 管。别删；不进公开仓库。" > "$D/description"
fi
case "${1:-}" in
  --log) shift; g log --date=format:'%m-%d %H:%M' --format='%h  %ad  %s' -- "$@";;
  --show) [ $# -eq 3 ] || { sed -n '9p' "$0"; exit 2; }; g show "$2:$3";;
  --diff) rev="${2:-HEAD}"; if [ -n "${3:-}" ]; then g diff "$rev" -- "$3"; else g diff --stat "$rev"; fi;;
  ''|--*) sed -n '5,10p' "$0"; exit 2;;
  *)
    g add -u 2>/dev/null                                   # 记下被删掉、被改过的
    { echo PROJECT_STATE.md
      find docs -type f \( -name '*.md' -o -name '*.txt' -o -name '*.tsv' -o -name '*.json' \) -not -path 'docs/.history.git/*' -not -path '*/_tmp*' -not -path '*/node_modules/*'
      find art -type f \( -name '*.md' -o -name '*.txt' \) -not -path '*/out/*' -not -path '*/_tmp*'
      find research/factions -maxdepth 1 -type f -name '*.md'
    } | tr '\n' '\0' | g --literal-pathspecs add -f --pathspec-from-file=- --pathspec-file-nul || exit 1
    if g diff --cached --quiet; then echo "和上一版一样，没有存。"; exit 0; fi
    g commit -q -m "$1" && echo "存了一版：$(g log -1 --format='%h') $1" && g show --stat --format= HEAD | tail -1;;
esac
