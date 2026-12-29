#!/usr/bin/env python3
# 取 PRTS 页面的原始文本。用法：python3 -I fetch_prts.py 输出文件夹 页名 [页名...]
import sys, json, pathlib, subprocess, urllib.parse, concurrent.futures as cf
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
UA = 'terra-map-research/0.1 (non-commercial fan project)'
def get(t):
    f = out / (t.replace('/', '__').replace(':', '_') + '.wiki')
    if f.exists() and f.stat().st_size > 50: return t, f.stat().st_size, 'have'
    q = urllib.parse.urlencode({'action':'parse','page':t,'prop':'wikitext','format':'json','redirects':1,'formatversion':2})
    r = subprocess.run(['curl','-sS','-m','40','-A',UA,'https://prts.wiki/api.php?'+q],capture_output=True,text=True)
    try:
        j = json.loads(r.stdout)
        if 'error' in j: return t, 0, j['error'].get('code')
        w = j['parse']['wikitext']; f.write_text('<!-- https://prts.wiki/w/%s 取于 2026-12-27 -->\n' % t + w); return t, len(w), 'ok'
    except Exception as e: return t, 0, (r.stdout[:120] or r.stderr[:120]).replace('\n',' ')
with cf.ThreadPoolExecutor(5) as ex:
    for t, n, s in ex.map(get, sys.argv[2:]): print(s, n, t)
