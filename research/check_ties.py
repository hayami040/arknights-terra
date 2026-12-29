#!/usr/bin/env python3
# 画上的每条线，在调研里有没有对应的关系、有没有原文。用法：python3 -I check_ties.py [--break]
import json, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parent; L = json.load(open(R.parent / 'art/layout.json')); T = []
for f in ('sui.json', 'lungmen.json', 'places.json'):
    for t in json.load(open(R / f))['ties']: T.append((f, t))
ties = [t[:2] for t in L['ties']] + ([['仇白', '星熊']] if '--break' in sys.argv else []); bad = 0
for a, b in ties:
    m = [(f, t) for f, t in T if {t['a'].split('（')[0], t['b'].split('（')[0]} == {a, b}]
    if not m or a not in L['people'] or b not in L['people']: bad += 1; print('没有依据', a, b); continue
    f, t = min(m, key=lambda x: x[1]['strength']); print(f"{a}–{b} | {t['strength']} 级 {t['status']} | {t['summary']} | {t['ev'][0]['q'][:34]} | {t['ev'][0]['src']}")
print(f'共 {len(ties)} 条，没有依据 {bad}')
