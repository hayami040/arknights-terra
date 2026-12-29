#!/usr/bin/env python3
"""查远景：每条线有没有原文、每国有没有人和线、画面用的是不是只有头像。用法：python3 -I check_far.py [--break]"""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent; L = json.load(open(R.parent / 'art/terra.json')); T = []
for f in ('far_a', 'far_b', 'far_c', 'sui', 'lungmen', 'places'): T += [(f, t) for t in json.load(open(R / (f + '.json')))['ties']]
key = lambda s: re.split('[（(]', s)[0]; ties = [t[:2] for t in L['ties']] + ([['苍苔', '提丰']] if '--break' in sys.argv else []); bad = 0; seen = set()
for a, b in ties:
    m = [(f, t) for f, t in T if {key(t['a']), key(t['b'])} == {a, b} and t.get('ev')]
    if not m: bad += 1; print('没有依据', a, b); continue
    f, t = min(m, key=lambda x: x[1]['strength']); na, nb = L['people'][a]['nation'], L['people'][b]['nation']; seen |= {na, nb}; print(f"{a}（{na}）–{b}（{nb}） {t['strength']} 级 {t['status']} | {t['summary']} | {t['ev'][0]['q'][:36]}{'  ← 同一国' if na == nb else ''}")
print('没有线的势力', [n for n in L['nations'] if n not in seen]); code = (R.parent / 'art/terra_comp.py').read_text(); art = [p for p in ('people/raw', '立绘_', 'place.figure', 'busts(') if p in code]; miss = [n for n in L['people'] if not (R.parent / f'references/people/avatar/头像_{n}.png').exists()]
print('画面里的裁剪立绘', art or '无', '| 缺头像', miss or '无'); print(f'共 {len(ties)} 条，没有依据 {bad}，人物 {len(L["people"])}，势力 {len(L["nations"])}')
