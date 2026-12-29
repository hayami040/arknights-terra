#!/usr/bin/env python3
"""把上一轮的调研和帮手交的各份合成二十个势力的文件，另出一份跨国关系总表。
所有原稿先倒进一个池子；一条关系只要有一头是某国的人，就进那一国的文件，所以跨国的线两国都有。
人工的决定（级别、地点、叫法归并、哪条用哪句）全写在 decide.json，改完重跑就行。
用法：python3 -I merge.py            写成品
      python3 -I merge.py --draft 国名   只打印那一国的草稿"""
import collections, json, pathlib, re, sys
F = pathlib.Path(__file__).resolve().parents[1]; RS = F.parent; AV = RS.parent / 'references/people/avatar'
CODE = {'炎': 'yan', '乌萨斯': 'ursus', '拉特兰': 'laterano', '东': 'higashi', '卡西米尔': 'kazimierz', '哥伦比亚': 'columbia', '玻利瓦尔': 'bolivar', '谢拉格': 'kjerag',
        '莱塔尼亚': 'leithanien', '维多利亚': 'victoria', '米诺斯': 'minos', '汐斯塔': 'siesta', '叙拉古': 'siracusa', '卡兹戴尔': 'kazdel', '雷姆必拓': 'rim-billiton',
        '萨尔贡': 'sargon', '伊比利亚': 'iberia', '萨米': 'sami', '罗德岛': 'rhodes', '阿戈尔': 'aegir'}
bases = json.load(open(F / 'tools/bases.json')); form2base = {f: b for b, fs in bases.items() for f in fs}
D = json.load(open(F / 'tools/decide.json')); RO = {p['name']: p for p in json.load(open(F / 'roster.json'))['people']}
alias, by_part = D.get('alias', {}), D.get('alias_by_part', {})
want = sys.argv[sys.argv.index('--draft') + 1] if '--draft' in sys.argv else None
OLD = {'sui', 'lungmen', 'places'}
def nm(n, s):
    n = n.strip(); n = by_part.get(s, {}).get(n, n)
    for _ in range(3): n = alias.get(n, n)
    return form2base.get(n, n)
def nat(x):
    x = re.split('[（(/、]', x or '')[0].strip(); return {'炎-龙门': '炎', '炎国': '炎', '龙门': '炎', '东国': '东', '炎-岁': '炎'}.get(x, x)
SRCS = [(s, json.load(open(RS / f'{s}.json'))) for s in ('sui', 'lungmen', 'places', 'far_a', 'far_b', 'far_c')]
SRCS += [(p.stem, json.load(open(p))) for p in sorted((F / 'parts').glob('*.json')) if not p.stem.startswith('roster')]
P, T = collections.OrderedDict(), collections.OrderedDict()
for s, d in SRCS:
    for p in d['people']: P.setdefault(nm(p['name'], s), []).append((s, dict(p, nation=p.get('nation') or ('炎' if s in OLD else ''))))
    for t in d['ties']:
        a, b = nm(t['a'], s), nm(t['b'], s)
        if a == b: continue
        T.setdefault(tuple(sorted((a, b))), []).append((s, dict(t, a=a, b=b)))
        for n, k in ((a, 'a_nation'), (b, 'b_nation')):
            if n not in P: P[n] = [(s, dict(name=n, nation=t.get(k, ''), place='', note=''))] if t.get(k) else []
def nation(n):
    if n in RO: return RO[n]['faction']
    if n in D.get('nation', {}): return D['nation'][n]
    v = collections.Counter(nat(p.get('nation')) for s, p in P.get(n, []) if nat(p.get('nation')) not in ('', '没写', '不明')); return v.most_common(1)[0][0] if v else '没写'
