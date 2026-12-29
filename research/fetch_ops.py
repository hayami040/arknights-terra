#!/usr/bin/env python3
"""从 PRTS 取全部干员的档案和语音原文，一次请求取 40 页，比逐页取快得多。
用法：python3 -I fetch_ops.py 名单.txt 输出文件夹"""
import concurrent.futures as cf, json, pathlib, subprocess, sys

names = [n for n in open(sys.argv[1]).read().split('\n') if n]
out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
UA = 'terra-map-research/0.1 (non-commercial fan project)'


def file(t): return out / (t.replace('/', '__').replace(':', '_') + '.wiki')


titles = [t for n in names for t in (n, n + '/语音记录') if not file(t).exists()]
groups = [titles[i:i + 20] for i in range(0, len(titles), 20)]


def get(g):
    r = subprocess.run(['curl', '-sS', '-m', '50', '-A', UA, 'https://prts.wiki/api.php',
                        '--data-urlencode', 'action=query', '--data-urlencode', 'prop=revisions', '--data-urlencode', 'rvprop=content',
                        '--data-urlencode', 'rvslots=main', '--data-urlencode', 'redirects=1', '--data-urlencode', 'format=json',
                        '--data-urlencode', 'formatversion=2', '--data-urlencode', 'titles=' + '|'.join(g)], capture_output=True, text=True)
    try: q = json.loads(r.stdout)['query']
    except Exception: return 0, [(r.stdout or r.stderr)[:120]]
    back = {x['to']: x['from'] for x in q.get('redirects', [])}; ok = 0; miss = []
    for p in q['pages']:
        t = back.get(p['title'], p['title'])
        if p.get('missing') or not p.get('revisions'): miss.append(t); continue
        file(t).write_text(f"<!-- https://prts.wiki/w/{t} 取于 2026-12-27 -->\n" + p['revisions'][0]['slots']['main']['content']); ok += 1
    return ok, miss


with cf.ThreadPoolExecutor(5) as ex: R = list(ex.map(get, groups))
print('取到', sum(r[0] for r in R), '缺', [m for r in R for m in r[1]][:30])
