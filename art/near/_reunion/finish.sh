#!/bin/sh
# 整合运动的收尾，不靠会话：等推进图出完（断了就补缺的档），转网页图，登记到地图，跑自测。
# 起法（项目文件夹里）：nohup sh art/near/_reunion/finish.sh > docs/次级势力/整合运动/收尾.log 2>&1 &
# 末行是“收尾：全部做完”才算好；是“收尾：停在……”就照那一句修，修完再起一次，已经出好的档不重出。
cd "$(dirname "$0")/../../.." || exit 1; D=docs/次级势力/整合运动; export QUEUE_WAIT=40000
quit() { echo "收尾：停在$1"; exit 1; }
while pgrep -f '^sh art/near/_reunion/run_all.sh' >/dev/null; do sleep 30; done
echo "== 补缺的档"
for l in 1 2 3 4 5 6 7 8 9 10 11 12; do O="out/near/_reunion/view_$l"
  [ -s "$O/3200/base.png" ] && continue
  for s in ground render paint; do
    [ $s = ground ] && [ "$O/ground.npz" -nt "art/near/_reunion/view_$l.json" ] && continue
    [ $s = render ] && [ -s "$O/3200/render.npz" ] && continue
    art/near/common/go.sh _reunion $s --tag $l --w 3200 || quit "第 $l 档的 $s 没成"
  done; echo "第 $l 档好了"
done
echo "== 转网页图、写镜头"; tools/site/org_push.sh reunion || quit "转网页图（tools/site/org_push.sh reunion）"
echo "== 接不接得上"; art/r.sh art/near/_push/data.py reunion --w 3200 --sheet $D/检查 || quit "量对位（data.py）"
echo "== 登记"; art/r.sh tools/site/build_org.py reunion || quit "登记（build_org.py reunion）"
grep -q '"reunion"' site/data/orgs.json || quit "登记了但没上地图，看上面 build_org.py 说缺什么"
curl -s -o /dev/null -m 5 http://127.0.0.1:8794/ || quit "本机服务没起，图已登记；双击 打开地图.command 后跑 node tools/site/check.mjs 整合运动"
echo "== 自测"; node tools/site/check.mjs 整合运动 || quit "自测有没过的，看上面；地图上已经能点"
echo "收尾：全部做完"