NA = {n: nation(n) for n in P}
gone_all = set(D.get('drop_people', [])) | {n for n in RO if RO[n]['faction'] == '联动'}; drop = {tuple(sorted(x)) for x in D.get('drop_ties', [])}
def tie(k, L, c):
    o = {}
    for src in (D.get('ties', {}), D.get(c, {}).get('ties', {})): o = src.get('|'.join(k)) or src.get('|'.join(k[::-1])) or o
    L = sorted(L, key=lambda x: (x[1]['strength'], x[1]['status'] != '明说', x[0].startswith('far'))); best = L[0][1]
    if 'pick' in o: best = next((t for s, t in L if s == o['pick']), best)
    ev, seen = [], []
    for t in [dict(ev=o.get('ev_add', [])), best] + [t for _, t in L]:
        for e in t.get('ev', []):
            f, q = pathlib.Path(e['src']).name, re.sub(r'[\W_]+', '', e['q'])
            if len(ev) < 8 and not any(f == a and (q in b or b in q) for a, b in seen): seen.append((f, q)); ev.append(dict(q=e['q'], src=e['src']))
    r = dict(a=best['a'], b=best['b'], kind=best['kind'], strength=best['strength'], summary=best['summary'], status=best['status'], ev=ev,
             note='；'.join(dict.fromkeys(t['note'] for t in [best] + [t for _, t in L] if t.get('note'))), src_parts=sorted({s for s, _ in L}))
    r.update({x: v for x, v in o.items() if x not in ('pick', 'ev_add')})
    if NA[r['a']] != NA[r['b']]: r['cross'] = [NA[r['a']], NA[r['b']]]
    return r
PRE = dict(yan='炎', ursus='乌萨斯', laterano='拉特兰', hig='东', cas='卡西米尔', col='哥伦比亚', bol='玻利瓦尔', kje='谢拉格', lei='莱塔尼亚', vic='维多利亚', min='米诺斯', sie='汐斯塔', sir='叙拉古', kaz='卡兹戴尔', rim='雷姆必拓', sar='萨尔贡', ibe='伊比利亚', sam='萨米', rho='罗德岛')
def why(n, L, o):
    # 介绍优先用定了地点的那份，其次本国那份
    W = [(s, p['why']) for s, p in L if p.get('why')]; home = [w for s, w in W if PRE.get(s.rsplit('_', 1)[0]) == NA.get(n) or (NA.get(n) == '阿戈尔' and s[:3] in ('ibe', 'sam'))]
    return next((w for s, w in W if s == o.get('place_from')), None) or (home[-1] if home else W[-1][1] if W else '')
# —— 逐条重查的定稿（fixes/）盖在上面：一对人只有一份写法，哪国的文件里都一样
PAIR = json.load(open(F / 'tools/recheck_pairs.json')); FXT, FXP, ALT = {}, {}, {}; LOG = []
for f in sorted((F / 'fixes').glob('*.json')):
    d = json.load(open(f)); FXT.update({t['id']: t for t in d.get('ties', [])}); [FXP.setdefault(nm(p['name'], ''), p) for p in d.get('people', []) if nm(p['name'], '') == p['name']]; ALT.update({nm(p['name'], ''): p for p in d.get('people', []) if nm(p['name'], '') != p['name']})
FXT.update({k: dict(FXT.get(k, {}), **v) for k, v in json.load(open(F / 'tools/recheck_final.json')).items()} if (F / 'tools/recheck_final.json').is_file() else {})   # 我最后拍板的几条
for n, q in ALT.items(): FXP.setdefault(n, q)
G = {}
for k, L in T.items():
    if k not in drop and not set(k) & gone_all: G[k] = tie(k, L, next((c for c in CODE.values() if '|'.join(k) in D.get(c, {}).get('ties', {}) or '|'.join(k[::-1]) in D.get(c, {}).get('ties', {})), ''))
seen_fix, late = set(), []
def put(t, k0):
    a, b = nm(t['a'], ''), nm(t['b'], ''); k = tuple(sorted((a, b)))
    for n in k:
        if n not in NA: NA[n] = nation(n); LOG.append(f'新名字 {n}（{t["id"]}）')
    r = dict(a=a, b=b, **{x: t[x] for x in ('kind', 'strength', 'summary', 'status', 'ev')}, note=t.get('note', ''), src_parts=['recheck', t['id']], checked=True)
    if NA[a] != NA[b]: r['cross'] = [NA[a], NA[b]]
    G[k] = r; return k
