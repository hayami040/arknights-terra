#!/usr/bin/env python3
"""合成 roster.json：标签和出身对得上的由程序定，其余用三份逐个看过原文的结果；最后盖上 roster_decide.json 里的人工决定。
用法：python3 -I build_roster.py"""
import collections, json, pathlib
F = pathlib.Path(__file__).resolve().parents[1]
forms = json.load(open(F / 'tools/forms.json')); B = collections.OrderedDict()
for f in forms: B.setdefault(f['base'], []).append(f)
seen = {p['name']: p for i in (1, 2, 3) for p in json.load(open(F / f'parts/roster_{i}.json'))['people']}
dec = json.load(open(F / 'tools/roster_decide.json')); WORK = {x['name']: x for x in json.load(open(F / 'tools/roster_work.json'))}
n = lambda x: {'炎-龙门': '炎', '东国': '东', '龙门': '炎', '阿戈尔地区': '阿戈尔', '汐斯塔（独立城邦）': '汐斯塔'}.get(x, x)
br = {'炎-岁': '岁家', '罗德岛-精英干员': '罗德岛精英干员'}
out = []
for b, fs in B.items():
    tags = [dict(form=f['form'], 国家=f['nation'], 势力=f['group'], 队伍=f['team'], 隐藏势力=f['hidden'].replace(';;', '、').replace(',', '-'), src=f['src']) for f in fs]
    r = dict(name=b, forms=[f['form'] for f in fs], avatar=f'头像_{b}.png'.replace(' ', '_'), rarity=max(f['rarity'] for f in fs), tags=tags,
             born='/'.join(dict.fromkeys(f['born'] for f in fs if f['born'])) or '没写', since=fs[0]['date'], new=fs[0]['new'] and fs[0]['form'] == b)
    p = seen.get(b); tb = next((x for f in fs for x in (f['team'], f['group']) if x), '') or ('龙门' if any(f['nation'] == '炎-龙门' for f in fs) else '')
    if p:
        r.update(faction=p['faction'], alt=p.get('alt', ''), status=p['status'], branch=p.get('branch') or br.get(tb, tb), reason=p['reason'],
                 place_quote=p.get('place_quote', ''), place_src=p.get('place_src', ''), how='逐个看原文')
    else:
        f = fs[0]
        r.update(faction=n(f['nation']), alt='', status='明确', branch=br.get(tb, tb), reason='标签和出身地一致', place_quote='【出身地】' + f['born'], place_src=f['src'], how='程序比对')
    if b in dec: r.update(dec[b]); r['how'] += '，合并时改过' if p else '，合并时补过'
    # 用户 2026-12-27 定的规矩：标签写了具体国家的照标签；写罗德岛或空着的，看戏最重的那段剧情里他为谁做事；
    # 两边都站得住的放故国。能天使是唯一的例外，用户定了留拉特兰。逐个的理由在 roster_work.json（独立审查写的，引文我核过）
    w = WORK.get(b)
    if w:
        if w['建议'] != r['faction']: r['home'] = w['现在']   # 老家，画图时用它连回去
        r.update(faction=w['建议'], alt=w['两可'], status='明确', reason=w['理由'], place_quote=w['q'].split('：', 1)[1] if '：' in w['q'][:20] else w['q'], place_src=w['src'], how='看为谁做事')
    elif r['faction'] != '联动': r['status'] = '明确'
    out.append(r)
(F / 'roster.json').write_text(json.dumps(dict(made='2026-12-27', source='https://prts.wiki/w/干员一览/干员id', forms=len(forms), count=len(out), people=out), ensure_ascii=False, indent=1))
print(len(out), len(forms)); print(collections.Counter(p['faction'] for p in out).most_common()); print('待定', [(p['name'], p['faction'], p['alt']) for p in out if p['status'] == '待定'])
print('搬了家的', [(p['name'], p['home'], p['faction']) for p in out if p.get('home')])
