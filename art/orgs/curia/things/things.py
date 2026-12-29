"""十五件信物，一人一件。照谁、照哪句原文，写在每个函数上面；全部出处见 docs/次级势力/教皇厅和公证所/光环和信物_原文.md。
<Blender> -b --factory-startup --python things.py -- 哪一件 出到哪 [宽] [采样]"""
import sys, math, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *; import kit
A = sys.argv[sys.argv.index('--') + 1:]; WHICH, OUT = A[0], A[1]; WIDE = int(A[2]) if len(A) > 2 else 2600; SAMPLES = int(A[3]) if len(A) > 3 else 48
rng = np.random.default_rng(11); cos, sin, pi = np.cos, np.sin, math.pi


def cactus(at, r, ribs=15, squash=.92, bald=None):
    """球形仙人掌：一条条棱，棱上一丛丛刺"""
    x, y, z = at; bump = lambda a: 1 - .15 * np.abs(sin(a * ribs / 2)) ** .8
    def f(u, v):
        a, b = u * TAU, v * pi; q = r * sin(b) ** .92 * (1 - (1 - bump(a)) * np.minimum(1, sin(b) * 1.6)); return x + q * cos(a), y + q * sin(a), z - r * squash * cos(b) * (1 - .10 * np.exp(-((pi - b) / .35) ** 2))
    body = grid(f, ribs * 14, 60, (True, False), 70, g=.62); body.data.flip_normals(); body.data.update(); spines, tufts = [], []
    for i in range(ribs):
        a = i * TAU / ribs
        for j in range(12):
            b = (.12 + .78 * (j + .5 * (i % 2)) / 11.5) * pi
            if b > .94 * pi: continue
            p = np.array(f(np.array(a / TAU), np.array(b / pi))); out = np.array([cos(a) * sin(b), sin(a) * sin(b), -cos(b)]); side = np.array([-sin(a), cos(a), 0]); tall = np.cross(out, side); tufts.append((p - out * r * .012, p + out * r * .02, r * .035))
            if bald and bald(p): continue
            for q in range(6): t = q * TAU / 6 + rng.uniform(-.2, .2); d = out * .55 + (side * cos(t) + tall * sin(t)) * .8; spines.append((p, p + d * r * rng.uniform(.13, .19), r * .0075))
            spines.append((p, p + (out + tall * .2) * r * .22, r * .009))
    cones(tufts, 7, g=.8, like=body); cones(spines, 4, g=.9, like=body)
    return body


def bow(at, s, blue=1):
    """蝴蝶结：两个圈、两条飘带、一个结。朝 -y"""
    x, y, z = at; parts = []
    for m in (-1, 1):
        def loop(u, v, m=m):
            t = u * TAU; w = (v - .5) * s * (.34 + .30 * sin(t / 2) ** 2); q = sin(t / 2); return x + m * s * (.06 + .86 * q ** 1.2), y - s * .10 - s * .20 * sin(t), z + w + s * .20 * q * sin(t / 2) + s * .05 * sin(t)
        parts.append(grid(loop, 40, 8, sharp=60, g=.9, blue=blue))
        def tail(u, v, m=m): return x + m * s * (.05 + .55 * u + .06 * sin(u * 5)) + (v - .5) * s * .30, y - s * (.10 + .06 * sin(u * 6 + m)), z - s * (.05 + .95 * u) - (np.abs(v - .5) * .22 * s * (u > .97))
        parts.append(grid(tail, 24, 6, sharp=60, g=.9, blue=blue))
    parts.append(ball(s * .15, (x, y - s * .16, z), (1.1, .8, 1.25), 28, g=.9, blue=blue))
    return parts


# 教宗：“作为我之前送你仙人球的回礼”（信仰搅拌机 模组）。送人的，所以系着带子
def pope():
    pot = [(1e-4, 0), (.36, 0), (.37, .02), (.45, .50), (.52, .50), (.535, .515), (.535, .63), (.52, .645), (.47, .645), (.455, .60), (1e-4, .60)]; lathe(pot, g=.78); lathe([(.60, -.05), (.62, -.045), (.62, -.02), (.42, 0), (1e-4, .001)][::-1], g=.85); lathe([(1e-4, .60), (.3, .615), (.455, .60)][::-1], g=.4)
    cactus((0, 0, 1.13), .60, 17); band = lathe([(.408, .22), (.434, .36)][::-1], g=.9, blue=1); move(band, scale=(1.012, 1.012, 1)); bow((0, -.42, .29), .34)
    for i in range(26): a, q = rng.uniform(0, TAU), rng.uniform(.30, .44); ball(rng.uniform(.018, .032), (q * cos(a), q * sin(a), .625), (1, 1, .7), 12, g=.75)
    for i in range(9):                                                       # 顶上一朵小花
        a = i * TAU / 9; tube(smooth([(0, 0, 1.66), (.06 * cos(a), .06 * sin(a), 1.76), (.15 * cos(a), .15 * sin(a), 1.80)]), [.012, .035, .004], flat=.35, g=.95)
    ball(.035, (0, 0, 1.75), n=20, g=.7); ground(); guide([(0, 0, -.12), (0, 0, 2.12)]); guide([(.62 * cos(a), .62 * sin(a), 1.18) for a in np.linspace(0, TAU, 90)], 'dots'); joint((0, 0, 1.18), 11)
    return dict(az=18, el=14)


