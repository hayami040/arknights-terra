#!/usr/bin/env python3
"""查重查稿：摘录逐字、说话人对不对、字数、备注里有没有工作话。用法：python3 -I check_fix.py fixes/某份.json [更多]"""
import json, pathlib, re, sys
F = pathlib.Path(__file__).resolve().parents[1]; RAW = F.parent / 'raw'; S = F / '_tmp/recheck'
bad = 0; C = {}; SPK = {}
norm = lambda s: re.sub(r'[\s\u3000“”"「」…—\-~～]+', '', re.sub(r"'''?|<[^>]+>|\{\{[^{}|]*\|([^{}]*)\}\}", lambda m: m.group(1) or '', s))
def text(src):
    if src not in C: p = RAW / src; raw = p.read_text() if p.is_file() else None; SPK[src] = set(re.findall(r'name\s*=\s*"([^"]+)"', raw or '')); C[src] = (norm(raw) if raw is not None else None, (S / 'clean' / src).read_text().split('\n') if (S / 'clean' / src).is_file() else None)
    return C[src]
def say(*a):
    global bad; bad += 1; print('  错', *a)
BAN = re.compile(r'第[一二三四五]句|前两句|后两句|上一轮|本章|本篇|合并|提名|这份|另一份|我读|我按|我写|kaz_|vic_|yan_|\bnote\b')
def quote(w, q, src, who=None):
    t, L = text(src)
    if t is None: say(w, '没有这个文件', src); return
    if norm(q) not in t: say(w, '原文里找不到', q[:30], src); return
    if who and L:
        k = [l for l in L if norm(q) in norm(l)]
        if k and not any(l.startswith(who + '：') or who == '旁白' and l.split('：')[0] not in SPK[src] or who.strip('？?') == '' for l in k): say(w, '说话人不对，原文是', k[0].split('：')[0][:20], '写的是', who)
for f in sys.argv[1:]:
    f = pathlib.Path(f); d = json.load(open(f)); code = f.stem; q = json.load(open(S / f'tasks/{code}_题.json'))
    if 'ties' in d:
        ids = [t['id'] for t in d['ties']]; miss = {x['id'] for x in q} - set(ids)
        if miss: say('漏交', sorted(miss)[:10])
        if len(ids) != len(set(ids)): say('id 重复')
        orig = {x['id']: x for x in q}
        for t in d['ties']:
            w = t['id'] + ' ' + t['a'] + '–' + t['b']
            if t.get('action') not in ('留', '改', '删', '换人'): say(w, 'action 不对')
            if not t.get('blind', {}).get('rel'): say(w, '没有 blind')
            o = orig.get(t['id'])
            if o and {o['a'], o['b']} != {t['a'], t['b']} and t.get('action') != '换人': say(w, '名字和题不一样，action 要写换人')
            if t.get('action') == '删': continue
            if not t.get('summary') or len(t['summary']) > 24: say(w, 'summary 空或太长', len(t.get('summary', '')))
            if not t.get('kind') or len(t['kind']) > 10: say(w, 'kind 空或太长')
            if t.get('strength') not in (1, 2, 3) or t.get('status') not in ('明说', '推断'): say(w, '强度或 status 不对')
            if not 1 <= len(t.get('ev', [])) <= 4 or t['strength'] == 1 and len(t['ev']) < 2: say(w, '摘录条数不对')
            if t['status'] == '推断' and not t.get('note'): say(w, '推断没写依据')
            if len(t.get('note', '')) > 80: say(w, 'note 太长')
            if BAN.search(t.get('note', '') + t['summary']): say(w, '有工作话', BAN.search(t.get('note', '') + t['summary']).group(0))
            for e in t.get('ev', []): quote(w, e['q'], e['src'], e.get('who'))
    else:
        miss = {x['name'] for x in q} ^ {p['name'] for p in d['people']}
        if miss: say('名单对不上', miss)
        for p in d['people']:
            if not p.get('why') or len(p['why']) > 36: say(p['name'], 'why 空或太长')
            if BAN.search(p.get('note', '') + p['why']): say(p['name'], '有工作话')
            if p.get('place_quote'): quote(p['name'], p['place_quote'], p['place_src'])
            elif not p['place'].startswith('没写'): say(p['name'], '写了地点没有原文')
    print(code, '条数', len(d.get('ties', d.get('people'))))
print('错', bad)
