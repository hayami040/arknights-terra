#!/usr/bin/env python3
"""给一家的人抽剧情原文，收素材用。
用法（在项目文件夹里）：python3 -I tools/site/people/extract.py <代号> <输出文件夹>
出两样：<输出>/txt/<活动>__<关卡>__<BEG|END|NBT>.txt，去掉了代码，一行一句，“人名：台词”，没有人名的是旁白，画面上的字前面写着（字幕）（贴字）（选项）；<输出>/files.json，人 → 活动 → [[文件名, 说话句数], …]，0 句是只被提到。
顺便打印每个人：是不是干员、几条关系、在哪几场说了多少句。说话人的别名取自 research/factions/ 里的 aka，名字对不上的自己加 --alias 别名=网页上的名字
"""
import collections
import glob
import json
import os
import pathlib
import re
import sys

PROJECT = pathlib.Path(__file__).resolve().parents[3]
os.chdir(PROJECT)
code, out = sys.argv[1], pathlib.Path(sys.argv[2])
extra = dict(a.split('=') for a in sys.argv[3:] if '=' in a)
data = json.loads(pathlib.Path(f'site/data/orgs/{code}.json').read_text('utf-8'))
ties = data['ties'] + data['outside']
operators = {os.path.basename(f)[:-5] for f in glob.glob('research/raw/ops*/*.wiki')}
known = {}
for f in glob.glob('research/factions/*.json'):
    d = json.loads(pathlib.Path(f).read_text('utf-8'))
    for p in (d.get('people') or []) if isinstance(d, dict) else []:
        if isinstance(p, dict):
            known.setdefault(p['name'], set()).update(p.get('aka') or [])
alias = dict(extra)
for p in data['people']:
    for n in {p['name'], p['full'], *known.get(p['name'], ())}:
        if len(n) > 1 or n == p['name']:
            alias.setdefault(n, p['name'])
says, files = collections.defaultdict(collections.Counter), collections.defaultdict(lambda: collections.defaultdict(list))
(out / 'txt').mkdir(parents=True, exist_ok=True)
for f in sorted(glob.glob('research/raw/story*/*.wiki')):
    s = pathlib.Path(f).read_text('utf-8')
    m = re.search(r'剧情分组=([^\n|]*)', s)
    if not m:
        continue
    group, hit = m[1].strip().replace('/', '_'), collections.Counter()
    for a in re.findall(r'\[(?:name=|multiline\(name=)"([^"]*)"', s):
        if a in alias:
            hit[alias[a]] += 1
    for n, who in alias.items():
        if len(n) > 1 and who not in hit and n in s:
            hit[who] += 0
    if not hit:
        continue
    lines = []
    for x in s.split('\n'):
        x = x.strip()
        # 画面上的字也是正文：字幕、贴在画面上的字（日记、旁白，人物的下落常写在这里）、博士的选项。2026-12-31 以前只留了字幕，Guard 的死就这样漏掉了
        x = re.sub(r'^\[subtitle\(.*?text="([^"]*)".*$', r'（字幕）\1', x, flags=re.I)
        x = re.sub(r'^\[sticker\(.*?text="([^"]*)".*$', lambda m: '（贴字）' + re.sub(r'\\[nrt]', ' ', m[1]).strip(), x, flags=re.I)
        x = re.sub(r'^\[decision\(.*?options="([^"]*)".*$', r'（选项）\1', x, flags=re.I)
        x = re.sub(r'^\[(?:name=|multiline\(name=)"([^"]*)"[^\]]*\]', r'\1：', x, flags=re.I)
        x = re.sub(r'<[^>]{1,40}>|\[[^\]]*\]', '', x).strip()
        if x and not x.startswith(('//', '{{', '}}', '<!--')):
            lines.append(x)
    name = f'{group}__{os.path.basename(f)[:-5]}'
    (out / 'txt' / f'{name}.txt').write_text('\n'.join(lines), 'utf-8')
    for who, n in hit.items():
        says[who][group] += n
        files[who][group].append([name + '.txt', n])
(out / 'files.json').write_text(json.dumps(files, ensure_ascii=False, indent=1), 'utf-8')
for p in data['people']:
    n = p['name']
    mine = [t for t in ties if n in (t['a'], t['b'])]
    print(f"{n}｜{'干员' if n in operators else '配角'}｜关系 {len(mine)}，最要紧 {sum(t['strength'] == 1 for t in mine)}｜{p['why']}｜" + ('、'.join(f'{g} {c}' for g, c in says[n].most_common(8) if c) or '没有台词，只被提到：' + '、'.join(list(files[n])[:6])))
