#!/bin/sh
# 推进图渲完以后的收尾：缺哪档补哪档 → 转网页图、写镜头数据 → 查城掉没掉 → 出定格、对位 → 登记 → 自测。可以重复跑。
# 用法：art/orgs/milliarium/push_finish.sh        日志 docs/次级势力/深海猎人和弥利亚留姆/检查/推进收尾.log
cd "$(dirname "$0")/../../.." || exit 1; D=docs/次级势力/深海猎人和弥利亚留姆; L="$D/检查/推进收尾.log"; : > "$L"
while pgrep -f "go.sh _milliarium" >/dev/null; do sleep 10; pgrep -f "go.sh _milliarium" >/dev/null || sleep 15; done
for i in 1 2 3 4 5 6; do b="out/near/_milliarium/view_$i/3200/base.png"; if [ ! -s "$b" ] || [ "art/near/_milliarium/view_$i.json" -nt "$b" ]; then for s in ground render paint; do art/near/common/go.sh _milliarium $s --tag $i --w 3200 >> "$L" 2>&1 || { echo "坏在第 $i 档 $s" >> "$L"; exit 1; }; done; fi; done
{ tools/site/org_push.sh milliarium && art/r.sh art/near/_push/base_check.py milliarium && art/r.sh art/near/_push/data.py milliarium --sheet "$D/检查" && art/r.sh tools/site/build_org.py milliarium && node tools/site/check.mjs 弥利亚留姆; } >> "$L" 2>&1; echo "收尾完" >> "$L"
