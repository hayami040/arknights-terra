#!/bin/sh
# 给一家搭一副能跑的骨架：三层都走得通，没有任何设计。拿它接通框架、跑通自测，再把画面换成自己的。
# 用法：tools/site/new_org.sh <代号>
# 写这几个文件，已经有的一律不动：tools/site/orgs/<代号>.json、site/orgs/<代号>/<代号>.js、<代号>.css、badge.svg、tools/site/check_<代号>.mjs
# 名单是假的（谢拉格五个人），先换成自己的再往下做。
set -eu
cd "$(dirname "$0")/../.."
[ $# -eq 1 ] || { sed -n '2,5p' "$0"; exit 2; }
echo "$1" | grep -Eq '^[a-z][a-z0-9_-]*$' || { echo "代号只能用小写字母开头，后面是小写字母、数字、_、-" >&2; exit 1; }
mkdir -p "site/orgs/$1" tools/site/orgs
put() { if [ -e "$2" ]; then echo "已经有，不动：$2"; else sed -e "s/__代号__/$1/g" -e "s/__线数__/${LINES_IN:-0}/g" "tools/site/骨架/$3" > "$2"; echo "写好：$2"; fi; }
LINES_IN=$(python3 -I - <<'P'
import json
plan = json.load(open('tools/site/骨架/org.json'))
ours = {*plan['members'], *(s['head'] for s in plan['sections'].values() if s.get('head'))}
print(sum(t['a'] in ours and t['b'] in ours for t in json.load(open(f'research/factions/{plan["place"]}.json'))['ties']))
P
)
put "$1" "tools/site/orgs/$1.json" org.json
put "$1" "site/orgs/$1/$1.js" org.js
put "$1" "site/orgs/$1/$1.css" org.css
put "$1" "site/orgs/$1/badge.svg" badge.svg
put "$1" "tools/site/check_$1.mjs" check.mjs
