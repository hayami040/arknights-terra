"""从 site/orgs/dublinn/spots.js 抄出每个人脚下的灯放哪，给 square.py 用。用法：python3 -I art/orgs/dublinn/square/lights.py <输出文件夹>  → lights.json、lights_tall.json"""
import json, re, sys
t = open('site/orgs/dublinn/spots.js').read(); m = json.load(open('tools/site/orgs/dublinn.json'))['members']
for name, out in (('WIDE', 'lights'), ('TALL', 'lights_tall')):
    q = json.loads(re.search(r'export const %s = (\{.*?\n\})' % name, t, re.S).group(1)); f = (lambda x, y: (x, y)) if name == 'WIDE' else (lambda x, y: ((x + 150) / .7778, (y - 190) / .7778))
    json.dump({k: [*(round(v, 1) for v in f(x, y + 74 * s * .62)), m[k]] for k, (x, y, s) in q.items()}, open(f'{sys.argv[1]}/{out}.json', 'w'), ensure_ascii=False); print(out, len(q), '人')
