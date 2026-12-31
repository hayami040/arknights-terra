#!/usr/bin/env python3
"""查介绍的写法。用法：python3 -I tools/site/people/check_style.py <代号>
查：三个字的分句（用 ../haruka-costume-essay 那支脚本）、每段怎么开头、口头禅和警句的字眼、一段太长、原话是不是逐字在原文里。只列出来，要不要改由写的人判断
"""
import collections
import json
import pathlib
import re
import subprocess
import sys
import tempfile

PROJECT = pathlib.Path(__file__).resolve().parents[3]
people = json.loads((PROJECT / f'research/people/{sys.argv[1]}.json').read_text('utf-8'))
people.pop('_words', None)
order = [(n, t) for n, one in people.items() for sec in one['bio'] for t in sec[1:]]
with tempfile.NamedTemporaryFile('w', suffix='.md', encoding='utf-8') as f:
    f.write('\n'.join(t for _, t in order))
    f.flush()
    print(subprocess.run([sys.executable, '-I', str(PROJECT.parent / 'haruka-costume-essay/tools/check_short_clauses.py'), f.name], capture_output=True, text=True).stdout.strip())
first = collections.Counter(t[:5] for _, t in order)
for n, one in people.items():
    paragraphs = [t for sec in one['bio'] for t in sec[1:]]
    said = [s for t in paragraphs for s in re.split('[。；]', t) if s]
    plain = [t[:9] for t in paragraphs if t.startswith((n, '她', '他', '它'))]
    begins = sum(s.startswith((n, '她', '他', '它')) for s in said)
    notes = []
    if len(plain) > 1 or (paragraphs and paragraphs[0].startswith(n)):
        notes.append(f'用名字或她他起段：{"、".join(plain)}')
    if begins * 2 > len(said):
        notes.append(f'{len(said)} 句里 {begins} 句用名字或她他开头')
    notes += [f'和别的段开头一样：{t[:9]}' for t in paragraphs if first[t[:5]] > 1]
    notes += [f'一段 {len(t)} 字：{t[:9]}' for t in paragraphs if len(t) > 145]
    for t in paragraphs:
        notes += [f'字眼“{w}”：…{t[max(0, t.find(w) - 8):t.find(w) + 10]}…' for w in ('总觉得', '我', '偏偏', '这就是', '恰恰', '或许这', '注定', '拼命', '终于', '彻底', '永远', '从此再', '原文', '没有说', '没有交代', '不仅', '更是') if w in t]
    if one.get('quote'):
        hit = subprocess.run(['grep', '-rlF', one['quote'].rstrip('。！？…'), str(PROJECT / 'research/raw')], capture_output=True, text=True).stdout
        if not hit:
            notes.append(f'原话在原文里找不到：{one["quote"]}')
    print(f'{n}：{sum(map(len, paragraphs))} 字' + ('；' + '；'.join(notes) if notes else ''))
