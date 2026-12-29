# 用法：python3 -I fetch_img.py 输出文件夹 文件名...   （PRTS 图片，按文件名取原图，同时记来源）
import sys, json, pathlib, subprocess, concurrent.futures as cf
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True); UA='terra-map-research/0.1 (non-commercial fan project)'
def url(ns):
    r=subprocess.run(['curl','-sS','-m','40','-A',UA,'-G','https://prts.wiki/api.php','--data-urlencode','action=query','--data-urlencode','titles='+'|'.join('文件:'+n for n in ns),'--data-urlencode','prop=imageinfo','--data-urlencode','iiprop=url|size','--data-urlencode','format=json','--data-urlencode','formatversion=2'],capture_output=True,text=True)
    return {p['title'].split(':',1)[1].replace(' ','_'):p['imageinfo'][0] for p in json.loads(r.stdout)['query']['pages'] if p.get('imageinfo')}
names=[n.replace(' ','_') for n in sys.argv[2:]]; info={}
for i in range(0,len(names),20): info.update(url(names[i:i+20]))
def dl(n):
    if n not in info: return 'missing',n
    f=out/n
    if not f.exists(): subprocess.run(['curl','-sS','-m','180','-A',UA,'-o',str(f),info[n]['url']])
    return f.stat().st_size if f.exists() else 'fail', n, info[n]['width'], info[n]['height']
with cf.ThreadPoolExecutor(6) as ex:
    for r in ex.map(dl,names): print(*r)
src=out/'来源.tsv'; old=src.read_text() if src.exists() else ''
src.write_text(old+''.join(f"{n}\t{info[n]['url']}\t鹰角网络，经 PRTS，2026-12-27\n" for n in names if n in info and n not in old))