for i, t in FXT.items():
    k0 = tuple(sorted(nm(x, '') for x in PAIR[i]))
    if t['action'] in ('删', '换人'): G.pop(k0, None); seen_fix.add(k0); late += [(k0, t)] if t['action'] == '换人' else []
    else: seen_fix.add(put(t, k0))
for k0, t in late:   # 换了人的：新的那一对如果自己也查过，就听它自己的
    k = tuple(sorted((nm(t['a'], ''), nm(t['b'], ''))))
    if k in seen_fix: LOG.append(f"换人后撞上已查过的一对 {t['id']} {k0} → {k}，没有覆盖"); continue
    seen_fix.add(put(t, k0))
miss = [k for k in G if k not in seen_fix]
(F / 'tools/recheck_log.json').write_text(json.dumps(dict(没重查到的=miss, 记事=LOG), ensure_ascii=False, indent=1))
WHO = collections.defaultdict(set)
for n, L in P.items():
    for s, p in L:
        for x in p.get('aka', []) + [p['name']]:
            if x not in D.get('drop_aka', {}).get(n, []): WHO[x].add(n)
SAME = {x for x, v in WHO.items() if len(v) > 1} | {'？？？'}
cross = {}
def lonely(n, ties, one):
    here = [t['b'] if t['a'] == n else t['a'] for t in ties if n in (t['a'], t['b']) and t['strength'] <= 2]; mate = [x for x in here if x in one]; out = [x for x in here if NA[x] != NA[n] and x in bases]; mid = [x for x in here if NA[x] == NA[n] and x not in one]
    s = f"国内代表里只连着{'、'.join(mate[:4])}" if mate else '和国内其他代表没有画得出的线'
    return s + (f"；牵向外国的有{'、'.join(f'{x}（{NA[x]}）' for x in out[:4])}" if out else '') + (f"；国内还连着{'、'.join(mid[:4])}" if mid and not out else '')
