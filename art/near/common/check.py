"""查一国近景：线有没有原文、强度对不对；人和一级代表名单一不一致；谁压住谁、谁出画、线从没从别人头像底下过；有没有用立绘；镜头和太阳方向是不是远景那套；地形和远景对不对得上；共用脚本有没有被改过。
用法：go.sh <国> check [--w 1600|3200] [--tag 代号] [--break 故意放一条没依据的线，应该报 1 条]     全过时最后一行是“全部通过”，退出码 0；有问题退出码 1
有意不守的写进 nation.json 的 waive：{"没有线的人": ["聆音"]}，会照样列出来，但不算没过。"""
import hashlib, json, pathlib, re, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation; from nation import key
L, opt, ARGS = nation.args(__doc__); R = nation.ROOT; BR = '--break' in ARGS; WV = L.get('waive', {}); FAIL = []
def say(name, bad, note=''):
    """一条检查：bad 为空就是过"""
    w = [x for x in bad if (x if isinstance(x, str) else str(x)) in WV.get(name, [])] if isinstance(bad, list) else []; rest = [x for x in bad if x not in w] if isinstance(bad, list) else bad; print(('过    ' if not rest else '没过  ') + name + '：' + (str(rest) if rest else '无') + (f'（本国声明不守：{w}）' if w else '') + note); rest and FAIL.append(name)

Q = json.load(open(R / f'research/factions/{L["id"]}.json')); X_ = json.load(open(R / 'research/factions/跨国关系.json'))['ties']; T = {}; cache = {}; sq = lambda s: re.sub(r'\s', '', s)
for t in Q['ties'] + X_: T.setdefault(frozenset((key(t['a']), key(t['b']))), []).append(t)
def real(e):
    p = next((q for q in (R / 'research/raw' / e['src'], R / 'research' / e['src']) if q.exists()), None)
    if p is None: return False
    cache.setdefault(p, sq(p.read_text(errors='ignore'))); return sq(e['q'])[:18] in cache[p]
t1 = {p['name'] for p in Q['people'] if p.get('tier') == 1}; ties = [tuple(t) for t in L['ties']] + [tuple(t[:3]) for t in L['out']]; bad = 0
if BR: s = sorted(t1); ties.append(next(((a, b, 1) for i, a in enumerate(s) for b in s[i + 1:] if frozenset((a, b)) not in T), (s[0], '不存在的人', 1)))
for a, b, st in ties:
    m = T.get(frozenset((a, b)), []); n = sum(real(e) for t in m for e in t['ev']); ok = bool(n) and any(t['strength'] == st for t in m); bad += not ok; print('  ', a, b, '强度', st, '原文', n, '句', m[0]['summary'] if m else '', '' if ok else f'← 没有依据或强度不对（表里的强度：{sorted({t["strength"] for t in m}) or "没有这条"}）')
print('线', len(ties), '没有依据', bad); bad and FAIL.append('线的依据'); on = {x for t in ties for x in t[:2]}; dr = {frozenset(x[:2]) for x in ties}
say('人和一级名单不一致', sorted(set(L['people']) ^ t1), f'（画了 {len(L["people"])} 人，名单 {len(t1)} 人）'); say('没有线的人', sorted(t1 - on)); say('强度 1 漏画', sorted({'–'.join((key(t['a']), key(t['b']))) for t in Q['ties'] if t['strength'] == 1 and key(t['a']) in t1 and key(t['b']) in t1 and frozenset((key(t['a']), key(t['b']))) not in dr})); say('画外线的人其实在本国名单里', [b for _, b, *_ in L['out'] if b in t1])

