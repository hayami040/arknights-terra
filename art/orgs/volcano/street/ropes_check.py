"""不依赖 seats.py 另算一遍：每个人点一次，他的每串灯有没有压到别人的六边形和字板。用法：python3 -I ropes_check.py [tall]"""
import json, math, pathlib, sys
H = pathlib.Path(__file__).parent; T = '_tall' if 'tall' in sys.argv else ''; S = json.load(open(H / f'seats{T}.json')); R = json.load(open(H / f'ropes{T}.json')); D = json.load(open(H.parents[3] / 'site/data/orgs/volcano.json')); bad = n = 0
assert {(t['a'], t['b'], t['strength']) for t in D['ties']} == {(q['a'], q['b'], q['s']) for q in R} and {p['name'] for p in D['people']} == set(S), '人或线和关系文件对不上'
for who in S:
    for q in (q for q in R if who in (q['a'], q['b'])):
        n += 1; L = math.dist(q['p'], q['q'])
        for i in range(401):
            t = i / 400; x = q['p'][0] + (q['q'][0] - q['p'][0]) * t; y = q['p'][1] + (q['q'][1] - q['p'][1]) * t + q['sag'] * L * 4 * t * (1 - t)
            for k, s in S.items():
                dx, dy = abs(x - s['at'][0]), y - s['at'][1]; near = k in (q['a'], q['b']); r = s['r'] + (0 if near else 5)
                if (dx < .866 * r and abs(dy) < r - dx * .577) or (dx < s['w'] / 2 - (1 if near else -2) and s['r'] + 6 < dy < s['r'] + 5 + s['h']): bad += 1; print('压到', q['a'], q['b'], '在', k, round(x), round(y)); break
            else: continue
            break
print(len(S), '人，点一遍共', n, '串灯，压到', bad)
