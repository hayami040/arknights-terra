# 列出 PRTS 一个分类下的全部页名。用法：python3 -I fac_cat.py 分类名 输出.txt
import json, subprocess, sys
UA = 'terra-map-research/0.1 (non-commercial fan project)'
L, ex = [], {}
while True:
    p = dict(action='query', list='categorymembers', cmtitle='分类:' + sys.argv[1], cmlimit='500', format='json', formatversion='2', **ex)
    a = ['curl', '-sS', '-m', '40', '-A', UA, '-G', 'https://prts.wiki/api.php']
    for k, v in p.items(): a += ['--data-urlencode', f'{k}={v}']
    j = json.loads(subprocess.run(a, capture_output=True, text=True).stdout)
    L += [x['title'] for x in j['query']['categorymembers']]
    if 'continue' not in j: break
    ex = j['continue']
open(sys.argv[2], 'w').write('\n'.join(L)); print(sys.argv[1], len(L))