# 蕾缪安：立绘里的轮椅。轮毂是六个小环围成的花窗，曲辐条两根一组；“想在轮椅上摆一盆花”（模组“弹匣与花窗”）
def lemuen():
    R, W = .62, .50
    def wheel(y, face):
        me = [ring(R, .034, (0, y, 0), (90, 0, 0), 160, 1.25, g=.8), ring(R - .062, .016, (0, y, 0), (90, 0, 0), 160, 1.8, g=.95)]; first = me[0]
        treads = [((R + .030) * cos(a), (R + .030) * sin(a), a) for a in np.arange(72) * TAU / 72]; cones([((x, y - .026, z), (x + .02 * -sin(a), y + .026, z + .02 * cos(a)), .004) for x, z, a in treads], 4, g=.5, like=first)
        f = y + face * .012; kw = dict(g=.95, up=(0, 1, 0), flat=.7); hub = ring(.052, .017, (0, f, 0), (90, 0, 0), 48, **{k: v for k, v in kw.items() if k != 'up'}); ball(.03, (0, f, 0), n=24, g=.9)
        for i in range(6):
            a = i * TAU / 6 + .28; c, s = cos(a), sin(a); p = lambda q, t: (q * cos(a + t), f, q * sin(a + t)); ring(.058, .0185, (.158 * c, f, .158 * s), (90, 0, 0), 44, g=.95); rod(p(.05, 0), p(.105, 0), .015, **{'g': .95})
            tube(smooth([p(.215, .05), p(.30, .26), p(.42, .40), p(.565, .40)]), [.021, .017, .015, .020], **kw); tube(smooth([p(.21, -.10), p(.33, -.12), p(.45, -.08), p(.565, .02)]), [.020, .016, .014, .020], **kw)
        return me
    wheel(-W / 2 - .07, -1); wheel(W / 2 + .07, 1); y = -W / 2 - .055
    for i in range(6):                                                        # 花窗的蓝玻璃：每两组辐条之间一片
        a = i * TAU / 6 + .28; q = [(r * cos(a + t), r * sin(a + t)) for r, t in [(.225, .28), (.30, .33), (.36, .40), (.42, .445), (.50, .45), (.548, .445)] + [(.548, .445 + .56 * j / 10) for j in range(1, 10)] + [(.548, 1.0), (.45, .925), (.33, .885), (.25, .87), (.222, .72), (.216, .5)]]; move(plate(q, .006, g=.9, blue=1), (0, y, 0))
    rod((0, -W / 2 - .10, 0), (0, W / 2 + .10, 0), .022, g=.7)
    box((-.30, -W / 2, .30), (.34, W / 2, .40), .035, g=.45); box((-.32, -W / 2 - .01, .24), (.36, W / 2 + .01, .30), .015, g=.92)                 # 坐垫和白底座
    back = box((-.05, -W / 2, 0), (.05, W / 2, .62), .035, g=.45); move(back, (-.35, 0, .40), (0, -9, 0))
    for m in (-1, 1): tube(smooth([(-.36, m * .20, .42), (-.44, m * .20, .86), (-.47, m * .20, 1.06), (-.53, m * .20, 1.12), (-.70, m * .20, 1.12)]), .020, g=.85); tube([(-.62, m * .20, 1.12), (-.76, m * .20, 1.12)], .031, g=.4)
    for m in (-1, 1):                                                          # 扶手：立绘里是一块圆角白垫
        box((-.26, m * (W / 2 + .005) - .05, .64), (.20, m * (W / 2 + .005) + .05, .70), .022, g=.95); tube(smooth([(-.10, m * W / 2, .30), (-.13, m * W / 2, .50), (-.10, m * W / 2, .65)]), .022, g=.9); tube(smooth([(.12, m * W / 2, .30), (.14, m * W / 2, .48), (.12, m * W / 2, .65)]), .018, g=.9)
    lathe([(1e-4, -.24), (.075, -.24), (.075, -.02), (.055, -.01), (.055, .25), (1e-4, .25)], g=.8)                                                     # 中间那根升降柱
    side = smooth([(-.22, -.18), (0, -.30), (.24, -.27), (.44, -.30), (.62, -.47), (.86, -.52), (.88, -.545), (.62, -.545), (.44, -.42), (.20, -.38), (-.04, -.40), (-.26, -.27)], 8, True); plate(side, .16, .02, g=.95)                         # 往前伸出去的脚踏
    box((.60, -.17, -.545), (.92, .17, -.515), .012, g=.9)
    for m in (-1, 1): move(lathe([(1e-4, -.035), (.085, -.035), (.095, -.02), (.095, .02), (.085, .035), (1e-4, .035)][::1], 60, g=.7), (.72, m * .09, -.565), (90, 0, 0))
    for m in (-1, 1): move(lathe([(1e-4, -.02), (.07, -.02), (.078, 0), (.07, .02), (1e-4, .02)], 48, g=.6), (-.46, m * .17, -.578), (90, 0, 0)); tube([(-.20, m * .12, -.25), (-.46, m * .17, -.50), (-.46, m * .17, -.578)], .018, g=.9)
    lathe([(1e-4, .40), (.10, .40), (.135, .60), (.155, .60), (.155, .64), (.135, .64), (.12, .61), (1e-4, .61)], g=.8); flowers = [(.10, -.10, .98), (-.09, -.06, 1.12), (.02, .10, 1.02), (.20, .02, .84), (-.16, .06, .92)]
    for x, y, z in flowers:
        tube(smooth([(x * .2, y * .2, .61), (x * .5, y * .5, (.61 + z) / 2), (x, y, z)]), .007, g=.6)
        for i in range(5):
            a = i * TAU / 5 + x * 9; d = np.array([cos(a), -.35, sin(a)]); q = np.array([x, y, z]) + d * .052; ball(.040, q, (1, .35, 1), 20, g=.97)
        ball(.018, (x, y - .025, z), n=16, g=.5)
    for i in range(7): a = i * TAU / 7 + .3; tube(smooth([(0, 0, .60), (.09 * cos(a), .09 * sin(a), .74), (.20 * cos(a), .20 * sin(a), .72 + .05 * (i % 3))]), [.006, .030, .003], flat=.25, g=.6)
    ground(); up = R + .034; guide([(-1.05, -.33, up), (1.05, -.33, up)]); guide([(0, -.33, -.10), (0, -.33, 1.42)]); guide([(.72 * cos(a), -.33, up + .72 * sin(a)) for a in np.linspace(.3, 3.9, 80)], 'dots'); joint((0, -.33, up), 15)
    return dict(az=20, el=9, lens=85)


# 送葬人：“一朵烧焦了的花”，罩在探照灯灯罩改的玻璃罩里，粘上底座（模组“待解答”）
def executor():
    tall, slim = .52, .86                                                       # 罩子和花茎拉高多少、底座和罩子收窄几成
    before = len(OBJECTS); lathe([(1e-4, 0), (.70, 0), (.72, .02), (.72, .07), (.69, .09), (.66, .10), (.66, .17), (.63, .19), (1e-4, .19)], g=.6); lathe([(.575, .19), (.60, .19), (.61, .20), (.61, .27), (.60, .28), (.575, .28)], g=.8)
    for i in range(12): a = i * TAU / 12 + .13; rod((.60 * cos(a), .60 * sin(a), .235), (.635 * cos(a), .635 * sin(a), .235), .022, g=.75)               # 灯罩的铁圈，一圈铆钉
    for o in OBJECTS[before:]: o.data.transform(Matrix.Diagonal((slim, slim, 1, 1))); o.data.update()
    glass = [(.565, .28), (.572, .5), (.575, .95 + tall), *[(.05 + .525 * math.cos(a) ** .82, .95 + tall + .82 * math.sin(a)) for a in np.linspace(0.02, pi / 2, 40)]]; lathe([(r * slim, z) for r, z in glass], 160, g=.9, glass=True); knob = [(.050, 1.755), (.052, 1.775), (.026, 1.79), (.026, 1.82), *[(.055 * math.sin(a) + 1e-4, 1.865 - .055 * math.cos(a)) for a in np.linspace(.5, pi, 16)]]; lathe([(r, z + tall) for r, z in knob], 40, g=.8)
    stem = smooth([(.02, 0, .19), (-.05, .02, .55), (.045, 0, 1.0), (-.01, .01, 1.36), (0, -.03, 1.06 + tall)]); tube(stem, [.022, .018, .015, .014, .016], up=(0, 1, 0), g=.45); on = lambda z: np.array([np.interp(z, stem[:, 2], stem[:, i]) for i in range(3)])
    for p, q, r in [(on(.66), on(.66) + (-.20, -.07, .11), on(.66) + (-.32, -.11, -.02)), (on(1.08), on(1.08) + (.17, -.03, .12), on(1.08) + (.30, -.05, .02))]:                 # 卷起来的枯叶
        c = smooth([p, q, r]); n = len(c); t = np.linspace(0, 1, n)
        def leaf(u, v, c=c, t=t): x, y, z = (np.interp(u, t, c[:, i]) for i in range(3)); w = .075 * sin(pi * u ** .8) * (1 + .18 * sin(u * 34)); return x, y + (v - .5) * 2 * w * .8, z + np.abs(v - .5) * 2 * w * .9 - .02
        grid(leaf, 40, 8, sharp=60, g=.5)
    head = np.array([0, -.03, 1.08 + tall])
    for layer, (n, long, lift, wide) in enumerate([(8, .40, .34, .118), (8, .33, .66, .102), (5, .20, 1.05, .075)]):                                     # 花瓣往外张，尖上烧缺了、往下卷
        for i in range(n):
            a = i * TAU / n + layer * .39 + rng.uniform(-.10, .10); L = long * rng.uniform(.88, 1.08); seed = rng.uniform(0, 9); curl = rng.uniform(.7, 1.5) * (1 - layer * .25); lean = lift + rng.uniform(-.08, .10)
            t = np.linspace(0, 1, 60); turn = lean - curl * t ** 2.2; R, Z = (np.concatenate([[0], np.cumsum(L / 59 * f(turn[1:]))]) for f in (cos, sin))
            def petal(u, v, a=a, seed=seed, wide=wide, t=t, R=R, Z=Z):
                x = (v - .5) * 2; bite = .16 * np.clip(sin(x * 4.3 + seed), 0, 1) ** 2 + .05 * np.abs(sin(x * 11 + seed * 2)); q = u * (1 - bite * u ** 4); w = wide * sin(pi * (.12 + .70 * u)) ** .75; e = x * w; r, h = np.interp(q, t, R), np.interp(q, t, Z) + .34 * w * x ** 2 + .008 * sin(x * 8 + seed) * u
                return head[0] + r * cos(a) - e * sin(a), head[1] + r * sin(a) + e * cos(a), head[2] + h
            grid(petal, 26, 18, sharp=70, g=.95, blue=1)
    ball(.055, head + [0, 0, .055], (1, 1, .8), 28, g=.4); cones([(head + [0, 0, .06], head + [.10 * cos(a), .10 * sin(a), .16 + .02 * (i % 3)], .006) for i, a in enumerate(np.arange(14) * TAU / 14)], 5, g=.5)
    for x, y, a in [(.22, -.22, .5), (-.26, -.17, 2.2), (.04, -.33, 3.6)]:                                                                             # 掉下来的几片
        grid(lambda u, v, x=x, y=y, a=a: (x + (.17 * u - .085) * cos(a) - (v - .5) * .12 * sin(pi * (.1 + .8 * u)) * sin(a), y + (.17 * u - .085) * sin(a) + (v - .5) * .12 * sin(pi * (.1 + .8 * u)) * cos(a), .196 + .018 * (2 * v - 1) ** 2 + .035 * u ** 2), 16, 10, sharp=70, g=.95, blue=1)
    ground(); guide([(0, 0, -.16), (0, 0, 2.14 + tall)]); guide([(.52 * cos(a), .52 * sin(a), 1.10 + tall) for a in np.linspace(0, TAU, 90)], 'dots'); joint(head, 12); joint((0, 0, .235), 9)
    return dict(az=0, el=17, lens=120)


