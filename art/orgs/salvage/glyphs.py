"""城名“雷亚-伊比利亚”。伊、比、利、亚四个字取自近景标题 art/near/iberia/title.svg（这个项目自己画的，照“昨日海”的写法），“雷”照同样的笔法新画：竖细长、横短、口字收方、点像小刀。
写 out/title.json（一组多边形，y 向下，字高 1000）和 site/orgs/salvage/title.js。用法：art/r.sh art/orgs/salvage/glyphs.py [看.png]"""
import json, pathlib, re, sys
from PIL import Image, ImageDraw
ROOT = pathlib.Path(__file__).resolve().parents[3]
src = [[tuple(map(float, q.split(','))) for q in p.split()] for p in re.findall(r'fill="#f1ead2" points="([^"]+)"', (ROOT / 'art/near/iberia/title.svg').read_text())]
X = lambda P: sum(x for x, _ in P) / len(P)
cuts = [(0, 640), (640, 1300), (1300, 1960), (1960, 2615)]; glyph = [[P for P in src if a <= X(P) < b] for a, b in cuts]
def shift(G, dx): return [[(x + dx, y) for x, y in P] for P in G]
def width(G): v = [x for P in G for x, _ in P]; return min(v), max(v)
H = 655; B = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
lei = [                                                            # 宽 520，高 655，竖笔 50、横笔 34，和近景那几个字同一套粗细
    [(40, 34), (240, 0), (260, 0), (460, 34), (260, 52), (240, 52)],                                     # 顶上一横，两头收尖，跟“亚”的那一横一样
    B(224, 40, 276, 300), [(10, 118), (490, 118), (490, 152), (10, 152)], B(10, 118, 52, 236), B(448, 118, 490, 236),      # 冖
    [(104, 184), (150, 192), (176, 226), (128, 218)], [(96, 252), (142, 260), (168, 294), (120, 286)], [(330, 226), (356, 192), (402, 184), (378, 218)], [(338, 294), (364, 260), (410, 252), (386, 286)],      # 四点
    B(70, 338, 430, 372), B(70, 338, 120, H), B(380, 338, 430, H), B(224, 338, 276, H), B(70, 484, 430, 514), B(70, H - 34, 430, H)]
dash = [[(0, 312), (150, 312), (138, 346), (12, 346)]]
order = [lei, glyph[3], dash, glyph[0], glyph[1], glyph[2], glyph[3]]; out, x = [], 0
for i, G in enumerate(order):
    a, b = width(G); out += shift(G, x - a); x += b - a + (70 if i in (1, 2) else 96)
turn = lambda P: P if sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) > 0 else P[::-1]          # 都按同一个方向走，叠着的地方才不会变成洞
out = [turn(P) for P in out]; W = x - 96; json.dump(dict(size=[W, H], polys=out), open(ROOT / 'art/orgs/salvage/out/title.json', 'w'))
d = ''.join('M' + 'L'.join(f'{round(px)} {round(py)}' for px, py in P) + 'Z' for P in out)
mark = json.load(open(ROOT / 'art/orgs/salvage/logo/mark.json')); x0, y0, w, h = mark['viewBox']
(ROOT / 'site/orgs/salvage/marks.js').write_text(f"""// 起重机徽记和城名，都是填充路径，颜色由外面给。
// 徽记照官方活动标志右上那座起重机描（references/near/iberia/活动预告_昨日海_01.jpg，见 art/orgs/salvage/logo/mark.py），底下的水线是把标志里的水面收成一道。
// 城名是自己画的，笔法照“昨日海”三个字（art/orgs/salvage/glyphs.py）。

export const MARK = {{ viewBox: {[x0, y0, w, h + 20]}, d: '{mark['arch']}{mark['arms']}{mark['key']}{mark['water']}' }}
export const TITLE = {{ viewBox: [0, 0, {round(W)}, {H}], d: '{d}' }}
""")
(ROOT / 'site/orgs/salvage/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h + 20}"><path fill="#f1ead2" d="{mark["arch"]}{mark["arms"]}{mark["key"]}{mark["water"]}"/></svg>\n')
if len(sys.argv) > 1:
    s = 3; I = Image.new('RGB', (round(W * .4) * s + 60, round(H * .4) * s + 60), '#0a3f49'); D = ImageDraw.Draw(I); [D.polygon([(30 + a * .4 * s, 30 + b * .4 * s) for a, b in P], fill='#efe6cc') for P in out]; I.resize((I.width // s, I.height // s), 1).save(sys.argv[1])
