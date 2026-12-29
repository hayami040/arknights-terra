import sys,json,subprocess,concurrent.futures as cf,re
def pages(p):
    r=subprocess.run(['curl','-sS','-m','25','-A','terra-map-research/0.1','-G','https://prts.wiki/api.php','--data-urlencode','action=query','--data-urlencode','list=allpages','--data-urlencode','apprefix='+p,'--data-urlencode','aplimit=300','--data-urlencode','format=json'],capture_output=True,text=True)
    try: return [x['title'] for x in json.loads(r.stdout)['query']['allpages'] if re.search(r'/(BEG|END|NBT)$',x['title'])]
    except Exception: return []
with cf.ThreadPoolExecutor(5) as ex:
    for p,l in zip(sys.argv[1:],ex.map(pages,sys.argv[1:])):
        print('#',p,len(l),file=sys.stderr)
        for t in l: print(t)
