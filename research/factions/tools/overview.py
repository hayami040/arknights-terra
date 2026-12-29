#!/usr/bin/env python3
"""从二十国的文件生成 各国一览.md，并给 没有头像的重要人物.md 补上其余 17 国的备查表。用法：python3 -I overview.py"""
import collections, json, pathlib, re
F = pathlib.Path(__file__).resolve().parents[1]; CODE = dict(re.findall(r"'([^']+)': '([a-z-]+)'", open(F / 'tools/merge.py').read().split('CODE = {')[1].split('}')[0]))
DD = {cn: json.load(open(F / f'{c}.json')) for cn, c in CODE.items()}; ONE = {p['name'] for d in DD.values() for p in d['people'] if p['tier'] == 1}
o = ['# 各国一览\n', '由 `tools/overview.py` 从二十个势力的文件生成，不要手改。粗体是上图的代表（1 级）。关系后面的数字是强度：1 撑得起一条主线，2 次要；只列两头都上图的。\n', '| 势力 | 代表 | 人物 | 关系 | 跨国 |\n|---|---|---|---|---|']
for cn, d in DD.items(): o.append(f"| {cn} | {sum(p['tier'] == 1 for p in d['people'])} | {len(d['people'])} | {len(d['ties'])} | {sum('cross' in t for t in d['ties'])} |")
for cn, d in DD.items():
    P = {p['name']: p for p in d['people']}; o.append(f'\n## {cn}\n\n| 代表 | 在哪 | 分支 | 他是谁 |\n|---|---|---|---|')
    L = [p for p in d['people'] if p['tier'] == 1]
    for p in L: o.append(f"| **{p['name']}** | {p['place']} | {p['branch'] or '没有'} | {p['why']} |")
    inn = [t for t in d['ties'] if t['a'] in ONE and t['b'] in ONE and 'cross' not in t and t['strength'] < 3]; out = [t for t in d['ties'] if t['a'] in ONE and t['b'] in ONE and 'cross' in t and t['strength'] < 3]
    o.append('\n国内：\n' + '\n'.join(f"- {t['a']}和{t['b']}（{t['strength']}）：{t['summary']}" + ('（推断）' if t['status'] == '推断' else '') for t in inn))
    o.append('\n牵到外国：\n' + ('\n'.join(f"- {t['a']}（{t['cross'][0]}）和{t['b']}（{t['cross'][1]}）（{t['strength']}）：{t['summary']}" + ('（推断）' if t['status'] == '推断' else '') for t in out) or '- 两头都上图的没有'))
    lone = [p for p in L if p.get('lonely')]
    if lone: o.append('\n和本国其他代表没连上的：\n' + '\n'.join(f"- {'、'.join(q['name'] for q in lone if q['lonely'] == x)}：{x}" for x in dict.fromkeys(p['lonely'] for p in lone)))
(F / '各国一览.md').write_text('\n'.join(o) + '\n')
# 开头两节是人写的，从第一个国家开始全部由数据生成
old = (F / '没有头像的重要人物.md').read_text(); HAS = set(json.load(open(F / 'tools/enemy_avatar.json')))
m = re.split(r'\n## (?:乌萨斯|备查)', old)[0].rstrip() + '\n\n## 备查：每国不是干员的重要人物\n\n用户已定不上图（霜星、爱国者除外）。每国按关系分量排，前三国各十二位，其余各五位，由 `tools/overview.py` 从重查后的数据生成。带 * 的有官方敌人头像，没有下载。\n'
for k, (cn, d) in enumerate(DD.items()):
    S = collections.defaultdict(list); P = {p['name']: p for p in d['people']}
    for t in d['ties']:
        if t['strength'] < 3: S[t['a']].append((t['strength'], t['b'])); S[t['b']].append((t['strength'], t['a']))
    L = sorted((p for p in d['people'] if not p['op'] and p['nation'] == cn), key=lambda p: -sum((3 - s) * (2 if P[b]['op'] else 1) for s, b in S[p['name']]))[:12 if k < 3 else 5]
    if not L: continue
    m += f'\n### {cn}\n\n| 是谁 | 他是谁 | 牵着谁（粗体上图） |\n|---|---|---|\n' + '\n'.join(f"| {p['name']}{'*' if p['name'] in HAS else ''} | {p['why']} | " + '、'.join((f'**{b}**' if b in ONE else b) for s, b in sorted(S[p['name']], key=lambda x: (x[0], x[1] not in ONE))[:7]) + ' |' for p in L) + '\n'
(F / '没有头像的重要人物.md').write_text(m)
A = {}
for d in DD.values():
    for t in d['ties']: A[tuple(sorted((t['a'], t['b'])))] = t
N = {p['name']: p for d in DD.values() for p in d['people']}
print('人', len(N), '其中干员', sum(p['op'] for p in N.values()), '| 关系去重', len(A), collections.Counter(t['strength'] for t in A.values()), '推断', sum(t['status'] == '推断' for t in A.values()), '| 摘录', sum(len(t['ev']) for t in A.values()), '| 1 级', len(ONE), '| 跨国', sum('cross' in t for t in A.values()))
RO = json.load(open(F / 'roster.json'))['people']; none = [p['name'] for p in RO if p['faction'] != '联动' and not any(p['name'] in k for k in A)]; print('没有任何关系的干员', len(none), none)
