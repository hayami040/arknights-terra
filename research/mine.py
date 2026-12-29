#!/usr/bin/env python3
"""谁的档案或语音里提到了别国的谁。输出 research/raw/mentions.json 和一份摘要。只是线索，关系要人读过才算。"""
import collections, json, pathlib, re
R = pathlib.Path(__file__).resolve().parent; W = R / 'raw/ops2'
d = json.load(open(R.parent / 'references/terra-atlas-cn/characters.json'))['characters']; nat = {}
for c in d:
    if c.get('operator'): nat[c['name']] = [r for r in c['regionIds']] or [f.get('nation') or '?' for f in c['forms'][:1]]
SKIP = {'年','夕','令','望','余','黍','林','吽','阿','孑','矩','空','雪','梅','红','黑','W','苇草','安赛尔','折光','清道夫','地灵','夜刀','慕斯','月禾','格雷伊','左乐','艾拉','温蒂','断崖','杰克','深靛','灰烬','战车','霜华','闪击','双月','医生','导火索'}
txt = {n: '\n'.join((W / (n + s + '.wiki')).read_text() for s in ('', '__语音记录') if (W / (n + s + '.wiki')).exists()) for n in nat}
txt = {n: re.sub(r'\{\{VoiceData/word\|(日文|英文|韩文|中文-方言|意大利语|德语|俄语|西班牙语|法语)[^}]*\}\}', '', t) for n, t in txt.items()}
out = collections.defaultdict(list)
for a, t in txt.items():
    for b in nat:
        if a == b or b in SKIP or (len(b) == 1) or b in a or a in b: continue
        if set(nat[a]) & set(nat[b]): continue
        for m in re.finditer(re.escape(b), t):
            s = t[max(0, m.start() - 45):m.end() + 45].replace('\n', ' ')
            if re.search(r'相性|技能|召唤|编入|同时上场|加成|回合|攻击力|\[\[|干员列表|基建|控制中枢|心情|贸易站|制造站', s): continue
            out[a + '|' + b].append(s)
json.dump(out, open(R / 'raw/mentions.json', 'w'), ensure_ascii=False, indent=0)
pair = collections.defaultdict(lambda: [0, 0])
for k, v in out.items(): a, b = k.split('|'); key = tuple(sorted((a, b))); pair[key][0 if a == key[0] else 1] += len(v)
print(len(pair))
for (a, b), (x, y) in sorted(pair.items(), key=lambda q: -(min(q[1]) * 10 + sum(q[1])))[:150]: print(f"{a}({'/'.join(nat[a])})–{b}({'/'.join(nat[b])}) {x}/{y}", end='；')