# 薇尔丽芙：桌上的八音盒。“莱塔尼亚工艺品，装饰纹样却是鲁珀图案”（菲亚梅塔密录2），狼头在盒盖里
def velliv():
    W, Y, Z, T = .80, .50, .56, .05
    for a, b in [((-W, -Y, .06), (W, -Y + T, Z)), ((-W, Y - T, .06), (W, Y, Z)), ((-W, -Y + T, .06), (-W + T, Y - T, Z)), ((W - T, -Y + T, .06), (W, Y - T, Z))]: box(a, b, .008, g=.82)
    box((-W - .05, -Y - .05, 0), (W + .05, Y + .05, .07), .018, g=.7); box((-W + T, -Y + T, .24), (W - T, Y - T, .28), g=.5)
    for x0, x1, z0, z1 in [(-W + .08, W - .08, .14, Z - .07), (-W + .115, W - .115, .175, Z - .105)]: tube([(x0, -Y - .002, z0), (x1, -Y - .002, z0), (x1, -Y - .002, z1), (x0, -Y - .002, z1)], .006, True, 4, g=.95)
    tube([(W + .002, -Y + .08, .14), (W + .002, Y - .08, .14), (W + .002, Y - .08, Z - .07), (W + .002, -Y + .08, Z - .07)], .006, True, 4, g=.95)
    lathe_x = lambda prof, x, y, z, **k: move(lathe(prof, **k), (x, y, z), (0, 90, 0))
    lathe_x([(1e-4, 0), (.135, 0), (.135, .95), (1e-4, .95)], -.62, .08, .44, g=.75); [lathe_x([(1e-4, 0), (.155, 0), (.155, .025), (1e-4, .025)], x, .08, .44, g=.6) for x in (-.645, .33)]
    pins = []
    for i in range(420): a, x = rng.uniform(0, TAU), -.60 + .026 * rng.integers(0, 35); n = np.array([0, cos(a), sin(a)]); q = np.array([x, .08, .44]) + n * .135; pins.append((q, q + n * .020, .0045))
    cones(pins, 4, g=.5)
    for i in range(36): x = -.612 + i * .0262; box((x, -.20, .455), (x + .020, -.050 + .0, .467), g=.95)
    box((-.63, -.34, .44), (.35, -.195, .475), .006, g=.85); [rod((x, -.27, .47), (x, -.27, .49), .022, g=.6) for x in (-.5, -.14, .22)]
    lathe_x([(1e-4, 0), (.15, 0), (.15, .20), (1e-4, .20)], .40, .08, .44, g=.8); [ring(.15, .008, (.40 + q, .08, .44), (0, 90, 0), 60, g=.6) for q in (.04, .10, .16)]
    rod((.52, -.26, .28), (.52, -.26, .50), .018, g=.7); [box((.52 + q * .02, -.262, .36), (.52 + q * .10, -.258, .47), g=.95) for q in (-1, 1)]
    tube(smooth([(W, 0, .38), (W + .10, 0, .38), (W + .13, 0, .37), (W + .14, 0, .30), (W + .145, 0, .16), (W + .15, 0, .13), (W + .18, 0, .125)]), .016, g=.85); lathe_x([(1e-4, 0), (.028, .01), (.040, .05), (.040, .09), (.028, .13), (1e-4, .135)], W + .17, 0, .125, g=.6)
    lid = [box((-W - .02, 0, 0), (W + .02, .05, 1.02), .012, g=.82)]; lid.append(grid(lambda u, v: (-W + .07 + (2 * W - .14) * u, u * 0 - .004, .08 + .86 * v), 2, 2, g=.95, paper='wolf'))
    for o in lid: move(o, (0, Y - .03, Z), (-13, 0, 0))
    for m in (-1, 1): lathe_x([(1e-4, 0), (.024, 0), (.024, .16), (1e-4, .16)], m * .5 - .08, Y - .02, Z + .01, g=.6)
    tube(smooth([(-W + .03, .12, Z - .02), (-W + .03, .30, Z + .10), (-W + .03, .545, Z + .34)]), .008, g=.7)
    guide([(-1.05, .08, .44), (1.20, .08, .44)]); guide([(0, -.9, 0), (0, 1.0, 0)]); joint((-.645, .08, .44), 9)
    return dict(az=25, el=30, lens=80)


