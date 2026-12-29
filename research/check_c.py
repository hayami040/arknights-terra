#!/usr/bin/env python3
"""查远景 C 版：线有没有逐字原文、和定稿比多了什么少了什么、谁挡住了谁、水陆和书对不对得上。用法：art/r.sh research/check_c.py [--d] [--break]"""
import json, pathlib, re, sys, numpy as np, cv2
R = pathlib.Path(__file__).resolve().parents[1]; V_ = 'd' if '--d' in sys.argv else 'c'; OLD = 'art/terra_b.json' if V_ == 'c' else 'art/c/terra_c.json'; L = json.load(open(R / f'art/{V_}/terra_{V_}.json')); B = json.load(open(R / OLD)); BR = '--break' in sys.argv; key = lambda s: re.split('[（(]', s)[0]; bad = 0
T = {}
for f in (R / 'research/factions').glob('*.json'):
    d = json.load(open(f))
    if isinstance(d, dict) and 'ties' in d and 'people' in d:
        for t in d['ties']: T.setdefault(frozenset((key(t['a']), key(t['b']))), []).append(t)
squeeze = lambda s: re.sub(r'\s', '', s); cache = {}
def real(e):
    p = next((q for q in (R / 'research/raw' / e['src'], R / 'research' / e['src']) if q.exists()), None)
    if p is None: return False
    cache.setdefault(p, squeeze(p.read_text(errors='ignore'))); return squeeze(e['q'])[:18] in cache[p]
ties = [t[:2] for t in L['ties']] + ([['苍苔', '提丰']] if BR else [])
for a, b in ties:
    m = T.get(frozenset((a, b)), []); n = sum(real(e) for t in m for e in t['ev'])
    if not n: bad += 1; print('没有依据：', a, b, '（找到关系', len(m), '条）')
print('线', len(ties), '没有依据', bad); A = {tuple(t[:2]) for t in B['ties']}; C = {tuple(t[:2]) for t in L['ties']}; print('比上一版：多线', C - A, '少线', A - C, '| 多人', set(L['people']) - set(B['people']), '少人', set(B['people']) - set(L['people']))
none = [n for n in L['people'] if not any(n in t for t in C)]; print('没有线的人', none or '无', '| 没有头像文件', [n for n in L['people'] if not (R / f'references/people/avatar/头像_{n}.png').exists()] or '无')
code = ''.join((R / 'art' / V_ / f).read_text() for f in (f'terra_comp_{V_}.py', f'terra_world_{V_}.py')); print('用到裁剪立绘', [w for w in ('people/raw', '立绘_', 'busts(') if w in code] or '无')
q = json.load(open(R / f'out/terra_{V_}_boxes.json')); X = q['box']; k = q['k']
if BR: X = X + [['头像', '假', *next(b for b in X if b[0] == '国名')[2:]]]
def ov(a, b): w = min(a[4], b[4]) - max(a[2], b[2]); h = min(a[5], b[5]) - max(a[3], b[3]); return min(w, h) / k if w > 0 and h > 0 else 0
hit = [(a[0] + a[1], b[0] + b[1], round(ov(a, b), 1)) for i, a in enumerate(X) for b in X[i + 1:] if a[1] != b[1] and ov(a, b) > 1.5]; print('互相压住（重叠多少像素，按 1600 宽算）', hit or '无'); print('出画的', [a[:2] for a in X if a[2] < 0 or a[3] < 0 or a[4] > 1600 * k or a[5] > 1000 * k] or '无')
thr = []
for a, b, p in q['line']:
    p = np.array(p)
    for x in X:
        if x[0] == '头像' and x[1] not in (a, b):
            c = np.array([(x[2] + x[4]) / 2, (x[3] + x[5]) / 2]); r = (x[4] - x[2]) / 2
            if np.hypot(*(p - c).T).min() < r + 1: thr.append((a + '–' + b, x[1]))
print('线从别人头像底下穿过', thr or '无')
W = np.load(R / f'out/terra_world_{V_}.npz'); S = np.load(R / 'out/terra_sea.npz'); xx, yy = np.meshgrid(np.arange(110, 1140, 2.), np.arange(95, 745, 2.)); g = lambda a, s, x0=0, y0=0: cv2.remap(np.asarray(a, np.float32), ((xx - x0) * s).astype(np.float32), ((yy - y0) * s).astype(np.float32), cv2.INTER_LINEAR)
bk = g(S['water'], 3) > .5; seen = g(S['src'] == 1, 3) > .9; f = lambda n: g(W[n], 1 / float(W['res']), float(W['X0']), float(W['Y0'])); V = np.load(R / f"out/terra_world_{'b' if V_ == 'c' else 'c'}.npz"); f0 = lambda n: g(V[n], 1 / float(V['res']), float(V['X0']), float(V['Y0']))
for n, z in (('上一版', f0), (V_.upper() + ' 版', f)): wt = (z('d') < 0); m = seen & (z('pl') < .5); print(n, '水陆和书一致', f'{(wt == bk)[m].mean():.1%}', '书上的水画成了水', f'{wt[m & bk].mean():.1%}')
