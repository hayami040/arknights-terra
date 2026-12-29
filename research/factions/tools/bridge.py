#!/usr/bin/env python3
"""给没连上本国主网的 1 级，找他隔着谁连过去（只走强度 1、2，两头都是干员）。用法：python3 -I bridge.py"""
import collections, json, pathlib, re
F = pathlib.Path(__file__).resolve().parents[1]; CODE = dict(re.findall(r"'([^']+)': '([a-z-]+)'", open(F / 'tools/merge.py').read().split('CODE = {')[1].split('}')[0]))
G = collections.defaultdict(dict); ONE = {}; NA = {}
for cn, c in CODE.items():
    d = json.load(open(F / f'{c}.json')); ONE[cn] = [p['name'] for p in d['people'] if p['tier'] == 1]; ops = {p['name'] for p in d['people'] if p['op'] or p['tier'] == 1}; NA.update({p['name']: p['nation'] for p in d['people']})
    for t in d['ties']:
        if t['strength'] <= 2 and t['a'] in ops and t['b'] in ops: G[t['a']][t['b']] = t['strength']; G[t['b']][t['a']] = t['strength']
for cn, L in ONE.items():
    S = set(L); left = set(L); comps = []
    while left:
        st, comp = [left.pop()], set()
        while st:
            x = st.pop(); comp.add(x); st += [y for y in G[x] if y in S and y not in comp]
        left -= comp; comps.append(comp)
    main = max(comps, key=len)
    for comp in comps:
        if comp is main: continue
        q, prev = collections.deque(comp), {x: None for x in comp}; hit = None
        while q and not hit:
            x = q.popleft()
            for y in sorted(G[x], key=lambda y: (NA.get(y) != cn, G[x][y])):
                if y not in prev:
                    prev[y] = x; q.append(y)
                    if y in main: hit = y; break
        path = []
        while hit: path.append(hit); hit = prev[hit]
        print(cn, '、'.join(sorted(comp)), '|', ' – '.join(f"{x}[{NA.get(x)}]" for x in reversed(path)))
