"""伊比利亚的粗体块：试镜头、城的模型没到齐时占位用，不是成品。只搭官方图里最认得出的几个大形。半径 1，+Y 北，观众在南。"""
import math, random
from citykit import M, poly, inside
PAL = {'gangdu': ('#cfc9ba', '#34434a', '#ffd9a0'), 'granfaro': ('#cdc8bd', '#4a4f48', '#ffc98a'), 'dengta': ('#3a3f45', '#1c2126', '#ffc078'), 'yalong': ('#c9c3ba', '#6a5d55', '#ffc98a'), 'yanfeng': ('#aeb0ae', '#3d4348', '#ffc98a'), 'yanmo': ('#c9a598', '#dfd9d9', '#eeeed4'), 'peierduoni': ('#c4beb2', '#5a5348', '#ffc98a'), 'beidi': ('#9aa0a0', '#3b4448', '#ffc98a'), 'canlou': ('#8e9a9a', '#3b4448', '#ffc98a'), 'beidi2': ('#9aa0a0', '#3b4448', '#ffc98a')}
HULL = [(-.98, .10), (-.90, -.22), (-.55, -.46), (0, -.54), (.50, -.46), (.84, -.22), (1.06, .06), (.84, .30), (.45, .46), (-.1, .52), (-.62, .44), (-.90, .28)]


def arc(m, k, pts, w, h):
    for p, q in zip(pts, pts[1:]): m.beam(k, p, q, w, h)


def chapel(m, x, y, z, s=1.):
    """又高又窄的礼拜堂"""
    m.box('wall', x, y, z, .09 * s, .16 * s, .26 * s); m.prism('wall', poly(4, .075 * s, math.pi / 4, x, y - .03 * s), z + .26 * s, z + .52 * s, .04)


def flats(m, r, pts, n, s=.075, h=.09, z=lambda x, y: 0., glow=.12):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; k = 0
    while k < n:
        p = (r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys)))
        if not inside(p, pts): continue
        k += 1; hh = h * r.uniform(.6, 1.7); w, d = s * r.uniform(.7, 1.5), s * r.uniform(.7, 1.3); z0 = z(*p); m.box('wall', *p, z0 - .06, w, d, hh + .06)
        if r.random() < glow: m.box('glow', p[0], p[1] - d / 2, z0 + hh * .4, .014, .006, .03)


def gangdu(m):
    r = random.Random(11); m.prism('deep', HULL, -.3, .05); m.wall('wall', HULL, .02, .06, .05); flats(m, r, [(x * .86, y * .86) for x, y in HULL], 330, .062, .085, lambda x, y: .05)
    c = (-.12, .10); n = 14                                             # 白色锥形高塔：一圈帆布一样的长片，上半截收成细尖
    for i in range(n):
        a = i * 2 * math.pi / n; b = a + 2 * math.pi / n * .8; P = lambda t, R: (c[0] + R * math.cos(t), c[1] + R * math.sin(t)); R0 = .24 if i % 2 else .20; m.add('snow', [(*P(a, R0), .06), (*P(b, R0), .06), (*P(b, .075), .52), (*P(a, .075), .52)], [(0, 1, 2, 3)])
    m.prism('wall', poly(8, .17, 0, *c), .05, .55, .4); m.prism('wall', poly(8, .07, 0, *c), .5, .92, .35); m.prism('wall', poly(6, .018, 0, *c), .9, 1.2, .3)
    for x, y, a, L in ((.42, .22, 2.6, .62), (.78, .10, 2.7, .52), (.30, -.22, 2.4, .5), (-.62, .22, .5, .55), (-.40, -.30, .7, .46), (.62, -.16, 2.5, .48)):          # 弯臂起重机
        arc(m, 'wall', [(x + math.cos(a) * L * t * .9, y + math.sin(a) * L * t * .22, .05 + L * (1.45 * t - .55 * t * t)) for t in (0, .25, .5, .75, 1)], .06, .07)
    for x, y, h in ((-.72, -.12, .62), (-.52, -.34, .72), (.10, -.42, .46), (.92, .06, .5), (-.84, .14, .5)): m.prism('glow' if 0 else 'wall', poly(4, .05, math.pi / 4, x, y), 0, h, .45)


def granfaro(m):
    r = random.Random(5); z = lambda x, y: .02 + .22 * max(0, y + .35); o = poly(11, .95, .2); flats(m, r, [(x, y * .92) for x, y in o], 230, .085, .10, z); m.prism('deep', poly(20, .17, 0, .02, -.18), -.1, .10); m.box('deep', .02, -.18, .08, .10, .10, .16); m.prism('deep', poly(10, .040, 0, .02, -.18), .2, .52, .92); chapel(m, .34, .34, .16, 1.25)


