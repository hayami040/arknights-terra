#!/usr/bin/env python3
"""批量取 PRTS 原文，同时最多 3 个请求（共用规矩的上限）。遇到 403 或验证码就停。
用法：python3 -I fac_fetch.py 名单.txt 输出文件夹 [每次几页，默认 20]   名单一行一个页名"""
import concurrent.futures as cf, json, pathlib, subprocess, sys, threading

UA = 'terra-map-research/0.1 (non-commercial fan project)'
titles = [n for n in open(sys.argv[1]).read().split('\n') if n]
out = pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
step = int(sys.argv[3]) if len(sys.argv) > 3 else 20
stop = threading.Event()


def file(t):
    return out / (t.replace('/', '__').replace(':', '_') + '.wiki')


def call(g, extra):
    a = ['curl', '-sS', '-m', '90', '-A', UA, 'https://prts.wiki/api.php', '-w', '\n%{http_code}']
    p = dict(action='query', prop='revisions', rvprop='content', rvslots='main', redirects='1',
             format='json', formatversion='2', titles='|'.join(g), **extra)
    for k, v in p.items():
        a += ['--data-urlencode', f'{k}={v}']
    r = subprocess.run(a, capture_output=True, text=True)
    body, _, code = r.stdout.rpartition('\n')
    if code != '200':
        stop.set()
        raise RuntimeError(f'HTTP {code} {r.stderr[:80]}')
    return json.loads(body)


def get(g):
    if stop.is_set():
        return 0
    ok, extra = 0, {}
    try:
        while True:
            j = call(g, extra)
            q = j['query']
            back = {x['to']: x['from'] for x in q.get('redirects', []) + q.get('normalized', [])}
            for p in q['pages']:
                t = back.get(p['title'], p['title'])
                t = back.get(t, t)
                if p.get('missing') or not p.get('revisions'):
                    continue
                file(t).write_text(f"<!-- https://prts.wiki/w/{t} 取于 2026-12-27 -->\n"
                                   + p['revisions'][0]['slots']['main']['content'])
                ok += 1
            if 'continue' not in j:
                break
            extra = j['continue']
    except Exception as e:
        print('出错', e)
    return ok


todo = [t for t in titles if not file(t).exists()]
with cf.ThreadPoolExecutor(3) as ex:
    R = list(ex.map(get, [todo[i:i + step] for i in range(0, len(todo), step)]))
print('要取', len(todo), '取到', sum(R))
left = [t for t in todo if not file(t).exists()]
print('没取到', len(left), left[:40])
