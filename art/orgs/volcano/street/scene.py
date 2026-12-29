"""把镜头、座位、灯串、路牌分件的位置写成网页用的 site/orgs/volcano/scene.js。改过 seats.py、views.py、board.py 以后跑：python3 -I art/orgs/volcano/street/scene.py"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); from views import VIEWS; P = H.parents[3]
out = {'fountain': dict(at=[-14.6, 75.5], span=1.5, frames=40, cols=8, rows=5, size=[7.2, 18.0]), 'crater': [660, 3700, 372]}
for v, V in VIEWS.items():
    s = json.load(open(H / ('seats_tall.json' if v == 'tall' else 'seats.json'))); r = json.load(open(H / ('ropes_tall.json' if v == 'tall' else 'ropes.json')))
    out[v] = dict(size=V['size'], frame=V['over'], lens=[round(V['f'], 4), V['height'], V['horizon'], V['cx']], sky=V['horizon'] - V['over'][1] + 40, seats={n: dict(at=q['at'], r=q['r'], w=q['w'], h=q['h'], y=q['y']) for n, q in s.items()}, ropes=[dict(a=q['a'], b=q['b'], p=q['p'], q=q['q'], sag=q['sag']) for q in r])
(P / 'site/orgs/volcano/scene.js').write_text('// 镜头、谁的牌子立在哪、灯串挂在哪，art/orgs/volcano/street/scene.py 写的，不手改。\n// at 是六边形中心，r 半径，w、h 字板多大，y 离镜头几米；都是设计稿像素。frame 是底图盖住的范围，lens 是焦距、镜头多高、地平线、正前方\nexport const SCENE = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n'); print('写好了')
