"""河谷对面的工厂。没有官方画面，原文只有“庞大的钢铁身躯”和“灯火通明”（AW-ST5 日落已久），所以只有几块黑的大块头和一排排暖黄小窗，不编烟囱、管道、招牌"""
from citykit import *
MAT = {'steel': ('#1a2121', .6, 0), 'dark': ('#161c1c', .8, 0), 'edge': ('#465049', .6, 0), 'win': ('#e0b468', .7, 1.2), 'dim': ('#8a6c3c', .7, .7)}
B = [(-.30, .34, 1.05, .46, .52), (.42, .30, .44, .56, .40), (-.62, -.18, .52, .50, .34), (.02, -.12, .66, .40, .42), (.62, -.24, .42, .46, .28), (-.30, -.56, .70, .30, .20), (.34, -.60, .46, .30, .16)]


def build(m):
    r = random.Random(5)
    for x, y, w, d, h in B:
        m.box('steel', x, y, -.3, w, d, h + .3); m.box('dark', x, y, h, w * .94, d * .9, .012)
        for s in (-1, 1): m.box('edge', x, y + s * d * .485, h, w, .022, .026)
        for s in (-1, 1): m.box('edge', x + s * w * .49, y, h, .022, d, .026)
        n = max(2, round(w / .15))          # 锯齿采光顶：大厂房才有的平行屋脊，只做体块
        for i in range(n): X = x - w / 2 + (i + .5) * w / n; m.add('steel', [(X - w / n * .42, y - d * .40, h), (X + w / n * .42, y - d * .40, h), (X + w / n * .42, y + d * .40, h), (X - w / n * .42, y + d * .40, h), (X + w / n * .30, y - d * .40, h + .055), (X + w / n * .30, y + d * .40, h + .055)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)])
        for i in range(max(3, round(w / .12)) + 1): m.box('dark', x - w / 2 + i * w / max(3, round(w / .12)), y - d / 2 - .006, -.1, .022, .02, h + .1)
        for f in range(max(1, int(h / .105))):
            z = .05 + f * .105; k = max(4, int(w / .042))
            for i in range(k):
                if r.random() < (.72 if f % 2 == 0 else .38): m.box('win' if r.random() < .7 else 'dim', x - w / 2 + (i + .5) * w / k, y - d / 2 - .008, z, w / k * .60, .012, .034)
