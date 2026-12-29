"""把 out/orgs/lungmen/night/web/ 里的街和四块牌的光装进网页：python3 -I art/orgs/lungmen/night/install.py
只写 site/orgs/lungmen/ 的 glows.js 和 img/street-*、glow-*。先核对横竖两套都齐、大小对，再动手。"""
import json, pathlib, shutil, struct
ROOT = pathlib.Path(__file__).resolve().parents[4]; WEB = ROOT / 'out/orgs/lungmen/night/web'; SITE = ROOT / 'site/orgs/lungmen'; KEYS = ('gov', 'lgd', 'pl', 'lee'); G = json.loads((WEB / 'glows.json').read_text())
def size(p): b = p.read_bytes(); return struct.unpack('<HH', b[26:30]) if b[12:16] == b'VP8 ' else (1 + int.from_bytes(b[24:27], 'little'), 1 + int.from_bytes(b[27:30], 'little'))
for v, want in (('wide', (2880, 1800)), ('tall', (1640, 2360))):
    got = tuple(q & 0x3fff for q in size(WEB / f'street-{v}.webp')); assert got == want, (v, got); assert set(G[v]) == set(KEYS), G[v]
    for k in KEYS: w, h = size(WEB / f'glow-{v}-{k}.webp'); assert abs(w / 2 - G[v][k][2]) < 1 and abs(h / 2 - G[v][k][3]) < 1, (v, k, w, h, G[v][k])
files = [f'street-{v}.webp' for v in G] + [f'glow-{v}-{k}.webp' for v in G for k in KEYS]
for f in files: shutil.copyfile(WEB / f, SITE / 'img' / f)
(SITE / 'glows.js').write_text('// 每块牌照在街上的光，在底图上占哪一块 [左, 上, 宽, 高]。art/orgs/lungmen/night/install.py 写的\nexport const GLOWS = ' + json.dumps({v: G[v] for v in ('wide', 'tall')}) + '\n')
print('装好', len(files), '张图，共', round(sum((WEB / f).stat().st_size for f in files) / 1e6, 1), 'MB')