def dengta(M_):
    """按半径 1 = 礁石写的，再缩到 0.56：预览的框才装得下这么高的塔"""
    m = M()
    m.prism('rock', poly(9, .95, .3), -.3, .06, .8); m.prism('rock', poly(7, .6, .9), 0, .16, .8)
    for i in range(12): a = i * math.pi / 6; m.box('wall', .30 * math.cos(a), .30 * math.sin(a), .1, .17, .17, (.62, .95, .78)[i % 3], a)
    m.prism('wall', poly(12, .30), .1, 1.0, .85); m.prism('wall', poly(12, .21), .9, 2.55, .72); m.prism('deep', poly(12, .19), 2.5, 2.6); m.prism('glow', poly(8, .09), 2.6, 2.74); m.prism('wall', poly(8, .12), 2.74, 2.86, .3)
    for x, y, h in ((-.72, .1, .62), (.70, -.12, .56), (.95, .22, .6)): m.box('wall', x, y, 0, .17, .17, h)
    m.beam('wall', (.70, -.12, .42), (.95, .22, .42), .05, .05)
    for k, (v, f) in m.d.items(): M_.add(k, [(x * .56, y * .56, z * .56) for x, y, z in v], f)


def yalong(m):
    r = random.Random(7); z = lambda x, y: .02 + .42 * max(0, min(1, (y + .75) / 1.25)); flats(m, r, [(x, y * .8) for x, y in poly(11, .95, .1)], 240, .085, .11, z); m.box('deep', .12, .58, .30, .46, .26, .34); [m.box('deep', x, y, .3, .12, .12, h) for x, y, h in ((-.12, .5, .5), (.36, .52, .42), (.30, .70, .56))]; chapel(m, -.34, .08, .28, 1.2)


def yanfeng(m):
    r = random.Random(9); m.prism('deep', poly(12, .95), -.3, .02); flats(m, r, poly(12, .9), 170, .10, .08, glow=.02)
    for i in range(9):                                                  # 锈龙骨：东边立根，弯过城顶往西探
        y = -.62 + i * .17; L = 1.25 - abs(i - 4) * .06; arc(m, 'red' if i % 3 == 1 else 'wall', [(.82 - L * t, y + .10 * t, .02 + .62 * math.sin(min(1, t * 1.35) * 1.75) * (1 if t < .75 else .97)) for t in (0, .08, .18, .32, .5, .7, .88, 1)], .055, .06)
    m.prism('rock', poly(7, .20, .3, -.86, .30), -.3, .34, .8); chapel(m, -.86, .30, .34, .9)


def yanmo(m):
    for x, y, s in ((-.42, .32, 1.), (.38, .42, .7), (.62, -.20, .85), (-.05, .62, .6)): m.prism('wall', poly(7, .06 * s, x, x, y), -.1, .16 * s, 1.5); m.prism('wall', poly(7, .10 * s, y, x, y), .16 * s, .42 * s, 1.12)
    for i in range(9): x = -.55 + i * .10; m.beam('glow', (x, -.12, 0), (x + .04, -.06, .20 - abs(i - 3) * .018), .025, .03)
    m.box('red', .10, -.52, .03, .26, .08, .06); m.prism('glow', [(.02, -.52), (.20, -.52), (.11, -.50)], .09, .34, .1)


def peierduoni(m): r = random.Random(3); flats(m, r, poly(9, .9), 60, .15, .15, glow=.1); chapel(m, .1, .2, .02, 1.7)
def beidi(m):
    r = random.Random(2); o = [(-.9, -.6), (.9, -.6), (.9, .6), (-.9, .6)]; m.prism('deep', o, -.2, .16); flats(m, r, [(x * .85, y * .85) for x, y in o], 46, .16, .14, lambda x, y: .16)
beidi2 = beidi


def canlou(m):
    """内海里戳出水面的旧城残楼：一小片，歪的、断的，没有灯"""
    r = random.Random(4)
    for x, y, w, h, a in ((-.5, .1, .17, .55, .1), (-.2, .35, .14, .8, -.05), (.05, -.05, .2, .38, .12), (.3, .3, .13, .62, .02), (.55, -.1, .16, .3, -.1), (-.1, -.45, .15, .22, .1), (.8, .25, .12, .4, 0)): m.box('wall', x, y, -.3, w, w * .8, h + .3, a, r.uniform(.8, 1))
