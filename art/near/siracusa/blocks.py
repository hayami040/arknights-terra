"""试镜头用的粗体块，不是成品。只搭官方图里最认得出的大形：沃尔西尼一片矮红瓦顶加几根灰高楼；新沃尔西尼十二块拼成的白平台；蒙特卢佩红瓦平台城加指挥塔；小移动城镇。"""
import math, random
from citykit import M, poly, inside
PAL = {'volsinii': ('#8d8a86', '#2b2624', '#ef973f'), 'nuova': ('#ede0d0', '#6d6a66', '#ef973f'), 'montelupe': ('#8a7f78', '#3a3a3e', '#ef973f')}
PAL.update({f'town{i}': ('#7f7873', '#3a3a3e', '#ef973f') for i in range(1, 7)}); PAL['hut'] = ('#5a4634', '#2b2624', '#ef973f')


def gable(m, x, y, z, w, d, h, rh, a=0, wall='wall', roof='red'):
    """一栋坡顶房：脊沿 w 方向"""
    m.box(wall, x, y, z, w, d, h, a); ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D = w / 2 * 1.08, d / 2 * 1.12
    m.add(roof, [T(-W, -D, z + h), T(W, -D, z + h), T(W, D, z + h), T(-W, D, z + h), T(-W, 0, z + h + rh), T(W, 0, z + h + rh)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])


def tiles(m, r, pts, z, s, h, a, skip=lambda x, y: False):
    """一片房子：按街区排，朝向一致"""
    ca, sa = math.cos(a), math.sin(a); n = int(2.4 / s)
    for i in range(-n, n):
        for j in range(-n, n):
            u, v = (i + .5) * s * 1.12 + .02 * (i // 4), (j + .5) * s * .86 + .025 * (j // 3); x, y = ca * u - sa * v, sa * u + ca * v
            if inside((x, y), pts) and not skip(x, y): t = r.random() < .3; w, d = s * r.uniform(.9, 1.1), s * r.uniform(.66, .8); gable(m, x, y, z, d if t else w, w * .7 if t else d, h * r.uniform(.7, 1.5), h * .45, a)


def volsinii(m):
    r = random.Random(7); o = [(-.98, -.12), (-.86, -.55), (-.45, -.88), (.05, -.96), (.5, -.82), (.8, -.45), (.98, .02), (.9, .42), (.55, .72), (.12, .86), (-.2, .74), (-.6, .66), (-.9, .3)]
    m.prism('deep', o, -.3, .02); st = lambda x, y: abs(x + .34 + .22 * y) < .03 or abs(y - .12 - .18 * x) < .02 or math.hypot(x - .12, y + .02) < .16
    tiles(m, r, o, .02, .085, .055, .16, st)
    m.box('wall', .12, .02, .02, .2, .15, .13, .16); gable(m, .12, .02, .15, .22, .17, .01, .06, .16)                       # 大剧院
    for x, y, w, h in ((-.62, .5, .10, .62), (-.5, .58, .085, .46), (-.72, .38, .08, .5), (-.4, .66, .07, .34), (.42, .68, .08, .36), (.55, .6, .07, .28)): m.box('wall', x, y, 0, w, w * .8, h, .16)
    for q in range(60):
        x, y = r.uniform(-.8, .8), r.uniform(-.8, .7)
        if inside((x, y), o): m.box('glow', x, y, .03, .016, .016, .05)


def nuova(m):
    r = random.Random(4); P = [(x, y) for y in (-.52, 0, .52) for x in (-.72, -.24, .24, .72)]
    for i, (x, y) in enumerate(P):
        m.box('deep', x, y, -.3, .46, .50, .36); m.box('wall', x, y, .06, .46, .50, .03)
        if i == 0: [m.box(('lake', 'glow', 'wall')[r.randrange(3)], x + u, y + v, .09, .07, .03, r.choice((.03, .06, .09))) for u in (-.15, -.06, .03, .12) for v in (-.16, -.1, -.04, .02, .08, .14)]; continue
        if i == 6: m.box('wall', x, y, .09, .34, .22, .16); continue
        for u in (-.14, 0, .14):
            for v in (-.16, 0, .16): m.box('wall', x + u, y + v, .09, .10, .11, r.choice((.06, .09, .14)) + (.32 * r.random() if y > -.3 and r.random() < .35 else 0))
    for s in (-1, 1): m.box('wall', .24 + s * .035, .52, .09, .045, .045, .3); m.box('wall', .24 + s * .035, .52, .39, .045, .045, .16, 0, .05)


def platform(m, o, z):
    m.prism('deep', o, -.3, z * .5); m.prism('wall', o, z * .5, z)


def montelupe(m):
    r = random.Random(9); C = [(-.52, -.45, .92, .78), (.47, -.45, .92, .78), (-.52, .42, .92, .84), (.47, .42, .92, .84)]
    for x, y, w, d in C: m.box('deep', x, y, -.3, w * .94, d * .94, .40); m.box('wall', x, y, .10, w, d, .05); o = [(x - w * .46, y - d * .46), (x + w * .46, y - d * .46), (x + w * .46, y + d * .46), (x - w * .46, y + d * .46)]; tiles(m, r, o, .15, .13, .07, 0, lambda x, y: math.hypot(x, y) < .2)
    m.box('wall', 0, 0, .1, .30, .28, .30); m.box('wall', 0, 0, .4, .17, .16, .28); m.box('wall', 0, 0, .68, .26, .22, .07)
    for x in (-.8, -.2, .3, .85): m.box('glow', x, -.86, -.02, .05, .02, .05)


def town(m, seed):
    r = random.Random(seed); m.box('deep', 0, 0, -.3, 1.5, 1.1, .5); m.box('wall', 0, 0, .2, 1.6, 1.2, .1); tiles(m, r, [(-.74, -.54), (.74, -.54), (.74, .54), (-.74, .54)], .3, .36, .16, 0); m.box('wall', .5, .3, .3, .16, .16, .7)
for i in range(1, 7): globals()[f'town{i}'] = lambda m, i=i: town(m, i)
def hut(m): gable(m, 0, 0, 0, 1.2, .9, .5, .5); m.box('glow', .2, -.46, .15, .2, .02, .2)
