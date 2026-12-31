#!/usr/bin/env python3
"""人物档案的介绍：research/people/<代号>.json → site/data/people/<代号>.json。
原稿里每个人有 facts（基础档案）、bio（[小标题, 段落…]，活动写成《名字》）、quote（可以没有）、basis（依据，不进网页）；"_words" 是这一家折行时不拆开的词。
用法（在项目文件夹里）：python3 -I tools/site/build_people.py [代号…]；不写代号就全部重出。写之前先查：人都对得上、没有空段、没有手打的中英空格。
"""
import json
import pathlib
import re
import sys

PROJECT = pathlib.Path(__file__).resolve().parents[2]
codes = sys.argv[1:] or [f.stem for f in sorted((PROJECT / 'research/people').glob('*.json'))]
for code in codes:
    people = json.loads((PROJECT / f'research/people/{code}.json').read_text('utf-8'))
    words = people.pop('_words', [])
    known = {p['name'] for p in json.loads((PROJECT / f'site/data/orgs/{code}.json').read_text('utf-8'))['people']}
    wrong = [f'{name}：不在这一家' for name in people if name not in known]
    for name, one in people.items():
        for title, *paragraphs in one['bio']:
            if not paragraphs or not all(p.strip() for p in paragraphs):
                wrong.append(f'{name}“{title}”：空段')
            wrong += [f'{name}“{title}”：中英文之间手打了空格' for p in paragraphs if re.search(r'[一-鿿] [A-Za-z0-9]|[A-Za-z0-9] [一-鿿]', p)]
        if not one.get('basis'):
            wrong.append(f'{name}：没写依据')
    if wrong:
        sys.exit('\n'.join(wrong))
    out = PROJECT / f'site/data/people/{code}.json'
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps({**({'_words': words} if words else {}), **{name: {k: v for k, v in one.items() if k != 'basis' and v} for name, one in people.items()}}, ensure_ascii=False, separators=(',', ':')) + '\n', 'utf-8')
    print(f'{code}：{len(people)} 人有介绍，还缺 {"、".join(sorted(known - people.keys())) or "无"}')
