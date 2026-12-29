#!/usr/bin/env python3
"""取干员头像，同时最多 3 个请求，记来源。用法：python3 -I fac_avatar.py 名单.txt 输出文件夹   名单一行一个干员名"""
import concurrent.futures as cf, json, pathlib, subprocess, sys
UA = 'terra-map-research/0.1 (non-commercial fan project)'
out = pathlib.Path(sys.argv[2]); names = [n for n in open(sys.argv[1]).read().split('\n') if n]
want = [f'头像_{n}.png'.replace(' ', '_') for n in names]; todo = [n for n in want if not (out / n).exists()]
def info(ns):
    a = ['curl', '-sS', '-m', '40', '-A', UA, 'https://prts.wiki/api.php']
    for k, v in dict(action='query', titles='|'.join('文件:' + n for n in ns), prop='imageinfo', iiprop='url|size', format='json', formatversion='2').items(): a += ['--data-urlencode', f'{k}={v}']
    q = json.loads(subprocess.run(a, capture_output=True, text=True).stdout)['query']['pages']
    return {p['title'].split(':', 1)[1].replace(' ', '_'): p['imageinfo'][0]['url'] for p in q if p.get('imageinfo')}
U = {}
with cf.ThreadPoolExecutor(3) as ex:
    for d in ex.map(info, [todo[i:i + 40] for i in range(0, len(todo), 40)]): U.update(d)
def dl(n):
    if n in U: subprocess.run(['curl', '-sSf', '-m', '60', '-A', UA, '-o', str(out / n), U[n]])
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(dl, todo))
src = out / '来源.tsv'; old = src.read_text() if src.exists() else ''
src.write_text(old + ''.join(f"{n}\t{U[n]}\t鹰角网络，经 PRTS，2026-12-27\n" for n in todo if n in U and (out / n).exists() and n not in old))
print('要取', len(todo), '取到', sum((out / n).exists() for n in todo), '没有', [n for n in want if not (out / n).exists()])