f = L['wdir'] / 'boxes.json'
if not f.exists(): nation.die(f'还没有 {f.relative_to(R)}，先跑 paint')
B = json.load(open(f)); X, k = B['box'], B['k']; ov = lambda a, b: (lambda w, h: min(w, h) / k if w > 0 and h > 0 else 0)(min(a['box'][2], b['box'][2]) - max(a['box'][0], b['box'][0]), min(a['box'][3], b['box'][3]) - max(a['box'][1], b['box'][1])); Y = [x for x in X if x['kind'] != '城']; inn = lambda p, b: ((p[:, 0] > b[0]) & (p[:, 0] < b[2]) & (p[:, 1] > b[1]) & (p[:, 1] < b[3])).any()
say('图是旧的（名单里的线和图上的不一样）', sorted({'–'.join(sorted(x)) for x in {frozenset((l['a'], l['b'])) for l in B['line']} ^ {frozenset(t[:2]) for t in L['ties'] + L['out']}}) + [x['name'] for x in X if x['kind'] == '头像' and [round(q, 1) for q in x['at']] != [round(q, 1) for q in L['people'].get(x['name'], [0, 0])]])
say('头像、名字、城名、标题互相压住', [(a['name'], b['name'], round(ov(a, b), 1)) for i, a in enumerate(Y) for b in Y[i + 1:] if a['name'] != b['name'] and ov(a, b) > 1]); say('出画', [x['kind'] + x['name'] for x in Y if x['box'][0] < 0 or x['box'][1] < 0 or x['box'][2] > B['w'] or x['box'][3] > B['h']]); thr, txt, gone = [], [], []
for l in B['line']:
    p = np.array(l['points']); n = l['a'] + '–' + l['b']
    for x in Y:
        b = x['box']
        if x['kind'] == '头像' and x['name'] not in (l['a'], l['b']): c = np.array([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]); (np.hypot(*(p - c).T).min() < (b[3] - b[1]) / 2 + 2 * k) and thr.append((n, x['name']))
        if x['kind'] != '头像' and inn(p, b): txt.append((n, x['name']))
    if not l['out'] and not ((p[:, 0] > 0) & (p[:, 0] < B['w']) & (p[:, 1] > 0) & (p[:, 1] < B['h'])).all(): gone.append(n)
say('线从别人头像底下过', thr)
far_ = [l['a'] + '–' + l['b'] for l in B['line'] if l['out'] and ((np.array(l['points'])[-1] > [0, 0]) & (np.array(l['points'])[-1] < [B['w'], B['h']])).all()]; far_ and print('提醒  朝外的线在画面里就淡没了，看不出往外走（把人挪近那一侧的画边，或者加大 out_len）：', far_)
say('线压字', txt); say('国内的线跑出画面', gone); say('没画出标题字', [] if any(x['kind'] == '标题' for x in X) else ['标题']); say('有城没画进来', [q['name'] for n, q in L['cities'].items() if not any(x['kind'] == '城' and x.get('id') == n for x in X)])
hd = round(float(np.median([x['box'][2] - x['box'][0] for x in X if x['kind'] == '头像'])) * 3200 / B['w']) if L['people'] else 124; print('城宽（按 3200 宽的成品算，像素）', {x['name']: round((x['box'][2] - x['box'][0]) * 3200 / B['w']) for x in X if x['kind'] == '城'}, '头像', hd); say('头像大小不是 124 上下', [hd] if abs(hd - 124) > 4 else [])
say('用到立绘', [p.name for p in list(L['home_dir'].glob('*.py')) + list(nation.COMMON.glob('*.py')) if p.name != 'check.py' and re.search(r'people/raw|立绘_|out/people|busts\(', p.read_text())])

D = np.load(L['wdir'] / 'render.npz'); F = L['far']; s = D['suns']; print('太阳（渲染时量的：方位、高度、强度）', s.round(2).tolist(), '本国写的高度', L['SUN']['el'], '| 镜头俯角、朝向', D['look'].round(2).tolist())
say('太阳方向和远景不一样', [float(a) for a, e, p in s if abs((a - F['sun']['az'] + 180) % 360 - 180) > .1 and p > 0]); say('太阳高度和本国写的不一样', [float(e) for a, e, p in s if abs(e - L['SUN']['el']) > .1 and p > 0]); say('镜头方向和远景不一样', [] if abs(D['look'][0] - F['camera']['pitch']) < .01 and abs(D['look'][1] - F['camera']['yaw']) < .01 else D['look'].tolist())
import agree; r = agree.report(L); say('地形和远景对不上', [f'{q} {r[q]:.2%}' for q, m in (('水陆一致', .995), ('版图一致', .996), ('江一致', .998)) if r[q] < m and L['has_sea']])

md = lambda p: hashlib.md5(p.read_bytes()).hexdigest(); fp = nation.COMMON / '指纹.json'
if fp.exists():
    J = json.load(open(fp)); say('共用脚本或炎国原件被改过', [n for n, m in J.items() if not (nation.NEAR / n).exists() or md(nation.NEAR / n) != m]); own = [p.name for p in L['home_dir'].iterdir() if (nation.COMMON / p.name).exists() and p.suffix in ('.py', '.sh')]; own and print('本国用了自己改过的副本：', own, '（进度文件里要写改了什么、为什么）')
print('全部通过' if not FAIL else f'没过 {len(FAIL)} 条：{FAIL}'); sys.exit(1 if FAIL else 0)
