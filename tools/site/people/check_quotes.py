#!/usr/bin/env python3
"""核素材：帮手交回的每条是“事实 ‖ 逐字摘录 ‖ 文件名”，查摘录是不是真在那个文件里。
用法：python3 -I tools/site/people/check_quotes.py <extract.py 的输出文件夹> <素材文件夹>；预期最后一行“对不上 0”，对不上的自己回原文看
"""
import pathlib
import re
import sys

PROJECT = pathlib.Path(__file__).resolve().parents[3]
out, folder = map(pathlib.Path, sys.argv[1:3])
flat = lambda s: re.sub(r'[\s　]+', '', s)
cache, total, bad = {}, 0, 0


def text(name):
    if name not in cache:
        tries = (out / 'txt' / name, out / 'txt' / f'{name}.txt', PROJECT / 'research/raw' / name)
        path = next((p for p in tries if p.is_file()), None)
        cache[name] = path and flat(re.sub(r'<br>|\[[^\]]*\]', '', path.read_text('utf-8')))
    return cache[name]


for f in sorted(folder.glob('*.md')):
    for line in f.read_text('utf-8').splitlines():
        parts = [p.strip(' 　`|') for p in line.split('‖')]
        if len(parts) < 3:
            continue
        total += 1
        source = re.sub(r'（[^（]*$', '', parts[2]) if text(parts[2]) is None else parts[2]
        found = text(source)
        if found is None or not any(flat(q) in found for q in (parts[1], re.sub(r'（[^）]*）', '', parts[1]))):
            bad += 1
            print(f"{f.stem}：{'找不到文件 ' + parts[2][:50] if found is None else parts[1][:60] + ' ‖ ' + source[:40]}")
print(f'摘录 {total} 条，对不上 {bad}')