# 空构：“小可爱”。立绘里她手上那架：一大张卷草纹的圆盘，底下吊着一个黑匣子，蓝色的镜头
def spuria():
    R, top = 1.0, 1.42; dome = lambda x, y: top + .14 * (1 - (x * x + y * y))
    circ = lambda r, t, **k: tube([(r * cos(a), r * sin(a), dome(r * cos(a), r * sin(a))) for a in np.arange(140) * TAU / 140], t, True, 12, **k)
    circ(R, .026, g=.92); circ(R - .06, .010, g=.9); circ(.30, .018, g=.9); circ(.16, .012, g=.8)
    for i in range(4): a = i * TAU / 4 + .2; tube([(r * cos(a), r * sin(a), dome(r * cos(a), r * sin(a))) for r in np.linspace(.03, R - .02, 20)], .013, g=.9)
    for i in range(8):
        a, m = (i + .5) * TAU / 8 + .2, 1 if i % 2 else -1; cx, cy = .655 * cos(a), .655 * sin(a); t = np.linspace(0, 10.2, 90); rho = .262 * np.exp(-.17 * t); q = a + m * (t - .4) + pi * .15
        x, y = cx + rho * cos(q), cy + rho * sin(q); tube(np.stack([x, y, dome(x, y)], -1), np.interp(t, [0, 2, 6, 10.2], [.012, .034, .024, .014]), flat=.45, sharp=70, g=.95)
        for j, tt in enumerate((.3, 1.1, 1.9, 2.8, 3.7, 4.6)):                                                             # 卷草上的叶子
            r0 = .262 * np.exp(-.17 * tt); w = a + m * (tt - .4) + pi * .15; p = np.array([cx + r0 * cos(w), cy + r0 * sin(w)]); d = np.array([cos(w), sin(w)]); s = np.array([-sin(w), cos(w)]) * m; L = .115 - .010 * j
            pts = [p, p + d * L * .45 + s * L * .25, p + d * L * .75 + s * L * .95]
            if np.hypot(*pts[-1]) > R - .04: pts = [p, p + d * L * .2 + s * L * .3, p + d * L * .25 + s * L]
            c = smooth([(*z, dome(*z)) for z in pts], 8); tube(c, [.010, .026, .003], flat=.4, g=.95)
    for i in range(8):                                                          # 里圈再一道小卷草，外沿一圈叶子
        a, m = i * TAU / 8 + .2 + .2, 1 if i % 2 else -1; cx, cy = .40 * cos(a), .40 * sin(a); t = np.linspace(0, 7, 50); rho = .085 * np.exp(-.18 * t); q = a + m * t; x, y = cx + rho * cos(q), cy + rho * sin(q); tube(np.stack([x, y, dome(x, y)], -1), np.interp(t, [0, 2, 7], [.006, .018, .008]), flat=.45, sharp=70, g=.95)
    for i in range(32):
        a = (i // 2) * TAU / 16; m = 1 if i % 2 else -1; pts = [((R - .01) * cos(a), (R - .01) * sin(a)), ((R + .07) * cos(a + m * .05), (R + .07) * sin(a + m * .05)), ((R + .075) * cos(a + m * .13), (R + .075) * sin(a + m * .13)), ((R + .03) * cos(a + m * .17), (R + .03) * sin(a + m * .17))]; tube(smooth([(*z, dome(*z)) for z in pts], 7), [.014, .030, .020, .004], flat=.4, g=.95)
    rod((0, 0, .78), (0, 0, dome(0, 0) + .05), .022, g=.4); ball(.05, (0, 0, dome(0, 0) + .05), (1, 1, .7), 28, g=.5)
    for m in (-1, 1): ring(.13, .012, (m * .15, 0, 1.12), n=60, g=.5); rod((0, 0, 1.12), (m * .28, 0, 1.12), .008, g=.5); rod((m * .15, 0, 1.10), (m * .15, 0, 1.15), .025, g=.5); [grid(lambda u, v, m=m, q=q: (m * .15 + (u - .5) * .22 * cos(q) - (v - .5) * .04 * sin(q), (u - .5) * .22 * sin(q) + (v - .5) * .04 * cos(q), 1.14 + (v - .5) * .015), 8, 2, g=.7) for q in (.5,)]
    lathe([(1e-4, .60), (.10, .60), (.12, .62), (.12, .78), (.09, .82), (1e-4, .82)], 48, g=.35); box((-.19, -.14, .36), (.17, .15, .64), .025, g=.35); box((-.215, -.10, .42), (-.185, .11, .60), .010, g=.9, blue=1); box((-.10, -.165, .58), (.10, -.13, .615), .005, g=.6)
    lens = [(1e-4, 0), (.115, 0), (.125, .02), (.125, .09), (.105, .11), (.095, .10), (1e-4, .10)]; move(lathe(lens, 60, g=.45), (.02, -.13, .49), (90, 0, 0)); move(ball(.088, n=48, g=.95, blue=1), (.02, -.225, .49), scale=(1, .45, 1)) if False else ball(.088, (.02, -.225, .49), (1, .4, 1), 48, g=.95, blue=1)
    for m in (-1, 1): tube(smooth([(m * .13, .02, .37), (m * .19, .02, .22), (m * .20, -.02, .08), (m * .20, -.18, .035), (m * .20, -.24, .05)], 8), .009, g=.6); tube([(m * .20, -.02, .08), (m * .20, .20, .035)], .009, g=.6)
    for o in OBJECTS:                                                          # 底下那只匣子放大一点，镜头才看得清
        if max(v.co.z for v in o.data.vertices) < .85: move(o, (0, 0, .85 * (1 - 1.3)), scale=1.3)
    guide([(0, 0, -.30), (0, 0, 1.86)]); guide([(1.17 * cos(a), 1.17 * sin(a), top) for a in np.linspace(0, TAU, 130)], 'dots'); joint((0, 0, dome(0, 0) + .05), 13)
    return dict(az=24, el=27, floor=False, lens=70)


# 阿摩斯：终端邮箱里那封没发出去的万国信使申请（MT-6/END、MT-7/END），签字的地方空着
def amos():
    def lean(o): return move(o, (0, 0, 0), (-17, 0, 0))
    W, H = 1.0, .72; all_ = [box((-W, 0, 0), (W, .13, 2 * H), .06, g=.7), box((-W + .09, -.028, .09), (W - .20, .02, 2 * H - .09), .014, g=.5), grid(lambda u, v: (-W + .115 + (2 * W - .34) * u, u * 0 - .031, .12 + (2 * H - .24) * v), 2, 2, g=.97, paper='mail')]
    all_ += [move(lathe([(1e-4, 0), (.052, 0), (.052, .03), (.045, .04), (1e-4, .04)], 40, g=.85), (W - .10, 0, z), (90, 0, 0)) for z in (.30, .48)] + [ring(.075, .012, (W - .10, -.005, 1.06), (90, 0, 0), 50, g=.9), box((W - .13, -.02, .66), (W - .07, .01, .86), .012, g=.85)]
    all_ += [box((sx * W - .07, -.02, z - .10), (sx * W + .07, .15, z + .10), .035, g=.45) for sx in (-1, 1) for z in (.05, 2 * H - .05)]; all_ += [tube([(-W + .16, .07, 2 * H - .02), (-W + .16, .07, 2 * H + .30)], .020, g=.5), ball(.03, (-W + .16, .07, 2 * H + .31), n=20, g=.5)]
    [lean(o) for o in all_]; top = 2 * H * math.cos(math.radians(17)); tube([(-.5, .56, 1.05), (-.5, 1.0, .02), (.5, 1.0, .02), (.5, .56, 1.05)], .022, g=.7)
    ground(); guide([(-1.25, 0, .02), (1.28, 0, .02)]); guide([(0, .0, -.12), (0, .56, 1.85)])
    return dict(az=-20, el=12, lens=75)


# 菲亚梅塔：“蓝色的伞，伞沿有几行白线”，“嫩黄色木头的伞柄”，找工坊新做的那把（密录2）。撑开放在地上
def fiammetta():
    N, C = 8, math.radians(64); Rs = 1.0 / sin(C); L = 1.36; edge = Rs * cos(C); parts = []
    def cap(a, v, sag): t = v * C; r = Rs * sin(t) * (1 - .075 * sag * v ** 3); return r * cos(a), r * sin(a), Rs * cos(t) - edge - .055 * sag * v ** 2 + .05 * sag * v ** 4
    for i in range(N): parts.append(grid(lambda u, v, i=i: cap((i + u) * TAU / N, v * .999 + .001, sin(pi * u) ** 1.2), 18, 34, sharp=80, g=.95, paper='hem'))
    top = Rs - edge
    for i in range(N):
        a = i * TAU / N; parts.append(tube([np.array(cap(a, v, 0)) * [.992, .992, 1] - [0, 0, .012] for v in np.linspace(.02, 1.0, 20)], .008, g=.7)); parts.append(ball(.018, cap(a, 1.0, 0), n=14, g=.8)); parts.append(tube([(.03 * cos(a), .03 * sin(a), top - .56), np.array(cap(a, .52, 0)) - [0, 0, .02]], .007, g=.7))
    parts += [rod((0, 0, -L + .30), (0, 0, top + .02), .017, g=.8), rod((0, 0, top - .02), (0, 0, top + .20), .022, .010, g=.8), rod((0, 0, top - .62), (0, 0, top - .53), .036, g=.7), lathe([(1e-4, top + .025), (.07, top - .012), (.075, top - .03)][::-1], 40, g=.8)]
    hook = smooth([(0, 0, -L + .62), (0, 0, -L + .30), (0, 0, -L + .12), (.045, 0, -L + .02), (.13, 0, -L), (.20, 0, -L + .05), (.215, 0, -L + .13)]); parts.append(tube(hook, [.022, .034, .034, .034, .034, .034, .030], n=20, g=.97)); parts.append(ring(.036, .007, (0, 0, -L + .60), n=40, g=.6))
    [move(o, (0, 0, 0), (0, 0, TAU and 22.5)) for o in parts]; tip = math.degrees(math.atan2(L - .02, .98 * cos(pi / 8))); [move(o, (0, 0, 0), (0, tip, 0)) for o in parts]
    was = parts[0].data.vertices[0].co.z; ground(); lift = parts[0].data.vertices[0].co.z - was; at = lambda t: np.array([math.sin(math.radians(tip)) * t, 0, lift + math.cos(math.radians(tip)) * t]); guide([at(-L - .25), at(top + .50)]); joint(at(top), 12)
    return dict(az=14, el=13, lens=80)


# 见行者：笔记本。左页是他的字，右页上头是孩子写的“想吃拉特兰的点心”（模组“可执行的幻想”）；旁边是带给她的曲奇
def enforcer():
    W, H = .78, 1.10
    def side(m):
        def page(u, v, lift=0.): q = .012 + u * (1 - .012); return m * W * q, H * (v - .5), .085 * sin(pi * q ** .55) + .075 * (1 - q * .25) + lift
        for j in range(5): grid(lambda u, v, j=j: tuple(a + b for a, b in zip(page(u, v), (m * .004 * (5 - j), 0, -.013 * (5 - j)))), 26, 2, g=.95)
        o = grid(lambda u, v: page(u if m > 0 else u, v), 40, 6, g=.98, paper='note_right' if m > 0 else 'note_left')
        if m < 0: uv = o.data.uv_layers[0].data; [setattr(l, 'uv', (1 - l.uv[0], l.uv[1])) for l in uv]
        box((min(0, m * (W + .035)), -H / 2 - .035, 0), (max(0, m * (W + .035)), H / 2 + .035, .022), .008, g=.45)
    side(-1); side(1)
    tube(smooth([(.02, H / 2 + .0, .10), (.03, .1, .13), (.05, -H / 2 + .02, .11), (.08, -H / 2 - .10, .02), (.06, -H / 2 - .24, .005)]), [.012] * 5, flat=.25, g=.7)
    pen = [lathe([(1e-4, 0), (.012, .05), (.030, .11), (.032, .13), (.032, .52), (.036, .53), (.036, .86), (.030, .90), (1e-4, .905)], 32, g=.35), ring(.037, .005, (0, 0, .53), n=36, g=.9)]; [move(move(o, rot=(90, 0, 0)), (-1.02, .50, .037), (0, 0, -13)) for o in pen]
    crayon = [lathe([(1e-4, 0), (.016, .004), (.036, .085), (.036, .10)], 28, g=.95, blue=1), lathe([(.038, .10), (.038, .40)], 28, g=.95), lathe([(.036, .40), (.034, .425), (1e-4, .43)], 28, g=.95, blue=1)]; [move(o, (0, 0, .038), (-90, 0, 0)) for o in crayon]; [move(o, (.98, -.52, 0), (0, 0, 18)) for o in crayon]
    for x, y, z in [(1.13, .28, 0), (1.30, .02, 0), (1.10, .12, .075)]:                                                                                  # 曲奇
        lathe_ = lathe([(1e-4, 0), (.15, 0), (.172, .02), (.172, .045), (.15, .066), (1e-4, .072)], 60, g=.8); move(lathe_, (x, y, z), (4 if z else 0, 0, 0)); [ball(.017, (x + q * cos(a), y + q * sin(a), z + .070), (1, 1, .6), 12, g=.4) for a, q in zip(rng.uniform(0, TAU, 9), rng.uniform(.02, .13, 9))]
    ground(); guide([(0, -.80, .0), (0, .78, .0)]); guide([(-1.0, 0, .0), (1.5, 0, .0)])
    return dict(az=-14, el=44, lens=70)


# 隐现：手写甜品食谱，“他几乎将记载的砂糖投入量翻了两番”（档案6），上面压着照它做的糖霜甜甜圈
def insider():
    grid(lambda u, v: ((u - .5) * 1.5, (v - .5) * 1.96, .010 + .10 * np.clip(u - .72, 0, 1) ** 2 * 6 * (1 - v) + .012 * sin(u * 5 + v * 3)), 40, 40, g=.98, paper='recipe')
    at = np.array([.50, -1.02, .19]); R, r = .345, .19; body = ring(R, r, at, n=120, flat=.86, g=.62)
    lim = lambda a: .62 + .30 * np.abs(sin(a * 3.5 + .6)) ** 1.6 + .12 * sin(a * 5 + 1)
    def icing(u, v): a = u * TAU; b = pi / 2 + (v - .5) * 2 * np.where(v < .5, 1.12 + .06 * sin(a * 3), lim(a) + .30); q = r * 1.035 * (1 + .03 * (1 - np.abs(2 * v - 1) ** 6)); return at[0] + (R - q * cos(b)) * cos(a), at[1] + (R - q * cos(b)) * sin(a), at[2] + .90 * q * sin(b)
    o = grid(icing, 170, 36, (True, False), 80, g=.95, blue=1); sticks = []
    for i in range(64): a, b = rng.uniform(0, TAU), pi / 2 + rng.uniform(-.75, .75); q = r * 1.07; c = np.array([at[0] + (R - q * cos(b)) * cos(a), at[1] + (R - q * cos(b)) * sin(a), at[2] + .90 * q * sin(b)]); t = rng.uniform(0, TAU); n = np.array([-cos(b) * cos(a), -cos(b) * sin(a), sin(b)]); d = np.cross(n, [cos(t), sin(t), .2]); d /= np.linalg.norm(d); sticks.append(tube([c - d * .024, c + d * .024], .0088, n=8, g=.98))
    cube = [(.94, .10, 0, 8), (1.12, .16, 0, 30), (1.02, -.10, 0, -12), (1.24, -.06, 0, 5), (.90, .34, 0, 22), (1.13, .38, 0, -8), (1.02, .06, .165, 18), (1.16, .16, .165, -14), (1.00, .27, .165, 36), (1.09, .13, .33, 6), (1.34, .22, 0, 40), (.82, -.28, 0, 14)]
    for x, y, z, t in cube: o = box((-.08, -.08, 0), (.08, .08, .16), .016, g=.97); move(o, (x, y, z), (0, 0, t))
    ground(); guide([(at[0] - .85, at[1], .2), (at[0] + .95, at[1], .2)]); guide([(at[0], at[1], -.05), (at[0], at[1], .85)]); joint((at[0], at[1], .38), 11)
    return dict(az=16, el=42, lens=70)


# 莫斯提马：“她的两把法杖，分别被称作‘黑锁’与‘白匙’”（档案9）。照立绘：黑的一头是几圈粗缆箍成的环，白的一头是半个轮
def mostima():
    def lock():
        q, dark = [], dict(g=.22); R = .46; c = 2.35
        q += [ring(R, .040, (0, 0, c), (90, 0, 0), 150, **dark), ring(R - .075, .030, (0, -.02, c), (90, 0, 0), 150, **dark), ring(R - .075, .030, (0, .045, c), (90, 0, 0), 150, **dark), ring(R - .142, .024, (0, -.01, c), (90, 0, 0), 130, g=.95, blue=1)]
        for a in (45, 135, 225, 315):                                                                         # 四个箍，箍外头伸出一片
            t = math.radians(a); d = np.array([cos(t), 0, sin(t)]); s = np.array([-sin(t), 0, cos(t)]); m = np.array([0, 0, c]) + d * (R - .06); one = box((-.075, -.085, -.13), (.075, .085, .13), .016, g=.75); move(one, tuple(m), (0, 90 - a, 0)); q.append(one)
            fin = plate([(-.055, 0), (.055, 0), (.045, .06), (.10, .16), (.02, .13), (-.03, .07)], .05, .008, g=.75); move(fin, tuple(np.array([0, 0, c]) + d * (R + .015)), (0, 90 - a, 0)); q.append(fin)
        q += [tube([(-.24, 0, c + .16), (.05, 0, c - .30)], .010, g=.4), tube([(.24, 0, c + .16), (-.05, 0, c - .30)], .010, g=.4), tube([(0, 0, c + .34), (-.16, 0, c + .10), (0, 0, c - .02), (.16, 0, c + .10)], .013, True, g=.75)]
        q += [lathe([(1e-4, 2.80), (.075, 2.80), (.085, 2.86), (.06, 2.95), (.034, 3.00), (.036, 3.05), (.052, 3.07), (.036, 3.10), (.030, 3.30), (.040, 3.32), (.030, 3.36), (.022, 3.62), (.010, 3.64), (.008, 3.74), (1e-4, 3.75)], 36, g=.7), lathe([(1e-4, 0), (.02, .02), (.030, .10), (.030, .50), (.042, .52), (.042, .60), (.030, .62), (.030, 1.42), (.050, 1.44), (.050, 1.62), (.036, 1.64), (.036, 1.74), (.075, 1.78), (.095, 1.86), (.06, 1.92), (1e-4, 1.93)], 40, g=.45)]
        for m in (-1, 1): q.append(plate([(m * .05, 1.80), (m * .15, 1.77), (m * .17, 1.86), (m * .11, 1.86), (m * .10, 1.92), (m * .05, 1.90)], .05, .006, g=.45))
        return q
    def key():
        q = [lathe([(1e-4, 3.56), (.040, 3.55), (.056, 3.51), (.060, 3.45), (.060, 2.62), (.066, 2.60), (.078, 2.50), (.078, 2.16), (.066, 2.10), (.040, 2.06), (.030, 2.00), (.034, 1.98), (1e-4, 1.97)][::-1], 48, g=.97), lathe([(.080, 2.20), (.080, 2.27)], 48, g=.95, blue=1), ring(.061, .004, (0, 0, 3.40), n=40, g=.6)]
        a = np.radians(np.linspace(200, 340, 40)); c = 1.86; arc = [(.46 * cos(t), 0, c + .46 * sin(t)) for t in np.radians(np.linspace(182, 358, 60))]; q.append(tube(arc, [.030, .046, .050, .046, .030], n=4, flat=.8, up=(0, 1, 0), sharp=30, g=.97))                                  # 半个轮，口朝杖头
        q += [box((-.055, -.055, 1.44), (.055, .055, 2.00), .012, g=.9), box((-.075, -.06, 1.62), (.075, .06, 1.74), .012, g=.97)]
        for m in (-1, 1): q += [tube([(m * .05, 0, 1.70), (m * .26, 0, 1.62), (m * .37, 0, 1.60)], .016, g=.9), tube([(m * .05, 0, 1.84), (m * .22, 0, 1.76), (m * .43, 0, 1.74)], .012, g=.9)]
        q += [lathe([(1e-4, .02), (.036, .02), (.036, 1.30), (.050, 1.32), (.050, 1.42), (1e-4, 1.42)], 36, g=.5), box((-.05, -.05, 0), (.05, .05, .62), .014, g=.92), lathe([(1e-4, .62), (.058, .62), (.058, .68), (.044, .70), (.044, .76), (1e-4, .76)], 36, g=.4), box((-.045, -.045, .76), (.045, .045, 1.02), .010, g=.9), box((.055, -.02, .70), (.085, .02, 1.16), .008, g=.3), box((.03, -.018, .80), (.07, .018, .84), g=.4), box((.03, -.018, 1.06), (.07, .018, 1.10), g=.4)]
        return q
    LEAN, CROSS = (14, -15), .92                                            # 两把各歪几度、在多高交叉；脚插在木座的孔里，交叉处用绳子绑住
    for o in lock(): move(o, (0, 0, -CROSS)); move(o, (0, -.07, CROSS), (0, LEAN[0], 0))
    for o in key(): move(o, (0, 0, -CROSS), (0, 0, 16)); move(o, (0, .07, CROSS), (0, LEAN[1], 0))
    d = lambda a, t, y=0.: (math.sin(math.radians(a)) * t, y, CROSS + math.cos(math.radians(a)) * t)
    box((-.44, -.25, -.03), (.44, .25, .13), .03, g=.72)
    for a, y, r in ((LEAN[0], -.07, .055), (LEAN[1], .07, .090)): x = d(a, (.13 - CROSS) / math.cos(math.radians(a)))[0]; ring(r, .018, (x, y, .135), n=48, g=.5)
    for k in range(5): t = np.linspace(0, TAU, 40, endpoint=False); q = .078 + .016 * abs(k - 2); tube([(q * cos(w), .155 * sin(w), CROSS - .072 + .036 * k + .012 * sin(w + 1)) for w in t], .019, True, 10, g=.85)
    ground(); guide([tuple(np.array(d(LEAN[0], -.7)) + (0, 0, .03)), tuple(np.array(d(LEAN[0], 3.0)) + (0, 0, .03))]); guide([tuple(np.array(d(LEAN[1], -.7)) + (0, 0, .03)), tuple(np.array(d(LEAN[1], 2.95)) + (0, 0, .03))]); c = np.array(d(LEAN[0], 2.35 - CROSS, -.10)) + (0, 0, .03); guide([(c[0] + .70 * cos(a), c[1], c[2] + .70 * sin(a)) for a in np.linspace(0, TAU, 100)], 'dots'); joint(c, 12)
    return dict(az=-8, el=7, lens=85)


# 奥伦：“我刚刚亲自提交的申请，亲手盖的章”（GA-8/END）
def oren():
    grid(lambda u, v: ((u - .5) * 1.5, (v - .5) * 2.02, .004 + .30 * np.clip(.16 - u, 0, 1) ** 1.6 * v + .010 * sin(u * 4 + v * 5)), 40, 40, g=.98, paper='permit'); at = (.98, .10, 0)
    move(lathe([(1e-4, 0), (.27, 0), (.275, .01), (.275, .06), (.29, .07), (.30, .09), (.30, .15), (.28, .175), (.16, .20), (.10, .25), (.075, .32), (.070, .40), (.082, .47), (.10, .50), (.10, .53), (.085, .55), (.080, .60), (.12, .68), (.165, .78), (.175, .88), (.155, .98), (.10, 1.05), (1e-4, 1.075)], 100, 34, g=.5), at); move(ring(.276, .012, (0, 0, .035), n=100, g=.95, blue=1), at)
    box((-.36, .52, 0), (.36, 1.02, .035), .012, g=.5) if False else None; pad = [box((-.40, -.27, 0), (.40, .27, .085), .02, g=.6), box((-.34, -.21, .07), (.34, .21, .092), .006, g=.95, blue=1), box((-.40, 0, 0), (.40, .05, .54), .02, g=.6)]; move(pad[2], (0, .28, .05), (-22, 0, 0)); [move(o, (1.02, .98, 0), (0, 0, -16)) for o in pad]
    ground(); guide([(at[0], at[1], -.06), (at[0], at[1], 1.35)]); guide([(at[0] + .40 * cos(a), at[1] + .40 * sin(a), 0) for a in np.linspace(0, TAU, 80)], 'dots'); guide([(-1.0, at[1], 0), (1.5, at[1], 0)]); joint((at[0], at[1], .88), 10)
    return dict(az=18, el=38, lens=70)


# 信仰搅拌机：两颗“健手球”，“一颗仙人球，和一颗球形的手榴弹”（模组“老朋友”）
def mixer():
    cactus((-.66, .10, .57), .60, 15); at = np.array([.62, -.12, .58]); r = .58
    def shell(u, v): a, b = u * TAU, .13 + v * (pi - .13); cut = np.maximum(np.exp(-((((a / TAU * 10) % 1) - .5) / .055) ** 2), np.exp(-((((b / pi * 7) % 1) - .5) / .06) ** 2)) * (sin(b) > .25); q = r * (1 - .045 * cut); return q * sin(b) * cos(a), q * sin(b) * sin(a), q * cos(b)
    parts = [grid(shell, 400, 160, (True, False), 60, g=.55), lathe([(1e-4, .52), (.17, .52), (.18, .55), (.18, .60), (.15, .62), (.13, .63), (.13, .74), (.145, .75), (.145, .82), (.12, .84), (1e-4, .84)], 60, g=.8)]; parts[0].data.update()
    lever = smooth([(-.10, 0, .87), (.06, 0, .89), (.20, 0, .86), (.38, 0, .72), (.56, 0, .48), (.655, 0, .20), (.665, 0, -.02)]); parts.append(tube(lever, [.085, .10, .10, .09, .085, .08, .075], n=4, flat=.20, up=(.4, 0, 1), sharp=30, g=.95, blue=1)); parts += [rod((0, -.25, .79), (0, .19, .79), .014, g=.9), ring(.112, .018, (0, -.235, .672), (90, 0, 0), 70, g=.95, blue=1)]
    [move(o, rot=(0, 0, -58)) for o in parts]; [move(o, tuple(at), (0, 10, 0)) for o in parts]; ground(); guide([(-1.55, 0, .57), (1.6, 0, .57)]); guide([(-.66, .10, -.10), (-.66, .10, 1.45)]); guide([(at[0] - .06, at[1], -.12), (at[0] + .28, at[1], 1.62)]); joint((-.66, .10, .57), 13); joint(at, 13)
    return dict(az=6, el=13, lens=80)


# 安多恩：“他感到手中的铳脱手而去”“他的铳会留在拉特兰”（GA-8/END）。照 Avg_26_i10、i14：燧发短铳，枪托刻花，枪管底下一把刺刀，柄尾是蓝的
def andoain():
    def loft(rows, n=40, **k):
        c = smooth(rows, 10); m = len(c); d = np.gradient(c[:, :2], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
        def f(u, v): i = np.clip((u * (m - 1)).round().astype(int), 0, m - 1); a = v * TAU; p = c[i]; e = lambda q: np.sign(q) * np.abs(q) ** .75; h, w = p[..., 2] * e(sin(a)), p[..., 3] * e(cos(a)); return p[..., 0] - d[i][..., 1] * h, w, p[..., 1] + d[i][..., 0] * h
        o = grid(f, m - 1, n, (False, True), 50, **k); return o
    q = [loft([(-1.92, -.030, .058, .072), (-1.2, -.035, .072, .080), (-.4, -.045, .092, .092), (0, -.050, .125, .100), (.28, -.075, .130, .090), (.55, -.190, .125, .085), (.78, -.390, .150, .088), (.93, -.600, .215, .092)], g=.35)]
    q.append(loft([(.93, -.600, .222, .098), (.965, -.665, .250, .100), (.985, -.70, .262, .100), (.990, -.712, .22, .08), (.992, -.716, .01, .01)], g=.95, blue=1))
    q += [rod((-2.02, 0, .062), (.06, 0, .062), .060, .068, 8, g=.85), ring(.066, .012, (-2.00, 0, .062), (0, 90, 0), 40, g=.9), rod((-2.025, 0, .062), (-1.98, 0, .062), .034, g=.1), rod((-1.95, 0, .13), (.02, 0, .138), .012, g=.9), box((-1.96, -.010, .12), (-1.90, .010, .175), g=.8)]
    for x in (-1.75, -1.15, -.55): q.append(move(lathe([(.093, -.03), (.098, -.02), (.098, .02), (.093, .03)], 40, g=.85), (x, 0, 0), (0, 90, 0), (1, 1, 1)))
    q.append(plate([(-1.25, -.150), (-1.25, -.205), (-2.10, -.205), (-2.52, -.165), (-2.15, -.142), (-1.45, -.140)], .030, .010, g=.75)); q += [box((-1.36, -.035, -.215), (-1.26, .035, -.06), .010, g=.7), box((-1.84, -.030, -.20), (-1.79, .030, -.06), .008, g=.7), tube(smooth([(-1.28, 0, -.19), (-1.20, 0, -.27), (-1.13, 0, -.24)]), .013, g=.8)]
    Y = -.100; q.append(move(plate([(-.42, -.055), (-.30, .02), (-.05, .035), (.18, .02), (.30, -.06), (.20, -.125), (-.05, -.125), (-.30, -.115)], .022, .006, g=.9), (0, Y, 0)))
    cock = smooth([(.115, -.06), (.17, .02), (.145, .10), (.09, .15), (.10, .21), (.05, .24), (-.03, .235), (-.035, .205), (.02, .19), (.03, .15), (.075, .08), (.07, 0), (.055, -.06)], 6, True); q += [move(plate(cock, .030, .007, g=.95), (0, Y - .028, 0)), move(plate([(-.10, .185), (.03, .18), (.03, .215), (-.10, .205)], .050, .004, g=.5), (0, Y - .028, 0)), rod((-.005, Y - .028, .17), (-.005, Y - .028, .33), .013, g=.9), ring(.030, .010, (-.005, Y - .028, .355), (90, 0, 0), 30, g=.9), rod((.085, Y - .055, -.045), (.085, Y + .01, -.045), .034, g=.9)]
    fr = smooth([(-.32, .02), (-.20, .035), (-.165, .10), (-.18, .235), (-.205, .24), (-.20, .11), (-.235, .065), (-.33, .05)], 6, True); q += [move(plate(fr, .040, .007, g=.92), (0, Y - .024, 0)), move(plate(smooth([(-.22, .03), (-.10, .02), (-.08, .045), (-.12, .065), (-.21, .06)], 5, True), .055, .006, g=.8), (0, Y - .03, 0)), tube(smooth([(-.40, Y - .02, -.02), (-.30, Y - .02, -.055), (-.24, Y - .02, .01)]), .012, g=.9)]
    q += [tube(smooth([(-.22, 0, -.145), (-.17, 0, -.27), (-.02, 0, -.335), (.16, 0, -.30), (.24, 0, -.20)]), .017, flat=.8, g=.9), tube(smooth([(.02, 0, -.15), (.045, 0, -.22), (.01, 0, -.285)]), .014, g=.9), tube(smooth([(.24, 0, -.20), (.36, 0, -.25), (.46, 0, -.33)]), .012, g=.9)]
    def curl(x, z, s, m, turn=0., y=-.094): t = np.linspace(0, 7.5, 50); r = s * np.exp(-.22 * t); return tube([(x + a * cos(m * b + turn), y, z + a * sin(m * b + turn)) for a, b in zip(r, t)], .0065, n=6, g=.95)
    q += [curl(-.75, -.045, .045, 1), curl(-.90, -.045, .045, -1, pi), curl(-1.35, -.04, .040, 1), curl(-1.48, -.04, .040, -1, pi), curl(.50, -.17, .070, 1, .4, -.092), curl(.66, -.30, .075, -1, 2.4, -.095), curl(.82, -.47, .085, 1, .6, -.097)]
    q.append(tube(smooth([(.62, -.092, -.10), (.80, -.094, -.27), (.98, -.097, -.50)]), .007, n=6, g=.95))
    DIP = 5; t = math.radians(-DIP); d = np.array([cos(t), 0, sin(t)]); n = np.array([-sin(t), 0, cos(t)])                                             # 侧面朝上，平放在桌上，从上往下看；铳口略低几度
    for o in q: o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); o.data.flip_normals(); o.data.update(); move(o, rot=(0, DIP, 0)); move(o, rot=(-90, 0, 0))
    ground(); flat = lambda p: (float(p[0]), float(p[2]), .11); at = lambda a, b=0.: flat(d * a + n * b); guide([at(-1.5, .062), at(3.0, .062)]); joint(at(-.08), 13); joint(at(-.95, -.62), 13); guide([at(-.08), at(-.95, -.62)], 'thin')
    guide([flat(d * -.08 + 1.06 * np.array([cos(a), 0, sin(a)])) for a in np.linspace(1.7, 4.3, 60)], 'dots'); [guide([at(a, b), at(a + c, b)], 'thin') for a, b, c in ((.55, .30, 1.3), (1.0, .40, .7), (.25, -.62, 1.2), (.6, -.72, .6))]
    return dict(az=0, el=80, lens=90, sun=(-.50, 1.9, 2.60), sky=.16, shadow=.98)                      # 光从左上来，影子贴着下沿往右下去


# 吉亚洛夫妇：教儿子读懂感情的画法。“他画下的那些线条组成种种几何图形，有序地排列在纸上”（送葬人密录1）
def parents():
    under = grid(lambda u, v: ((u - .5) * 1.6, (v - .5) * 2.03, u * 0 + .004), 4, 4, g=.95); move(under, (.10, .06, 0), (0, 0, -7)); grid(lambda u, v: ((u - .5) * 1.6, (v - .5) * 2.03, .018 + .55 * np.clip(u + (1 - v) - 1.60, 0, 1) ** 1.7 + .006 * sin(u * 5)), 50, 50, g=.98, paper='feelings')
    pencil = [lathe([(1e-4, 0), (.010, .035)], 24, g=.1), lathe([(.010, .035), (.045, .165)], 24, g=.95), lathe([(.045, .165), (.045, 1.12)], 6, 20, g=.45), lathe([(.047, 1.12), (.047, 1.22)], 28, g=.8), lathe([(.043, 1.22), (.043, 1.30), (.034, 1.33), (1e-4, 1.335)], 28, g=.95)]
    for o in pencil: move(o, (0, 0, .062), (-90, 0, 0)); move(o, (.34, -.78, 0), (0, 0, -34))
    ground(); guide([(-1.05, 0, 0), (1.35, 0, 0)]); guide([(0, -1.3, 0), (0, 1.35, 0)])
    return dict(az=-16, el=50, lens=70)


# 贝托尼：“那就委托费德里科你帮我吃他个一百球吧”（送葬人密录1）。前一句说的是“十球挑战”：十支蛋筒插在木架上，一支摞十个，整整一百个
def bettoni():
    N, gap, top, tall, wide = 10, 1.84, 2.55, 2.3, .56; count = 0; X = [(i - (N - 1) / 2) * gap for i in range(N)]; L = X[-1] + 1.02; deck = 1.60                    # 筒口高、筒长、筒口半径、板面高
    hole = wide * (deck - top + tall) / tall + .012; shelf = plate([(-L, -.72), (L, -.72), (L, .72), (-L, .72)], .17, .02, holes=[circle(hole, 72, (x, 0)) for x in X], g=.80); move(shelf, (0, 0, deck - .085), (90, 0, 0))
    for m in (-1, 1): box((m * (L - .24) - .09, -.62, 0), (m * (L - .24) + .09, .62, deck - .17), .02, g=.72); box((m * (L - .24) - .13, -.80, 0), (m * (L - .24) + .13, .80, .16), .03, g=.72)          # 两头的腿和脚
    box((-L + .24, .34, .30), (L - .24, .46, .56), .015, g=.66)                                                                                                              # 后面一根横档
    for i, x in enumerate(X):
        cone = grid(lambda u, v, x=x: (x + wide * np.maximum(v, .012) * cos(u * TAU), wide * np.maximum(v, .012) * sin(u * TAU), top - tall + tall * v), 96, 24, (True, False), 60, g=.72, paper='waffle'); rim = ring(wide * .985, .040, (x, 0, top - .02), n=90, flat=1.3, g=.80)
        z, sway, phase = top + .22, rng.uniform(.07, .15) * rng.choice([-1, 1]), rng.uniform(0, 1.5)
        for j in range(10):
            r = .60 - .018 * j; seed = rng.uniform(0, 99); count += 1; blue = int(j == 9 and i == 3); cx, cy = x + sway * sin(phase + j * .42) * min(1, .3 + j / 6), .05 * sin(phase * 3 + j * .9)
            def scoop(u, v, cx=cx, cy=cy, z=z, r=r, seed=seed):                                          # 上面是挖球勺刮出来的圆顶，下沿一圈挤出来的毛边，压在下一个球上
                a, b = u * TAU, v * pi; rag = .5 + .28 * sin(a * 4 + seed) * sin(a * 3 + seed * 1.7) + .16 * sin(a * 9 + seed * 2.3) + .08 * sin(a * 17 + seed); edge = .715 + .040 * rag; lip = np.exp(-(np.clip(v - edge, 0, None) / .022) ** 2 - (np.clip(edge - v, 0, None) / .055) ** 2)
                q = r * (1 - .10 * (v > edge) + (.03 + .19 * rag) * lip + .010 * sin(a * 3 + b * 9 + seed)); return cx + q * sin(b) * cos(a), cy + q * sin(b) * sin(a), z + q * cos(b) * .94
            o = grid(scoop, 96, 72, (True, False), 75, g=.93, blue=blue); o.data.flip_normals(); o.data.update(); z += r * 1.31
    assert count == 100; ground(); guide([(-L - .9, 0, 0), (L + .9, 0, 0)]); guide([(X[3], 0, -.3), (X[3], 0, z + 1.1)]); joint((X[3], -.6, deck), 11)
    return dict(az=-21, el=12, lens=62)


if __name__ == '__main__': shoot(pathlib.Path(OUT) / WHICH, wide=WIDE, samples=SAMPLES, **globals()[WHICH]())
