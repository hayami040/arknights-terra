"""给零号公路的每段关系挑一句原话，写进 routezero.json 的 extra。只从 research/factions/rim-billiton.json 已有的摘录里挑，
逐字核对原文文件里真有这句；一个字不手写。字对得上不等于意思没变：换一句之前先读原文前后十行，
不是当面对这个人说的写进 TO，不是整句的写进 PART 并写明省掉了什么；没写进去的，脚本会停下。用法（在项目文件夹里）：python3 -I tools/site/orgs/routezero_quotes.py"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[3]
FILE = ROOT / 'tools/site/orgs/routezero.json'
ALIAS = {'珊比': '塔妮', '时隙': '阿梅利亚'}          # 剧情原话里叫的是这两个名字，信上要写明
SPEAKER = {'塔妮': '珊比', '阿梅利亚': '时隙', '塔妮父亲': '亨特', 'From爸爸': '亨特', '塔妮母亲': '麦迪森', 'From妈妈': '麦迪森', '严厉的先生': '利亚姆·坎贝尔', '优雅的夫人': '米娅·坎贝尔'}
PICK = {('安洁莉娜', '珊比'): 0, ('安洁莉娜', '时隙'): 1, ('嘉辛塔', '时隙'): 1, ('珊比', '嘉辛塔'): 2, ('珊比', '伊娜拉'): 0, ('珊比', '亨特'): 1,
        ('珊比', '麦迪森'): 1, ('嘉辛塔', '利亚姆·坎贝尔'): 1, ('时隙', '阿什顿'): 1, ('珊比', '时隙'): 0, ('安洁莉娜', '嘉辛塔'): 1, ('嘉辛塔', '米娅·坎贝尔'): 0,
        ('安洁莉娜', '乌露露'): 1, ('珊比', '太阳谷维修员'): 1, ('伊娜拉', '太阳谷维修员'): 1}
LETTER = {('嘉辛塔', '利亚姆·坎贝尔'): '利亚姆·坎贝尔'}          # 摘录标的是“档案”，档案里这一段是父亲写来的信
TO = {('安洁莉娜', '嘉辛塔'): '乌露露', ('时隙', '阿什顿'): '公司职员'}          # 不是当面说的，信上写明对谁说
PART = {('珊比', '麦迪森'): '前面省了“杂七杂八说了这么多，”',
        ('珊比', '亨特'): '前面省了“不聊这些。记得帮我们拍点照片！”', ('珊比', '时隙'): '前面省了“但说实话，还是阿梅更厉害。”',
        ('嘉辛塔', '利亚姆·坎贝尔'): '前面省了“自从你生病之后，”和更早的几句；说的是在南境的照片里看见她笑'}          # 都读过前后文，意思没变
LATE = {'伊娜拉': [('story2/TO-3 露营奇“叽”__END.wiki', '那么……奶奶留下的遗物，该不会是——不，一定是……'), ('story2/TO-9 绘我们的黎明__END.wiki', '她现在只为自己能找到奶奶丢失的遗物喜极而泣')]}
plan = json.loads(FILE.read_text())
ties = {(t['a'], t['b']): t for t in json.loads((ROOT / 'research/factions/rim-billiton.json').read_text())['ties']}
inside = {pair for pair in ties if set(pair) <= set(plan['members'])}
assert inside == set(PICK), inside ^ set(PICK)
extra = {name: {'alias': alias} for name, alias in ALIAS.items()}
for pair, number in PICK.items():
    line = ties[pair]['ev'][number]
    assert line['q'] in (ROOT / 'research/raw' / line['src']).read_text(), ('原文里没有这句', pair, line)
    whole = next(l for l in (ROOT / 'research/raw' / line['src']).read_text().split('\n') if line['q'] in l).split(']')[-1].strip()
    assert whole == line['q'] or pair in PART, ('不是整句，先读前后文', pair, whole)
    who = LETTER.get(pair) or SPEAKER.get(line['who'], line['who'])
    assert who in pair, (pair, who)
    for me, other in (pair, pair[::-1]):
        extra.setdefault(me, {}).setdefault('quotes', {})[other] = {'who': who, 'text': line['q'], **({'to': TO[pair]} if pair in TO else {})}
for (a, b), tie in ties.items():          # 关系文件标“推断”的，信上在名字后面写“推断”
    if tie['status'] == '推断' and (a in plan['members']) != (b in plan['members']):
        me, other = (a, b) if a in plan['members'] else (b, a)
        extra.setdefault(me, {}).setdefault('inferred', []).append(other)
for name, proofs in LATE.items():          # 已去世的，信上写明；原文没有一句直说，靠“遗物”两处
    for src, q in proofs: assert q in (ROOT / 'research/raw' / src).read_text(), ('原文里没有这句', name, q)
    extra.setdefault(name, {})['late'] = True
plan['extra'] = extra
FILE.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + '\n')
print(len(PICK), '句，原文都对得上')
