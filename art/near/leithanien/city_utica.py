"""乌提卡：没有外景图，只照 ZT-6“假面”/BEG 的文字搭——一座老高塔，围着许多尖顶钟楼，大大小小的作坊，金属拼接的路面；LE 里说它是“破败的小城”。钟楼的样子借 Avg_44_i01.png 前排的小尖顶。半径 1 约 188 像素（3200 宽）"""
import math, random
from citykit import *
from small import gable, cone, belfry, tree
MAT = {'plate': ('#4a4550', .55, 0), 'seam': ('#231f28', .9, 0), 'edge': ('#6c6470', .6, 0), 'wall': ('#8a7c76', .85, 0), 'wall2': ('#6f625f', .85, 0), 'roof': ('#6d5f66', .75, 0), 'roof2': ('#54474c', .8, 0), 'roof3': ('#7c6c6c', .8, 0), 'rust': ('#6e4034', .85, 0), 'old': ('#9a8c86', .85, 0), 'dark': ('#1d1920', .9, 0), 'tip': ('#7b6b76', .6, 0), 'win': ('#e0a868', .7, 1.7), 'red': ('#643a32', .95, 0), 'red2': ('#7d4636', .95, 0)}
def build(m):
    r = random.Random(7); o = [(-.96, -.30), (-.62, -.80), (-.05, -.94), (.55, -.84), (.94, -.40), (.98, .28), (.62, .82), (-.02, .96), (-.60, .80), (-.95, .30)]; m.prism('plate', o, -.3, .02); m.wall('edge', o, -.12, .165, .028)
    for p, q in (((-.95, -.02), (.96, -.10)), ((-.20, -.93), (-.16, .92)), ((.42, -.86), (.40, .88))): m.beam('seam', (*p, .018), (*q, .018), .022, .006)          # 地块之间的缝
    tx, ty = 0, .16
    for z0, z1, w0, w1 in ((-.2, .10, .30, .28), (.10, .30, .235, .215), (.30, .62, .180, .168), (.62, .66, .20, .20), (.66, .98, .155, .146), (.98, 1.03, .19, .19)): m.prism('old', poly(8, w0, .39, tx, ty), z0, z1, w1 / w0)
    for i in range(8):                                                   # 塔身的壁柱，好把一整面影子分开
        a = i * math.pi / 4 + .39; x, y = math.cos(a), math.sin(a); m.prism('wall', poly(4, .030, a, tx + .222 * x, ty + .222 * y), 0, .56, .5); m.box('old', tx + .162 * x, ty + .162 * y, .30, .028, .028, .70, a)
        m.box('wall', tx + .165 * x, ty + .165 * y, 1.03, .030, .030, .15, a); cone(m, 'tip', tx + .178 * x, ty + .178 * y, .026, 1.18, 1.32, 4, a)
    m.prism('dark', poly(8, .115, .39, tx, ty), 1.03, 1.18); m.prism('old', poly(8, .175, .39, tx, ty), 1.18, 1.21); cone(m, 'roof', tx, ty, .165, 1.21, 1.62, 8); m.box('tip', tx, ty, 1.58, .012, .012, .12)
    for z, a in ((.44, -1.57), (.80, -1.57), (.78, -.78), (.40, -2.36)): m.box('win', tx + .168 * math.cos(a), ty + .168 * math.sin(a), z, .018, .012, .046, a + math.pi / 2)
    B = [(-.40, .30), (-.66, .10), (-.42, -.18), (-.70, -.34), (-.20, -.46), (.24, -.30), (.16, -.72), (.56, -.52), (.66, -.06), (.40, .20), (.70, .40), (.30, .66), (-.24, .68), (-.58, .54)]; K = []
    for i, (x, y) in enumerate(B): w = r.uniform(.072, .098) if i not in (2, 8) else .115; h = r.uniform(.20, .32) + (.14 if i in (2, 8) else 0); belfry(m, 'wall' if i % 3 else 'old', 'roof' if i % 2 else 'tip', 'dark', x, y, w, h, r.uniform(.22, .32), 'win' if i % 4 == 1 else None); K.append((x, y, w * .9))
    G_ = .118; lane = lambda x, y: abs(x + .18 + .02 * math.sin(y * 5)) < .038 or abs(x - .41) < .032 or abs(y + .06) < .040 or abs(math.hypot(x - tx, y - ty) - .37) < .035          # 三条街加一圈绕塔的街
    y = -.88
    while y < .92:                                                       # 作坊和住家：一排排挨着，屋脊大多东西向、缓坡；几栋锯齿顶的长作坊
        x = -.94 + r.uniform(0, .05); d = r.uniform(.080, .100)
        while x < .94:
            w = r.uniform(.075, .150); c = (x + w / 2, y + r.uniform(-.008, .008))
            if inside(c, [(p * .925, q * .925) for p, q in o]) and math.hypot(c[0] - tx, c[1] - ty) > .315 and all(math.hypot(c[0] - a, c[1] - b) > k * .78 + w * .26 for a, b, k in K) and not lane(*c):
                q = r.random(); h = r.uniform(.050, .110) * (1.25 if math.hypot(*c) < .6 else .9)
                if q < .05: tree(m, r.choice(['red', 'red2']), *c, .048, 6, x); tree(m, 'red', c[0] + .045, c[1] + .02, .038, 6, x)
                elif q < .15 and w > .12: [gable(m, 'wall2', 'roof', c[0] - w / 2 + w * (j + .5) / 3, c[1], d * .95, w / 3.1, h, .042, math.pi / 2) for j in range(3)]
                else:
                    t = r.random() < .62; gable(m, r.choice(['wall', 'wall2', 'wall2']), r.choice(['roof', 'roof', 'roof2', 'roof3', 'rust' if r.random() < .5 else 'roof']), *c, *((w * .96, d * .90) if t else (d * .90, w * .96)), h, r.uniform(.030, .050) if t else r.uniform(.045, .065), 0 if t else math.pi / 2)
                    if r.random() < .26: m.box('win', c[0] + r.uniform(-.25, .25) * w, y - d * .47, h * .35, .016, .010, .024)
                    if r.random() < .22: m.box('wall2', c[0] + w * .25, c[1] + d * .1, h, .014, .014, .075)
            x += w + .006
        y += d + .014
    for x, y in ((-.52, -.52), (.36, -.12), (.52, .62), (-.78, .28)): m.box('wall2', x, y, 0, .03, .03, .26)          # 作坊的烟囱
