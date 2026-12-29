#!/usr/bin/env python3
"""找出可能是同一个人、却写成两个名字的。用法：python3 -I same_person.py   列出来由人判断，确认的写进 decide.json 的 alias"""
import collections, json, pathlib, re
F = pathlib.Path(__file__).resolve().parents[1]; D = json.load(open(F / 'tools/decide.json')); al = D.get('alias', {}); bp = D.get('alias_by_part', {})
bases = json.load(open(F / 'tools/bases.json')); f2b = {f: b for b, fs in bases.items() for f in fs}; ok = {tuple(sorted(x)) for x in D.get('not_same', [])}
def nm(n, s):
    n = bp.get(s, {}).get(n, n)
    for _ in range(3): n = al.get(n, n)
    return f2b.get(n, n)
W = collections.defaultdict(set); who = collections.defaultdict(list)
for p in sorted((F / 'parts').glob('*.json')):
    if p.stem.startswith('roster'): continue
    for x in json.load(open(p))['people']:
        n = nm(x['name'], p.stem); who[n].append((p.stem, x.get('nation', ''), (x.get('why') or '')[:26]))
        for a in [x['name']] + x.get('aka', []):
            a = re.sub(r'（.*?）', '', a).strip('“”"')
            if len(a) > 1: W[a].add(n)
G = collections.defaultdict(set)
for a, ns in W.items():
    for i in ns:
        for j in ns:
            if i < j and (i, j) not in ok: G[(i, j)].add(a)
for (i, j), a in sorted(G.items(), key=lambda x: -len(x[1])): print(f"{i}{'*' if i in bases else ''} = {j}{'*' if j in bases else ''} ？ 都叫 {'、'.join(sorted(a)[:4])} | {who[i][0]} | {who[j][0]}")
print(len(G), '对')