for cn, code in CODE.items():
    dc = D.get(code, {}); dp = dc.get('people', {}); no = gone_all | set(dc.get('drop_people', [])); nod = {tuple(sorted(x)) for x in dc.get('drop_ties', [])}
    ties = [dict(t) for k, t in G.items() if k not in nod and not set(k) & no and cn in (NA[k[0]], NA[k[1]])]
    while True:   # 不是干员、又没有一条强度 1 或 2 的，算路人，不收
        firm = {x for t in ties if t['strength'] <= 2 for x in (t['a'], t['b'])}; bad = [t for t in ties if not all(x in bases or x in firm for x in (t['a'], t['b']))]
        if not bad: break
        ties = [t for t in ties if t not in bad]
    names = dict.fromkeys([x for t in ties for x in (t['a'], t['b'])] + [n for n, r in RO.items() if r['faction'] == cn]); people = []
    for n in names:
        L = P.get(n, []); op = n in bases; o = dp.get(n, {}) if NA.get(n, cn) == cn else {}
        o = dict(D.get('people', {}).get(n, {}), **o); ps = [p for s, p in L if p.get('place_quote')]; pl = ps[-1] if ps else next((p for s, p in reversed(L) if p.get('place')), {})
        if o.get('place_from'): pl = next(p for s, p in L if s == o['place_from'] and p.get('place_quote'))
        get = lambda k, dv='': next((p[k] for s, p in reversed(L) if p.get(k)), dv)
        av = f'头像_{n}.png'.replace(' ', '_') if op else ''
        r = dict(name=n, aka=sorted(({a for s, p in L for a in p.get('aka', []) if a != n} | {p['name'] for s, p in L if p['name'] != n}) - set(D.get('drop_aka', {}).get(n, [])) - (set(bases) - set(bases.get(n, []))) - set(P)), op=op, nation=RO[n]['faction'] if op else NA[n],
                 branch=get('branch') or (RO[n]['branch'] if op else ''), tier=min(max(min([p.get('tier', 2) for s, p in L] or [3]), 2), 3) if op else 3, avatar=av,
                 place=pl.get('place') or '没写', place_quote=pl.get('place_quote', ''), place_src=pl.get('place_src', ''), why=why(n, L, o), note='；'.join(dict.fromkeys(p['note'] for s, p in L if p.get('note'))),
                 nominated=sum(p.get('tier') == 1 for s, p in L))
        if not op: r.pop('nominated')
        elif RO[n].get('home'): r['home'] = RO[n]['home']
        if n in D.get('groups', []): r['group'] = True   # 是一群人的统称，不是一个人
        r.update({k: v for k, v in o.items() if k not in ('place_from', 'lonely')})
        if n in FXP: r.update({k: FXP[n].get(k, '') for k in ('place', 'place_quote', 'place_src', 'branch', 'why', 'note')}, checked=True)
        if n in D.get('people_final', {}): r.update(D['people_final'][n], checked=True)   # 并过人的，介绍以这里为准
        people.append(r)
    for p in people: p['aka'] = [x for x in p['aka'] if x not in SAME]   # 两个人都用的叫法（老师、陛下、队长……）认不出是谁，不收
    people.sort(key=lambda p: (p['tier'], p['nation'] != cn, p['name'])); ties.sort(key=lambda t: t['strength'])
    one = [p['name'] for p in people if p['tier'] == 1]; comp = {n: {n} for n in one}
    for x in ties:
        if x['a'] in comp and x['b'] in comp and x['strength'] <= 2:
            m = comp[x['a']] | comp[x['b']]
            for n in m: comp[n] = m
    top = max(comp.values(), key=len, default=set())
    for p in people:
        if p['tier'] == 1 and p['name'] not in top: p['lonely'] = lonely(p['name'], ties, set(one))
    if want is None:
        out = dict(nation=cn, made='2026-12-27', people=people, ties=ties)
        if cn == '炎': out['places'] = [dict(p, from_part=s) for s, d in SRCS if s in OLD for p in d.get('places', [])]
        (F / f'{code}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1)); print(f"{cn}：人 {len(people)}，关系 {len(ties)}，强度 1 的 {sum(t['strength'] == 1 for t in ties)}，跨国 {sum('cross' in t for t in ties)}，1 级 {len(one)} {'、'.join(one)}")
        for t in ties:
            if 'cross' in t and t['a'] in bases and t['b'] in bases: cross[tuple(sorted((t['a'], t['b'])))] = t
    elif want == cn:
        S = collections.defaultdict(list); O = {p['name']: p for p in people}
        for t in ties:
            for a, b in ((t['a'], t['b']), (t['b'], t['a'])): S[a].append((t['strength'], b))
        for p in sorted(people, key=lambda p: (p['nation'] != cn, not p['op'], -sum(4 - s for s, _ in S[p['name']]))):
            if p['nation'] == cn: print(('干员' if p['op'] else '  非'), p['name'], '/'.join(p['aka'][:3]), '|', p['branch'], '|', p['place'][:22], '| 提名', p.get('nominated', '-'), '|', p['why'][:50], '|', ' '.join(f"{b}{s}" + ('' if O[b]['op'] else '°') + ('' if O[b]['nation'] == cn else f"[{O[b]['nation']}]") for s, b in sorted(S[p['name']])[:16]))
if want is None:
    X = sorted(cross.values(), key=lambda t: (t['strength'], t['status'] != '明说')); (F / '跨国关系.json').write_text(json.dumps(dict(made='2026-12-27', note='两头都是干员、分属两国的关系', ties=X), ensure_ascii=False, indent=1))
    print('跨国、两头都是干员', len(X), '强度 1', sum(t['strength'] == 1 for t in X))
    print('重查过的', len(seen_fix), '没重查到的', len(miss), '记事', len(LOG), *LOG[:12], sep='\n  ')
