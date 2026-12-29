#!/usr/bin/env python3
"""用剧情脚本里的立绘编号反查：哪些说话人用的是干员立绘。结果写 tools/立绘认人.tsv
用法：python3 -I who_by_portrait.py"""
import collections, json, pathlib, re
F = pathlib.Path(__file__).resolve().parents[1]; RAW = F.parent / 'raw'
bases = json.load(open(F / 'tools/bases.json')); f2b = {f: b for b, fs in bases.items() for f in fs}; ID = {}
for d in ('ops2', 'ops_new'):
    for p in (RAW / d).glob('*.wiki'):
        m = re.search(r'\|干员id=(char_\d+_\w+)', p.read_text())
        if m: ID[m.group(1)] = f2b.get(p.stem, p.stem)
C = collections.defaultdict(collections.Counter)
for d in ('story2', 'story_text'):
    for p in (RAW / d).glob('*.wiki'):
        foc = None
        for l in p.read_text().split('\n'):
            m = re.match(r'\s*\[(?:Character|character|charslot|charSlot)\((.*)\)\]', l)
            if m:
                a = dict(re.findall(r'(\w+)\s*=\s*"?([^",)]*)"?', m.group(1))); k = a.get('focus', '1'); foc = a.get('name2') if k == '2' else a.get('name') if k in ('1', '', 'all') else a.get('name') if 'slot' in a else None; continue
            m = re.match(r'\s*\[name="([^"]+)"', l)
            if m and foc:
                i = re.match(r'(char_\d+_[a-z0-9]+)', foc); C[m.group(1)][ID.get(i.group(1), '?') if i else '非干员立绘'] += 1
with open(F / 'tools/立绘认人.tsv', 'w') as o:
    for n, c in sorted(C.items(), key=lambda x: -sum(x[1].values())):
        t = [(k, v) for k, v in c.most_common(3)]
        if t[0][0] not in ('非干员立绘', '?') and t[0][1] >= 4 and t[0][1] / sum(c.values()) > .5: o.write(f"{n}\t{t[0][0]}\t{t[0][1]}/{sum(c.values())}\n")
