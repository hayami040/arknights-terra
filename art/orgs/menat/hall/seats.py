"""把 plan.py 里网页用得上的数写成 site/orgs/menat/seats.js。art/r.sh art/orgs/menat/hall/seats.py"""
import json, pathlib, runpy
H = pathlib.Path(__file__).resolve().parent; P = runpy.run_path(str(H / 'plan.py')); out = {}
for k, v in P['VIEWS'].items():
    big, small, title = v.size; people = {}
    for n, (x, y, r, g) in v.people.items(): people[n] = dict(at=[x, y, r], name=[x, v.floor[g] - (20 if k == 'wide' else 18)], big=r > 51, depth=round(P['F'] * P['EYE'] / (v.floor[g] + (v.dais[g][2] if g in v.dais else 0) - v.Y0), 2))
    for n, (x, y, r) in v.past.items(): people[n] = dict(at=[x, y, r], name=[x, y + r + 15], big=r > 49, past=True, depth=24)
    people = {n: people[n] for n in P['PEOPLE_ORDER']}          # 两套镜头里次序一样：每个人的亮光、水晶的图都按这个次序编号
    f = v.file; out[k] = dict(size=[v.W, v.H], pad=v.pad, horizon=v.Y0, tip=v.tip[:2], people=people, font=[big, small, title], groups=[dict(id=g, at=[v.title_at.get(g, round((q[0] + q[2]) / 2, 1)), round((q[1] + q[3]) / 2, 1)]) for g in v.dais for q in [P['rows'](v, g)]], era=v.era, file=dict(crystal=f.crystal, name=f.name, posts=f.posts, bar=f.bar, paper=f.paper, most=f.most))
pathlib.Path(H.parents[3] / 'site/orgs/menat/seats.js').write_text('// 脚本写的，不手改：art/r.sh art/orgs/menat/hall/seats.py。每样东西在大厅图上的位置，和渲图用的是同一份 plan.py\nexport const EYE = ' + json.dumps(P['EYE']) + ', FOCUS = ' + json.dumps(P['F']) + '\nexport const SEATS = ' + json.dumps(out, ensure_ascii=False, indent=1).replace('\n    ', ' ').replace('\n   ', ' ') + '\n', encoding='utf-8'); print('写好 seats.js')
