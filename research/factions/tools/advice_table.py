#!/usr/bin/env python3
"""把 给远景的建议.md 里的两张表换成最新数据。用法：python3 -I tools/advice_table.py（文件里要有 @@TABLE@@、@@MORE@@，或已生成过的标记段）"""
import json, pathlib, re
F = pathlib.Path(__file__).resolve().parents[1]; R = F.parents[1]
X = json.load(open(F / '跨国关系.json'))['ties']; A = {tuple(sorted((t['a'], t['b']))): t for t in X}; c = json.load(open(R / 'art/c/terra_c.json'))
L = [(t['a'], t['b']) if isinstance(t, dict) else tuple(t[:2]) for t in c['ties']]; ppl = c['people']; N = list(ppl) if isinstance(ppl, dict) else [p[0] if isinstance(p, list) else p['name'] for p in ppl]
row = lambda a, b: f"| {a}–{b} | {A[tuple(sorted((a, b)))]['summary']} |"
tab = '\n'.join(row(a, b) for a, b in L if {a, b} != {'锏', '临光'}) + '\n' + row('锏', '哈洛德').replace('锏–哈洛德', '锏–哈洛德（换上的）')
H = {frozenset(x) for x in L} | {frozenset(('锏', '哈洛德'))}
more = '\n'.join(f"- {t['a']}–{t['b']}：{t['summary']}" for t in X if t['strength'] == 1 and t['a'] in N and t['b'] in N and frozenset((t['a'], t['b'])) not in H)
p = F / '给远景的建议.md'; s = p.read_text()
for k, v in (('TABLE', tab), ('MORE', more)): s = re.sub(rf'@@{k}@@|<!--{k}-->.*?<!--/{k}-->', lambda m: v if '@@' in m.group(0) else v, s, flags=re.S)
p.write_text(s)
low = [(a, b, A[tuple(sorted((a, b)))]['strength']) for a, b in L if A[tuple(sorted((a, b)))]['strength'] != 1]; print('现有的线里不是强度 1 的', low)
