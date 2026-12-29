"""查近景草图：线在 yan.json 里有没有、原文对不对得上；谁压住谁；线从没从别人头像底下过；出没出画；脚本里有没有用立绘；镜头方向和太阳是不是定稿那套；城有多大。
用法：art/r.sh art/near/check_near.py 渲染.npz 名单.json [--break 故意放一条没依据的线，应该报错]"""
import json, pathlib, re, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[1]; sys.path[:0] = [str(HERE), str(R / 'art/c'), str(R / 'art')]
from sketch import load
L = load(sys.argv[2]); Q = json.load(open(R / 'research/factions/yan.json')); key = lambda s: re.split('[（(]', s)[0]; T = {}; cache = {}; sq = lambda s: re.sub(r'\s', '', s); BR = '--break' in sys.argv
for t in Q['ties']: T.setdefault(frozenset((key(t['a']), key(t['b']))), []).append(t)
def real(e):
    p = next((q for q in (R / 'research/raw' / e['src'], R / 'research' / e['src']) if q.exists()), None)
    if p is None: return False
    cache.setdefault(p, sq(p.read_text(errors='ignore'))); return sq(e['q'])[:18] in cache[p]
bad = 0; ties = [tuple(t) for t in L['ties']] + [(a, b, 1) for a, b, _ in L['out']] + ([('黍', '德克萨斯', 1)] if BR else [])
for a, b, st in ties:
    m = T.get(frozenset((a, b)), []); n = sum(real(e) for t in m for e in t['ev']); ok = n and any(t['strength'] == st for t in m); bad += not ok; print('  ', a, b, '强度', st, '原文', n, '句', m[0]['summary'] if m else '', '' if ok else '← 没有依据或强度不对')
print('线', len(ties), '没有依据', bad); on = {x for t in ties for x in t[:2]}; t1 = {p['name'] for p in Q['people'] if p.get('tier') == 1}; print('人', len(L['people']), '和一级名单一致', set(L['people']) == t1, '| 没有线的人', t1 - on or '无', '| 强度 1 漏画', [(t['a'], t['b']) for t in Q['ties'] if t['strength'] == 1 and t['a'] in t1 and t['b'] in t1 and frozenset((t['a'], t['b'])) not in {frozenset(x[:2]) for x in ties}] or '无')
B = json.load(open(pathlib.Path(sys.argv[1]).with_suffix('.boxes.json'))); X, k = B['box'], B['k']; ov = lambda a, b: (lambda w, h: min(w, h) / k if w > 0 and h > 0 else 0)(min(a[4], b[4]) - max(a[2], b[2]), min(a[5], b[5]) - max(a[3], b[3])); Y = [x for x in X if x[0] != '城']
print('头像、名字、城名、标题互相压住', [(a[1], b[1], round(ov(a, b), 1)) for i, a in enumerate(Y) for b in Y[i + 1:] if a[1] != b[1] and ov(a, b) > 1] or '无', '| 出画', [x[1] for x in Y if x[2] < 0 or x[3] < 0 or x[4] > B['w'] or x[5] > B['h']] or '无')
thr, txt = [], []
for a, b, st, p in B['line']:
    p = np.array(p)
    for x in Y:
        if x[0] == '头像' and x[1] not in (a, b): c = np.array([(x[2] + x[4]) / 2, (x[3] + x[5]) / 2]); (np.hypot(*(p - c).T).min() < (x[5] - x[3]) / 2 + 2 * k) and thr.append((a + '–' + b, x[1]))
        if x[0] != '头像' and ((p[:, 0] > x[2]) & (p[:, 0] < x[4]) & (p[:, 1] > x[3]) & (p[:, 1] < x[5])).any(): txt.append((a + '–' + b, x[1]))
print('线从别人头像底下过', thr or '无', '| 线压字', txt or '无'); print('城宽（按 3200 宽的成品算，像素）', {x[1]: round((x[4] - x[2]) * 3200 / B['w']) for x in X if x[0] == '城'}, '头像', round(np.median([x[4] - x[2] for x in X if x[0] == '头像']) * 3200 / B['w']))
code = {f.name: f.read_text() for f in HERE.glob('*.py') if f.name != 'check_near.py'}; print('用到立绘', [n for n, c in code.items() if re.search(r'people/raw|立绘_|out/people|busts\(', c)] or '无'); s = code['scene_near.py']; print('镜头方向、太阳读的是定稿', all(q in s for q in ("FAR['camera']['pitch']", "FAR['camera']['yaw']", "FAR['sun']['az']", "FAR['sun']['el']")))
W, F = np.load(R / 'out/near/world.npz'), np.load(R / 'out/terra_world_c.npz'); yy, xx = np.mgrid[180:392:1., 850:1190:1.]; I = lambda Z: (((yy - float(Z['Y0'])) / float(Z['res'])).astype(int), ((xx - float(Z['X0'])) / float(Z['res'])).astype(int)); iw, jf = I(W), I(F); g = lambda n: (W[n][iw], F[n][jf]); a, b = g('d'); print('和定稿地形比：水陆一致', f'{((a < 0) == (b < 0)).mean():.2%}', end=' '); a, b = g('nat'); print('版图一致', f'{(a == b).mean():.2%}', end=' '); a, b = g('H'); print('高低相关', round(float(np.corrcoef(a.ravel(), b.ravel())[0, 1]), 3))
