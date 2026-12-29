#!/usr/bin/env python3
"""检查名单和三国关系文件。用法：python3 -I check_factions.py [--break]   --break 故意弄坏几处，确认检查会报错"""
import collections, json, pathlib, re, sys
F = pathlib.Path(__file__).resolve().parents[1]; AV = F.parent.parent / 'references/people/avatar'; brk = '--break' in sys.argv
NAT = '炎 乌萨斯 东 卡西米尔 哥伦比亚 玻利瓦尔 谢拉格 莱塔尼亚 维多利亚 米诺斯 汐斯塔 叙拉古 拉特兰 卡兹戴尔 雷姆必拓 萨尔贡 伊比利亚 萨米 罗德岛 阿戈尔'.split()
bases = json.load(open(F / 'tools/bases.json')); forms = json.load(open(F / 'tools/forms.json')); bad = 0
def say(what, L):
    global bad; L = list(L); bad += bool(L); print('好' if not L else '错', what, L[:12])
R = json.load(open(F / 'roster.json'))['people']
if brk: R = R[1:]
say('名单和 PRTS 当天的一览一致', set(bases) ^ {p['name'] for p in R})
say('异格齐全', {f['form'] for f in forms} ^ {x for p in R for x in p['forms']})
say('没有重名', [n for n, k in collections.Counter(p['name'] for p in R).items() if k > 1])
say('归属只用 20 个势力（联动另列）', [p['name'] for p in R if p['faction'] not in NAT + ['联动']])
say('待定的都有两种选法', [p['name'] for p in R if p['status'] == '待定' and not p['alt']])
say('都有头像', [p['name'] for p in R if not (AV / p['avatar']).is_file()])
RF = {p['name']: p['faction'] for p in R}
CODE = dict(re.findall(r"'([^']+)': '([a-z-]+)'", open(F / 'tools/merge.py').read().split('CODE = {')[1].split('}')[0]))
ALL, DIFF = {}, []
ENEMY = ('霜星', '爱国者')   # 用户 2026-12-27 点过头：不是干员的人里只有这两位上图
for cn, c in CODE.items():
    d = json.load(open(F / f'{c}.json')); P = {p['name']: p for p in d['people']}; T = d['ties']; one = [n for n, p in P.items() if p['tier'] == 1]; home = [n for n, f in RF.items() if f == cn]
    if brk and c == 'yan': T = [t for t in T if one[0] not in (t['a'], t['b'])]
    able = {x for t in T if t['strength'] <= 2 and P[t['a']]['op'] and P[t['b']]['op'] for x in (t['a'], t['b'])} & set(home); low = min(6, len(able)); g = collections.defaultdict(set)
    for t in T:
        if t['a'] in one and t['b'] in one and t['strength'] <= 2: g[t['a']].add(t['b']); g[t['b']].add(t['a'])
    seen, best = set(), set()
    for s in one:
        if s in seen: continue
        comp, st = set(), [s]
        while st:
            x = st.pop()
            if x not in comp: comp.add(x); st += g[x]
        seen |= comp; best = max(best, comp, key=len)
    lone = set(one) - best
    print(f'—— {cn}：1 级 {len(one)}，没连上主网的 {len(lone)}')
    say('1 级人数够、不超过 12', [] if low <= len(one) <= 12 else [len(one), low])
    say('1 级都是本国的，都有头像，不是干员的只有用户点过头的', [n for n in one if P[n]['nation'] != cn or (not P[n]['op'] and n not in ENEMY) or not P[n]['avatar'] or not (AV / P[n]['avatar']).is_file()])
    say('没连上主网的都写了原因', [n for n in lone if not P[n].get('lonely')])
    say('没有头像的都是 3 级', [n for n, p in P.items() if not p['avatar'] and p['tier'] != 3])
    say('关系两头的人都在名单里', {x for t in T for x in (t['a'], t['b'])} - set(P))
    say('同一对人只有一条', [k for k, v in collections.Counter(tuple(sorted((t['a'], t['b']))) for t in T).items() if v > 1])
    say('每条都有摘录、级别和说法', [t['a'] + t['b'] for t in T if not t['ev'] or t['strength'] not in (1, 2, 3) or t['status'] not in ('明说', '推断') or not t['summary']])
    say('推断的都写了靠什么', [t['a'] + t['b'] for t in T if t['status'] == '推断' and not t['note']])
    say('归这国的干员一个不少，归属和名单一致', set(home) - set(P) | {n for n, p in P.items() if p['op'] and p['nation'] != RF.get(n)})
    say('每条关系都回原文重查过', [t['a'] + '–' + t['b'] for t in T if not t.get('checked')])
    say('每个人的介绍都重查过', [p['name'] for p in d['people'] if not p.get('checked')])
    for t in T:
        k = tuple(sorted((t['a'], t['b']))); v = (t['kind'], t['summary'], t['strength'], t['status'], t['note'])
        if ALL.setdefault(k, v) != v: DIFF.append('–'.join(k))
    say('没有联动角色', [n for n in P if RF.get(n) == '联动'])
say('同一对人在各国文件里写法一样', DIFF)
N = lambda x: '炎' if x.startswith('炎') else {'东国': '东', '阿戈尔地区': '阿戈尔'}.get(x, x)
say('标签写了具体国家的都照标签（能天使是用户定的例外，汐斯塔四位标签写哥伦比亚）', [p['name'] for p in R if p['faction'] not in ('联动', '汐斯塔') and p['name'] != '能天使' and (C := {N(x['国家']) for x in p['tags']} - {'罗德岛', ''}) and p['faction'] not in C | ({'罗德岛'} if any(x['国家'] == '罗德岛' for x in p['tags']) else set())])
print('有问题' if bad else '全部通过', bad)
