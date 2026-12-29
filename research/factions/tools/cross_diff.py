#!/usr/bin/env python3
"""跨国线（两头都是干员、强度 1）前后对比：归属改动和逐条重查各影响了多少。用法：python3 -I tools/cross_diff.py"""
import json, pathlib, glob
F = pathlib.Path(__file__).resolve().parents[1]; V = F / 'versions/审查前'
new = {p['name']: p['faction'] for p in json.load(open(F / 'roster.json'))['people']}; old = {p['name']: p['faction'] for p in json.load(open(V / 'roster.json'))['people']}
def load(d):
    A = {}
    for f in d.glob('*.json'):
        x = json.load(open(f))
        if isinstance(x, dict) and isinstance(x.get('nation'), str):
            for t in x['ties']:
                if t['a'] in new and t['b'] in new: A[tuple(sorted((t['a'], t['b'])))] = t
    return A
A, B = load(V), load(F); cr = lambda k, fac: fac[k[0]] != fac[k[1]]
o1 = {k for k, t in A.items() if t['strength'] == 1 and cr(k, old)}; m1 = {k for k, t in A.items() if t['strength'] == 1 and cr(k, new)}; n1 = {k for k, t in B.items() if t['strength'] == 1 and cr(k, new)}
f = lambda S: '、'.join(sorted('–'.join(k) for k in S))
print('审查前', len(o1), '| 只改归属', len(m1), '（变成国内', len(o1 - m1), '，变成跨国', len(m1 - o1), '）| 再加逐条重查', len(n1))
print('变成国内：', f(o1 - m1)); print('变成跨国：', f(m1 - o1))
print('重查后升到 1', len(n1 - m1), f(n1 - m1)); print('重查后不再是 1', len(m1 - n1), '、'.join(f"{'–'.join(k)}（{B[k]['strength'] if k in B else '删'}）" for k in sorted(m1 - n1)))
print('一头在罗德岛的', sum('罗德岛' in (new[k[0]], new[k[1]]) for k in n1), '所有强度的跨国', sum(cr(k, new) for k in B), '之前', sum(cr(k, old) for k in A))
Y0 = {tuple(sorted((t['a'], t['b']))): t for t in json.load(open(V / 'yan.json'))['ties']}; y = json.load(open(F / 'yan.json')); Y1 = {tuple(sorted((t['a'], t['b']))): t for t in y['ties']}; one = {p['name'] for p in y['people'] if p['tier'] == 1}
print('炎的代表', sorted(one), '| 之前', sorted(p['name'] for p in json.load(open(V / 'yan.json'))['people'] if p['tier'] == 1) == sorted(one))
for k in sorted({k for k in Y0 | Y1 if set(k) <= one}):
    a, b = Y0.get(k), Y1.get(k); s = lambda t: t and t['strength']
    print('  ', '–'.join(k), s(a), '→', s(b), '' if s(a) == s(b) else '★', '|', a and a['summary'], '→', b and b['summary'])
