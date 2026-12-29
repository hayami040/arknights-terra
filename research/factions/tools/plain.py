"""把剧情原文洗成干净的纯文本，按活动拼成一个文件，给读剧情的帮手用。
用法：python3 -I plain.py 输出文件夹"""
import re,pathlib,collections,sys
R=pathlib.Path(__file__).resolve().parents[2]/'raw'; O=pathlib.Path(sys.argv[1]); O.mkdir(parents=True,exist_ok=True)
G=collections.defaultdict(list)
def clean(t):
    out=[]
    for l in t.split('\n'):
        l=l.strip()
        m=re.match(r'^\[name="([^"]*)"[^\]]*\]\s*(.*)$',l)
        if m: out.append(f'{m.group(1)}：{m.group(2)}'); continue
        m=re.search(r'\[multiline\(name="([^"]*)"[^\]]*\]\s*(.*)$',l)
        if m: out.append(f'{m.group(1)}：{m.group(2)}'); continue
        m=re.search(r'\[(?:Subtitle|Sticker|subtitle|sticker|animtext|AnimText)\(.*?text="([^"]*)"',l)
        if m: out.append('〔字幕〕'+m.group(1)); continue
        m=re.search(r'\[Decision\(options="([^"]*)"',l)
        if m: out.append('〔选项〕'+m.group(1)); continue
        if l.startswith('[') or l.startswith('{{') or l.startswith('<!--') or l.startswith('|') or l=='}}' or l.startswith('//'): continue
        if l: out.append(l)
    return '\n'.join(out)
def key(p):
    m=re.search(r'文本路径=([^|\n]+)',p.read_text()[:3000]); return m.group(1) if m else p.name
for d in ('story2','story_text'):
    for p in (R/d).glob('*.wiki'):
        t=p.read_text()
        if '干员密录' in p.name: continue
        m=re.search(r'剧情分组=([^|\n]+)',t[:3000]); g=(m.group(1) if m else '其他').strip()
        G[g].append((key(p),d+'/'+p.name,clean(t)))
for g,L in G.items():
    L.sort(); (O/(g.replace('/','_')+'.txt')).write_text('\n\n'.join(f'##### {n}\n{x}' for _,n,x in L))
print('活动',len(G))
