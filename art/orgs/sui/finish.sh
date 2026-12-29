#!/bin/sh
# 不靠会话的收尾：等推进图出完（它自己会转网页图、写 sui_push.json），再把岁家登记到地图上。日志 docs/次级势力/岁家和司岁台/收尾.log，末行“收尾好了”才算好。
# 起法（项目文件夹里）：nohup art/orgs/sui/finish.sh > docs/次级势力/岁家和司岁台/收尾.log 2>&1 &
cd "$(dirname "$0")/../../.." || exit 1
echo "$(date '+%m-%d %H:%M') 等推进图"
while pgrep -f "art/near/_push/run.sh sui" > /dev/null; do sleep 30; done
if [ ! -s site/data/orgs/sui_push.json ]; then
  echo "$(date '+%m-%d %H:%M') 推进图没出全，没有登记。看 docs/次级势力/岁家和司岁台/_tmp/push.log 停在第几档，照进度.md 重跑"; echo "收尾没成"; exit 1
fi
art/r.sh tools/site/build_org.py sui || { echo "收尾没成：登记出错"; exit 1; }
grep -q '"sui"' site/data/orgs.json && echo "$(date '+%m-%d %H:%M') 收尾好了" || { echo "收尾没成：登记了但地图名单里没有"; exit 1; }
