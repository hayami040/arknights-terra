"""建一国的骨架：art/near/<国>/nation.json，另写一份 people_notes.txt（每个代表的地点和原文，定他站哪用）。已经有 nation.json 就不动它。
用法：go.sh <国> new [--id 远景里的代号，文件夹名和代号不同时才写]"""
import json, math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import nation; from nation import key
A = sys.argv[1:]; d = A[0] if A else nation.die(__doc__); i = A[A.index('--id') + 1] if '--id' in A else d.replace('_smoke_', ''); R = nation.ROOT; H = nation.NEAR / d
# 取景框和太阳高度抄自 docs/near-art/定稿总表.md（2026-12-27）；卡再改过就以卡为准
BOX = dict(yan=(850, 1185, 180, 390, 17), ursus=(490, 770, 80, 255, 17), laterano=(650, 810, 425, 525, 55), sami=(400, 536, 87, 172, 10), higashi=(966, 1102, 119, 204, 17), kazimierz=(472, 648, 205, 315, 17), columbia=(221, 498, 247, 420, 35), bolivar=(106, 346, 214, 364, 9), kjerag=(412, 524, 320, 390, 35), leithanien=(604, 780, 288, 398, 8), kazdel=(811, 915, 298, 363, 17), victoria=(512, 680, 394, 499, 17), minos=(320, 474, 410, 506, 35), siesta=(472, 562, 471, 527, 8), siracusa=(724, 820, 342, 402, 17), aegir=(650, 810, 662, 762, 17), rhodes=(726, 894, 536, 641, 17), sargon=(238, 548, 520, 714, 40), iberia=(570, 794, 552, 692, 22)); BOX['rim-billiton'] = (786, 1074, 426, 606, 55)
if i not in BOX: nation.die(f'不认识 {i}，有：{sorted(BOX)}')
if (H / 'nation.json').exists(): nation.die(f'art/near/{d}/nation.json 已经有了，不动它')
Q = json.load(open(R / f'research/factions/{i}.json')); F = json.load(open(R / 'art/d/terra_d.json')); X = json.load(open(R / 'research/factions/跨国关系.json'))['ties']; name = {'aegir': '阿戈尔', 'rhodes': '罗德岛'}.get(i) or next(n for n, q in F['nations'].items() if q['id'] == i); x0, x1, y0, y1, el = BOX[i]; t1 = [p for p in Q['people'] if p.get('tier') == 1]; T = [p['name'] for p in t1]; TT = [(key(t['a']), key(t['b']), t) for t in Q['ties']]
one = [[a, b, 1] for a, b, t in TT if a in T and b in T and t['strength'] == 1]; two = [(a, b, t['strength'], t['summary']) for a, b, t in TT if a in T and b in T and t['strength'] != 1]; on = {x for a, b, _ in one for x in (a, b)}; seen = set(); one = [t for t in one if not (frozenset(t[:2]) in seen or seen.add(frozenset(t[:2])))]
nat = {}          # 每个人是哪国的，好估他在远景里的方向
for f in (R / 'research/factions').glob('*.json'):
    q = json.load(open(f))
    if isinstance(q, dict) and 'people' in q and 'nation' in q:
        for p in q['people']: nat.setdefault(p['name'], p.get('nation') or q['nation'])
where = lambda n: [round(v) for v in (F['people'][n]['at'] if n in F['people'] else F['nations'].get(nat.get(n), {'at': None})['at'] or [])] or None; note = []; out = []
for n in T:
    if n in on: continue
    inn = [q for q in two if n in q[:2]]; ab = sorted(((t['strength'], b if a == n else a, t['summary']) for a, b, t in [(key(t['a']), key(t['b']), t) for t in Q['ties'] + X] if n in (a, b) and (b if a == n else a) not in T and nat.get(b if a == n else a) != name), key=lambda z: z[0]); ab = [z for z in ab if where(z[1])]
    note.append(f'{n} 没有强度 1 的国内线。国内强度 2、3：{[(a, b, s) for a, b, s, _ in inn] or "没有"}；朝外最强：{ab[:3] or "没有"}')
    if not inn and ab: out.append([n, ab[0][1], ab[0][0], where(ab[0][1])])
B = {"id": i, "name": name, "color": F['nations'][name]['color'], "camera": {"target": [round((x0 + x1) / 2, 1), round((y0 + y1) / 2, 1)], "dist": round((x1 - x0) / 2 / math.tan(math.radians(23.25)), 1), "fov": 46.5}, "sun": {"el": el}, "hero": "", "cities": {}, "hamlets": {}, "gain": {}, "glow": {}, "marks": {}, "keep": [], "title": {"svg": "title.svg", "at": [.80, .76], "size": .17, "color": "#ead9c3"}, "home": {n: "?" for n in T}, "ties": one, "out": out, "fixed": []}
if i == 'aegir': B.update(camera={"target": [738, 708], "dist": 186, "fov": 46.5}, sea=False, territory={"circle": [740, 698, 22]})
if i == 'rhodes': B.update(camera={"target": [814, 584], "dist": 190, "fov": 44}, territory={"circle": [819, 590, 30]}, hero="ship", cities={"ship": {"name": "罗德岛", "at": [819, 590], "r": 34, "hook": True, "label": False}})
H.mkdir(parents=True, exist_ok=True); s = json.dumps(B, ensure_ascii=False, indent=1); (H / 'nation.json').write_text(s)
(H / 'people_notes.txt').write_text('\n'.join([f'{name} 的代表 {len(T)} 位。home 按原文定，不照抄 place（炎国的坑：年的地点是归纳错的）。\n'] + [f"{p['name']}｜{p.get('place')}｜原文：{p.get('place_quote')}（{p.get('place_src')}）\n    {p.get('why')}" for p in t1] + ['\n代表之间强度 2、3 的线（挑几条补给线少的人，不全画）：'] + [f'  {a}–{b} {s} {m}' for a, b, s, m in two] + ['\n要留意的人：'] + note) + '\n')
print('建好', f'art/near/{d}/nation.json', '和 people_notes.txt；代表', len(T), '强度 1 的线', len(one), '朝外的线（自动挑的，要核）', out); print(*note, sep='\n'); print('接着填：cities、home（现在全是 ?）、hero；朝外的线对一遍 docs/near-art/定稿总表.md 本国那一行')
