#!/usr/bin/env python3
# 核对调研文件里的摘录是不是逐字出现在原文里。
# 用法：python3 -I check_ev.py 文件.json [更多]；加 --break 会故意改坏一句，用来确认检查真的会报错
import json, pathlib, re, sys

RAW = pathlib.Path(__file__).resolve().parent / 'raw'
args = [a for a in sys.argv[1:] if a != '--break']
broken = '--break' in sys.argv


def norm(s):
    s = re.sub(r"'''?|<[^>]+>|\{\{[^{}|]*\|([^{}]*)\}\}", lambda m: m.group(1) or '', s)
    return re.sub(r'[\s\u3000“”"「」…—\-~～]+', '', s)


cache, bad, total = {}, 0, 0
for a in args:
    d = json.load(open(a))
    ev = []
    for p in d.get('people', []):
        if p.get('place_quote'):
            ev.append((p['name'], p['place_quote'], p.get('place_src', '')))
    for t in d.get('ties', []):
        if not t.get('ev'):
            bad += 1
            print('没有证据', t['a'], t['b'])
        for e in t.get('ev', []):
            ev.append((t['a'] + '–' + t['b'], e['q'], e['src']))
    for p in d.get('places', []):
        for e in p.get('ev', []):
            ev.append((p['name'], e['q'], e['src']))
    if broken and ev:
        ev[0] = (ev[0][0], '这句原文里一定没有' + ev[0][1], ev[0][2])
    for who, q, src in ev:
        total += 1
        f = RAW / src
        if not f.is_file():
            bad += 1
            print('没有这个文件', who, src)
            continue
        if src not in cache:
            cache[src] = norm(f.read_text())
        if norm(q) not in cache[src]:
            bad += 1
            print('原文里找不到', who, '|', q[:40], '|', src)
print(f'共 {total} 条，错 {bad}')
