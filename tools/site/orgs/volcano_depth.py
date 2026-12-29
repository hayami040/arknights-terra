"""新汐斯塔推进图：最后三档不用高度图。屋檐比池面高得多，高度图又小，走近了会在檐边撕出一排斜纹；这三档画面中间就是池子，按池面对齐就够，代价是换档那一两帧屋顶轻微重影。
重跑过 org_push.sh volcano 或 build_depth.py volcano 以后，都要再跑一次：art/r.sh tools/site/orgs/volcano_depth.py，然后 art/r.sh tools/site/build_org.py volcano"""
import json, pathlib
P = pathlib.Path(__file__).resolve().parents[3] / 'site/data/orgs/volcano_push.json'; d = json.load(open(P)); gone = [i + 1 for i, level in enumerate(d['levels']) if i >= len(d["levels"]) - 3 and level.pop('depth', None)]
P.write_text(json.dumps(d, ensure_ascii=False, indent=1)); print('去掉高度图的档：', gone or '早就去掉了')
