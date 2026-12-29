"""卡兹戴尔试镜头用的粗体块：只看大小、位置、谁是主角，不是成品。半径都是 1，+Y 是北，观众在南。
kazdel 移动城市（底盘、尖桩、摞起来的方盒子、正中的大炉）；scar 疤痕商场的石拱洞口；valley 女妖河谷；camp 城外聚落；pad 移动平台。"""
import math, random
from citykit import M, poly, inside
PAL = {'kazdel': ('#8a5a40', '#231b1e', '#ff8a3c'), 'scar': ('#6b4a34', '#1b1517', '#ff8a3c'), 'valley': ('#836338', '#3a2c20', '#cfe0dc'), 'camp': ('#6e4a34', '#2a2124', '#ffb060'), 'pad': ('#74665c', '#2a2527', '#ffc47a')}


def spike(m, k, x, y, z, a, tilt, h, w):
    """一根斜插的刺：根粗尖细，朝 a 方向倒 tilt"""
    dx, dy = math.cos(a), math.sin(a); tx, ty, tz = x + dx * h * math.sin(tilt), y + dy * h * math.sin(tilt), z + h * math.cos(tilt); m.add(k, [(x - dy * w, y + dx * w, z), (x + dy * w, y - dx * w, z), (x + dx * w * .8, y + dy * w * .8, z), (x - dx * w * .8, y - dy * w * .8, z), (tx, ty, tz)], [(0, 3, 4), (3, 1, 4), (1, 2, 4), (2, 0, 4)])


def tube(m, k, z0, r0, z1, r1, n=20): m.prism(k, poly(n, r0), z0, z1, r1 / r0)


def kazdel(m):
    r = random.Random(3); o = [(x * 1.0, y * .92) for x, y in poly(14, .98, .1)]; m.prism('deep', o, -.3, .05); m.wall('wall', o, .05, .12, .07)
    for i in range(16): a = i * math.pi / 8; m.box('deep', math.cos(a) * .98, math.sin(a) * .90, -.3, .16, .16, .26, a)                      # 底盘外的行走机构
    for i in range(64): a = i * 2 * math.pi / 64; spike(m, 'deep', math.cos(a) * .95, math.sin(a) * .87, .14, a, .35, r.uniform(.16, .24), .022)
    for i in range(18): a = r.uniform(0, 6.28); q = r.uniform(.86, .95); spike(m, 'deep', math.cos(a) * q, math.sin(a) * q * .92, .08, a, r.uniform(.4, .8), r.uniform(.3, .46), .05)
    for _ in range(900):
        a, q = r.uniform(0, 6.28), .24 + .62 * math.sqrt(r.random()); x, y = q * math.cos(a), q * math.sin(a) * .92; h = (.05 + .30 * max(0, 1 - q / .9) ** 1.2) * r.uniform(.6, 1.3); s = r.uniform(.035, .075); m.box(r.choice(['wall', 'wall', 'deep']), x, y, .05, s, s * r.uniform(.7, 1.2), h)
        if r.random() < .05: m.box('glow', x, y - s * .6, .05 + h * .5, .014, .01, .018)
    for a in (.6, 2.2, 3.5, 5.2): x, y = .33 * math.cos(a), .31 * math.sin(a); m.box('wall', x, y, .05, .17, .13, .36); m.prism('deep', poly(8, .025, 0, x + .04, y), .3, .56, .8)
    tube(m, 'deep', .05, .21, .30, .175); tube(m, 'deep', .30, .165, .74, .165); tube(m, 'deep', .74, .175, .92, .225); tube(m, 'deep', .92, .232, 1.22, .24)
    for z in (.44, .58, .78, .88, .97, 1.06): tube(m, 'glow', z, .171 if z < .7 else .234, z + .028, .171 if z < .7 else .236)
    tube(m, 'glow', 1.22, .19, 1.235, .19)
    for i in range(12): a = i * .52 + .2; spike(m, 'deep', .22 * math.cos(a), .22 * math.sin(a), r.uniform(.9, 1.18), a, 1.45, r.uniform(.12, .46), .014)
    for a in (.7, 1.9, 3.3, 4.4, 5.6): x, y = .55 * math.cos(a), .5 * math.sin(a); tube_at(m, x, y, .06, .035, .2, .05); m.box('glow', x, y, .2, .05, .05, .02)


def tube_at(m, x, y, z0, r0, h, r1): m.prism('deep', poly(8, r0, 0, x, y), z0, z0 + h, r1 / r0)


def scar(m):
    r = random.Random(5); P = [(-.62, -.30), (-.30, -.62), (.2, -.70), (.75, -.5), (.98, .1), (.6, .7), (0, .8), (-.5, .5)]; m.prism('wall', P, -.3, .50, .86); m.prism('deep', [(x * .8 + .1, y * .8 + .1) for x, y in P], .5, .72, .8)
    m.box('deep', -.50, -.50, 0, .34, .10, .26, math.radians(-43)); m.box('glow', -.47, -.47, .02, .10, .10, .05, math.radians(-43))
    for i in range(14): a = r.uniform(3.2, 5.6); q = r.uniform(.75, 1.0); m.box('wall', q * math.cos(a), q * math.sin(a), -.1, r.uniform(.06, .16), r.uniform(.06, .14), r.uniform(.12, .22), r.uniform(0, 3))


def valley(m):
    r = random.Random(7)
    for _ in range(190):
        a, q = r.uniform(0, 6.28), math.sqrt(r.random()); x, y = q * math.cos(a), q * math.sin(a); s = r.uniform(.05, .10)
        if abs(x - .1 - .25 * y) > .16 and (y > -.1 or r.random() < .5): m.prism('wall', poly(6, s, a, x, y), -.1, .1 + s * 1.7, .5)
    for i in range(6): m.beam('glow', (.1 + .25 * (.55 - i * .25), .55 - i * .25, .16 - i * .03), (.1 + .25 * (.3 - i * .25), .3 - i * .25, .13 - i * .03), .09, .02)      # 溪
    m.box('glow', .24, .62, .1, .10, .03, .34)
    m.beam('deep', (.62, -.30, .0), (.05, -.02, .46), .15, .15)
    for i in range(11): a = 1.2 + i * .24; m.beam('deep', (.05, -.02, .50), (.05 + .52 * math.cos(a), -.02 + .12 * math.sin(a), .86 + .14 * math.sin(i * 1.7)), .035, .035)


def camp(m):
    r = random.Random(9); m.box('glow', .02, -.1, 0, .10, .10, .08)
    for x, y, a in ((-.55, .2, .1), (-.2, .5, .0), (.35, .45, -.1), (.65, 0, .2), (-.6, -.35, .1)): m.box('wall', x, y, -.2, .38, .26, .42, a); m.box('deep', x, y, .22, .44, .32, .05, a)


def pad(m):
    for x, y in ((-.42, .1), (.5, -.12)): m.box('deep', x, y, -.2, .72, .10, .34); m.box('deep', x, y + .34, -.2, .72, .10, .34); m.box('wall', x, y + .17, .12, .70, .48, .10); m.box('wall', x - .12, y + .2, .22, .22, .22, .16); m.box('glow', x + .12, y - .02, .24, .05, .02, .04)
