"""六张旅途照片，第二版：景里的东西都做成真的（锈、积灰、石头的棱、一片片的叶子、有厚度的云），再上一层很薄的笔触。
用法（在项目文件夹里）：<Blender> -b --factory-startup --python art/orgs/routezero/photos.py -- 公路 数据.npz [--w 2400] [--samples 96]
构图、镜头、太阳照第一版（views.py），只换做法和细节。上色和相纸在 photo_finish.py。"""
import importlib, math, pathlib, random, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'near/rim-billiton'))
import photokit as P
from photokit import K, M, bar, crate, curve, drum, fan, fbm, pipe, place, steel, tower, trims
A = sys.argv[sys.argv.index('--') + 1:]; take = lambda n, d: A[A.index(n) + 1] if n in A else d
name, target, W, SAMPLES = A[0], A[1], int(take('--w', '2400')), int(take('--samples', '96'))
K.reset('CYCLES', SAMPLES); bpy.context.scene.view_settings.view_transform = 'Raw'
step = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def asphalt(t, centre, half, unit=1.):
    """旧柏油：骨料、修补缝、裂纹、磨掉的白线，路边漫上来的沙"""
    s = (t.x - centre) / half; a = s.abs(); big, mid, fine = t.noise(2.4, 6, .55, (1, .35, 1), 1), t.noise(.5, 6, .6, (1, .5, 1), 2), t.noise(.05, 5, .65, seed=3); grain = t.cells(.030, seed=5, kind='F1'); c = t.mix('#3a302a', '#6e6156', (big * .30 + mid * .22 + fine * .22 + .42).clip()); c = t.mix(c, '#a19688', (1 - grain.ramp(.05, .30)) * fine.ramp(-.2, .9) * .5)
    track = (1 - (a - .42).abs().ramp(.0, .22)); c = t.mix(c, '#7b7066', track * (big * .3 + .5).clip() * .45); crack = (1 - t.cells(1.7, (1, .55, 1), 3).ramp(.0, .014)) * mid.ramp(-.3, .5); tar = (1 - (t.noise(2.6, 3, .5, (1, .22, 1), 8).abs()).ramp(.0, .022)) * big.ramp(.0, .5); c = t.mix(c, '#241e1a', (crack * .55 + tar * .5).clip()); worn = (mid * .55 + fine * .45 + big * .25)
    side = 1 - (a - .88).abs().ramp(.020, .030); dash = (1 - (s - .02).abs().ramp(.018, .028)) * (1 - ((t.math('FRACT', t.y / 5.4) - .28).abs()).ramp(.27, .285)); c = t.mix(c, '#d8d0c2', ((side + dash).clip() * (worn * 1.1 - grain * .5).ramp(-.62, .42) * .80)); sand = (a * 1.0 + big * .10 + mid * .09 + fine * .05).ramp(.84, 1.03); drift = (big * .7 + mid * .45).ramp(.55, 1.1) * .42; c = t.mix(c, '#b59a7c', (sand + drift * (1 - sand)).clip())
    return t.finish(c, (.72 + fine * .08 + sand * .3 - tar * .25).clip(), t.bump(fine * .5 - grain * .5 - crack * 1.4 + sand * 1.2, .012, .8), spec=.35)


def highway():
    """照 Avg_bg_76_g1：旧公路伸向远处，右边输送架和大瓶树，左边远处一丛树、一座破了口的高塔"""
    cam = dict(eye=(-1.5, -19, 2.0), aim=(-.6, 10, 2.9), fov=48); P.heaven('公路', (206, 44), 4.6, (1, .90, .76), 1.15); RX, RW = -2.35, 2.12; r = random.Random(7); q = np.random.default_rng(7)
    def height(x, y): e = np.abs(x - RX) / RW; off = step(1.0, 1.5, e); return off * (fbm(x * .16, y * .11, 3, 5) * .34 + fbm(x * .9, y * .8, 4, 4) * .07 + .05) - np.exp(-((e - 1.45) / .22) ** 2) * .16 + step(1.7, 4, e) * .10 - .03 + step(60, 300, y) * fbm(x * .012, y * .006, 9, 4) * 2.2
    P.ground(P.soil('土', '#63483a', '#9d7d60', '#cbb292'), height, cam['eye'], 1.2, 1600, 40); y = np.concatenate([np.linspace(-18.6, 60, 900), np.geomspace(61, 1500, 120)]); x = np.linspace(-1.08, 1.08, 41); X, Y = np.meshgrid(x, y); Z = .035 - .05 * X ** 2 + fbm(X * 1.4, Y * .3, 5, 3) * .008; i = np.arange((len(y) - 1) * 41).reshape(-1, 41)[:, :-1].ravel(); P.obj('路', np.stack([X * RW + RX, Y, Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + 42, i + 41], 1), asphalt(P.T('柏油'), RX, RW), 180, 1)
    # 草、灌木、石子
    straw = [P.leaf('草1', '#b99c68', '#93794a'), P.leaf('草2', '#94804e', '#6b683c'), P.leaf('草3', '#cbb588', '#a58c5c')]; tuft = P.grass(straw, 10, 3, 60, .34, 1., .010); green = P.bush([P.leaf('丛1', '#55592c', '#7c7338'), P.leaf('丛2', '#6d6a35', '#947f45'), P.leaf('丛3', '#8a7440', '#b0905a')], 6, 3, 1500, .034); rocks = P.stones([P.rock('石1', '#6e5140', '#b18a68', .5), P.rock('石2', '#5a4a40', '#97816c', .5)], 8, 5)
    def spots(n, lo, hi, size, near=1.35, far=60, clump=.0, k=1.5, side=0):
        out = []
        while len(out) < n:
            y = -18.4 + far * q.random() ** k; d = y + 19; x = q.uniform(-.55, .62) * d * 1.05 - 1.2 + q.normal() * .4; e = abs(x - RX) / RW
            if e < near or (side and (x - RX) * side < 0): continue
            if clump and fbm(np.array([x * .35]), np.array([y * .30]), 21, 4)[0] < clump * q.uniform(.4, 1.3) - .12: continue
            out.append((x, y, float(height(np.array(x), np.array(y))) - .02, q.uniform(lo, hi) * size, q.uniform(0, 6.28), q.normal() * .10, q.normal() * .10))
        return out
    P.strew(tuft, spots(15000, .5, 1.25, .36, 1.20, 78, .16, 1.45)); P.strew(green, spots(1300, .4, 1.3, .32, 1.4, 70, .12, 1.3)); P.strew(tuft, spots(2600, .3, .9, .26, 1.3, 40, -.6, 1.5)); P.strew(green, spots(260, .5, 1.2, .34, 1.5, 24, -.6, 1.1, 1)); P.strew(rocks, spots(3600, .15, 1., .085, 1.05, 30, 0, 1.6)); P.strew(rocks, [(x, y, z - s * .2, s * 1.0, a) for x, y, z, s, a, *_ in spots(110, .3, 1.2, .26, 1.4, 34, .1, 1.3)])
    P.strew(green, [(x, y, .0, s, a) for x, y, s, a in ((1.75, -12.6, .55, 1), (2.5, -11.6, .66, 2), (1.25, -11.9, .34, 3), (3.1, -10.6, .60, 4), (2.0, -10.6, .36, .4), (3.7, -9.2, .7, 5), (1.0, -13.3, .30, 1.7), (-5.9, -10.4, .42, 2.2), (-6.9, -8.4, .62, .3), (-5.5, -9.2, .30, 4))])
    # 瓶树
    skin, skin2 = P.bark('皮', '#b88a68', '#6d4a37'), P.bark('皮2', '#9c7558', '#57402f'); leaves = P.leaf('树叶', '#4a5030', '#7d7646'); P.boab(6.5, 4.6, 7.8, skin, leaves, 3, .20, .56, tall=.60, leafsize=.0085); P.boab(10.4, 8.6, 6.4, skin2, leaves, 8, .19, .48, leafsize=.010); [P.boab(x, y, h, skin2, leaves, i, .10, .42, leafsize=.013) for i, (x, y, h) in enumerate(((-11.6, 40, 5.2), (-14.8, 45, 5.6), (-9.0, 50, 4.6), (-18.6, 62, 6.4), (-12.6, 60, 4.4)))]
    P.strew(green, [(-12 + r.uniform(-5, 4), 42 + r.uniform(-3, 14), 0, r.uniform(.8, 1.9), r.random() * 6) for _ in range(26)])
    big = P.stones([P.rock('岩1', '#6b4b3b', '#bb8f6e', 1.2), P.rock('岩2', '#59483e', '#a08570', 1.2)], 7, 12, 1.1); P.strew(big, [(5.0, 1.6, .1, (.9, .8, 1.5), .4, .3, .1), (5.7, .9, .0, (1.0, .7, .9), 1.4, .1, .4), (7.7, 1.2, .1, (1.2, .9, 1.0), 2.4), (8.8, 2.0, .1, (.9, .9, 1.4), 3.0, -.3, .1), (4.4, 2.3, .0, (.5, .5, .8), 4), (6.6, .3, -.05, (.6, .5, .4), 5)])
    # 输送架：钢梁、托辊、一节节盖板、机头箱、桁架腿
    m = M(); a, b = np.array((3.35, 2.2, 5.25)), np.array((5.0, -10.4, .10)); d = (b - a) / np.linalg.norm(b - a); s = np.array((.60, 0, 0)); up = np.cross(d, s); up = up / np.linalg.norm(up) * (1 if np.cross(d, s)[2] > 0 else -1); L = np.linalg.norm(b - a); at = lambda f, e=0., h=0.: tuple(a + (b - a) * f + s * e + up * h)
    for e in (-1, 1): bar(m, 'red', at(0, e, 0), at(1, e, 0), .10, .24); bar(m, 'red', at(0, e * 1.12, .12), at(1, e * 1.12, .12), .05, .03); bar(m, 'pole2', at(0, e * 1.05, .58), at(.62, e * 1.05, .58), .028) if e > 0 else None; bar(m, 'pole2', at(0, e * 1.05, .34), at(.62, e * 1.05, .34), .020) if e > 0 else None
    n = 34
    for i in range(n):
        f, g = i / n, (i + 1) / n - .002; tone = r.random(); k = 'red' if tone < .68 else 'black' if tone < .84 else 'sheet'; h = .14 + r.uniform(0, .03)
        if r.random() > .07: m.add(k, [at(f, -.88, h), at(f, .88, h), at(g, .88, h), at(g, -.88, h), at(f, -.88, h - .05), at(f, .88, h - .05), at(g, .88, h - .05), at(g, -.88, h - .05)], [(0, 1, 2, 3), (4, 5, 1, 0), (6, 7, 3, 2), (5, 6, 2, 1), (7, 4, 0, 3)]); bar(m, 'pole2', at(f + .003, -.86, h + .012), at(f + .003, .86, h + .012), .03, .02)
        pipe(m, 'pole2', [at(f, -.95, -.02), at(f, .95, -.02)], .045, 10)
        if f < .62 and i % 2 == 0: bar(m, 'pole2', at(f, 1.05, .1), at(f, 1.05, .60), .028)
        for e in (-1, 1): bar(m, 'red', at(f, e, -.12), at(min(1, f + .5 / n), e, -.34), .03); bar(m, 'red', at(f + .5 / n, e, -.34), at(min(1, f + 1 / n), e, -.12), .03)
    for e in (-1, 1): bar(m, 'red', at(0, e, -.34), at(.97, e, -.34), .06, .06)
    tower(m, 'pole', 3.35, 2.3, 5.1, .52, .44, 7, .085, plate='pole2'); tower(m, 'pole', 4.15, -3.9, 2.45, .36, .32, 4, .07, plate='pole2'); m.box('sheet', 3.35, 2.45, 5.0, 1.25, 1.35, .95); m.box('black', 3.35, 1.80, 5.15, .7, .1, .5); m.box('red', 3.35, 2.45, 5.95, 1.45, 1.5, .06); [m.box('pole2', 3.35 + i * .62, 2.45, 4.98, .05, 1.4, 1.0) for i in (-1, 0, 1)]; pipe(m, 'pipe', [(3.9, 2.4, 5.9), (3.9, 2.4, 6.5), (4.2, 2.6, 6.7)], .07, 10, 'pole2'); bar(m, 'pole2', (2.8, 1.75, 5.98), (2.8, 1.75, 6.5), .03)
    # 右后方的蓝料仓和高架廊
    Q = M(); X0 = -1.6; Q.box('sheet', 12.6, 10.5, 6.4, 3.2, 3.0, 3.4, .12); [P.corrugated(Q, 'sheet', (11.0 + .19, 8.80 + .19 * .12, 6.45 + j * 1.13), (1, .12, 0), (0, 0, 1), 3.15, 1.10, .16, .025, 1, r) for j in range(3)]; Q.box('pole2', 12.6, 10.5, 9.8, 3.4, 3.2, .16, .12); [bar(Q, 'pole2', (x, y, 0), (x, y, 6.5), .20) for x in (11.3, 13.9) for y in (9.4, 11.6)]; [bar(Q, 'pole2', (11.3, y, z), (13.9, y, z + 2.1), .08) for y in (9.4, 11.6) for z in (.6, 2.7)]; [bar(Q, 'pole2', (13.9, y, z), (11.3, y, z + 2.1), .08) for y in (9.4, 11.6) for z in (.6, 2.7)]
    g0, g1 = np.array((7.4, 13.2, 1.2)), np.array((12.4, 10.6, 7.6)); [Q.add('white', [tuple(g0 + (g1 - g0) * f + o) for f in (i / 12, (i + .97) / 12) for o in ((0, -.7, 0), (0, -.7, 1.1), (0, 0, 1.5), (0, .7, 1.1), (0, .7, 0))], [(0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0), (0, 1, 2, 3, 4), (9, 8, 7, 6, 5)]) for i in range(12)]; tower(Q, 'pole2', 9.6, 12.2, 3.0, .5, .4, 4, .09); bar(Q, 'white', (13.6, 10.6, 8.0), (24, 13, 9.6), 1.3, 1.2); tower(Q, 'pole2', 16.4, 11.4, 5.9, .5, .4, 6, .09)
    # 远处：破了口的塔、斜的钢骨、两根尖石
    T_ = M(); T_.prism('sheet3', [(-3.4, 94), (-.2, 94), (-.2, 97), (-3.4, 97)], 0, 14.5, .93); T_.prism('sheet3', [(-3.4, 94), (-1.9, 94), (-1.9, 97), (-3.4, 97)], 14.4, 18.4, .9); [T_.box('black', x, 93.9, z, .5, .3, .9) for x in (-2.6, -1.2) for z in (3, 6, 9.4, 12)]; [bar(T_, 'pole2', (0, 94 + j, 14 - i * 2.2), (1.4 + i * 1.15, 94 + j, 0), .30) for i in range(6) for j in (0, 3)]; [bar(T_, 'pole2', (0, 94, z), (max(.6, (14.2 - z) * .56), 94, z), .24) for z in (2, 4.4, 6.8, 9.2, 11.6)]
    place(m, trims(.9)); place(Q, trims(1.6), -1.4, 3.5); place(T_, trims(6)); far = P.rock('远石', '#5c5a60', '#8b8076', 5); P.strew(P.stones([far], 3, 40, 1.3), [(-9.5, 96, 3.4, (1.5, 1.5, 7.2), .4, .06, .16), (-7.2, 99, 2.2, (1.2, 1.2, 5.0), 1.2, .0, -.12), (2.6, 101, .8, (3.6, 2, 1.9), .3)])
    hill = P.rock('远山', '#6b5d58', '#a8917c', 40, .8, '#c4ab8c', .5); P.ridge(hill, 520, 620, 52, 5, -4, x0=-120); P.ridge(hill, 900, 1100, 120, 9, -6, x0=160); P.ridge(P.rock('近坡', '#7d5a42', '#b48c66', 14, .6), 190, 260, 7.5, 13, -1.5, x0=60)
    return cam


class Swap(M):
    """借近景搭好的城时，把里面粗的灌木、石头挑出来不要，只记住它们在哪、多大，换成细的"""
    def __init__(s, keys): super().__init__(); s.keys, s.found = set(keys), []
    def add(s, k, v, f):
        if k in s.keys: c = np.mean(v, 0); s.found.append((k, *c, float(np.max(np.abs(np.array(v) - c))))); return
        super().add(k, v, f)


def borrow(code, turn, x, y, z, size, unit, soil, rust=.45, special=None, swap=(), index=10, tweak=None):
    q = importlib.import_module('city_' + code); m = Swap(swap)
    if tweak: tweak(q)
    q.build(m); q.last = m.d; t = math.radians(turn); place(m, P.city_mats({k: v for k, v in q.MAT.items() if k in m.d}, unit, soil, rust, special), x, y, z, t, size, index, 28); c, s = math.cos(t), math.sin(t); return q, [(k, (X * c - Y * s) * size + x, (X * s + Y * c) * size + y, Z * size + z, r * size) for k, X, Y, Z, r in m.found], (lambda X, Y, Z: ((X * c - Y * s) * size + x, (X * s + Y * c) * size + y, Z * size + z))


def fittings(m, src, r, keys, look=(0, -1, .4), least=.030, much=1., tone=('iron', 'iron2', 'iron3', 'r4'), lamp='glow', unit=1.):
    """在已经搭好的平面上添零件：板边、铆钉、检修门、百叶风口、管子、线盒；朝上的面放风机、天窗、管道、栏杆。src 是近景那份面，只看朝镜头的"""
    look = np.array(look) / np.linalg.norm(look); T = .0016 * unit; box = lambda k, o, u, v, n, w, h, d: m.add(k, [tuple(o + u * a + v * b + n * c) for c in (0, d) for a, b in ((0, 0), (w, 0), (w, h), (0, h))], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    for k in keys:
        if k not in src: continue
        V, F = src[k]
        for f in F:
            if len(f) != 4: continue
            a, b, c, d = (np.array(V[i], float) for i in f); u, v = b - a, d - a; w, h = np.linalg.norm(u), np.linalg.norm(v)
            if w < least or h < least or w > 1.2 or h > 1.2 or np.linalg.norm(a + c - b - d) > .02 * (w + h): continue
            u, v = u / w, v / h
            if abs(u @ v) > .15: continue
            n = np.cross(u, v)
            if n @ look < .08: continue
            up = n[2] > .85; side = abs(n[2]) < .35
            if side and abs(u[2]) > .7: a, u, v, w, h = a + v * h, -v, u, h, w                              # 让 v 朝上
            if side and v[2] < 0: a, v = a + v * h, -v
            if side and np.cross(u, v) @ n < 0: a, u = a + u * w, -u
            if side:
                for o, W, H in ((0, w, T * 2.2), (h - T * 2.2, w, T * 2.2)): box(r.choice(tone), a + v * o, u, v, n, W, H, T)
                if w > .05: [box(r.choice(tone), a + u * x, u, v, n, T * 1.8, h, T) for x in np.arange(0, w, max(.035, w / r.randint(2, 5)))]
                for x in np.arange(.006, w - .004, .011 * unit): box(tone[2], a + u * x + v * T * .6, u, v, n, T, T, T * 1.6); box(tone[2], a + u * x + v * (h - T * 1.7), u, v, n, T, T, T * 1.6)
                for _ in range(int(min(14, w * h * 900 * much / unit ** 2) + r.random())):
                    s_ = r.uniform(.007, .018) * unit; x, y = r.uniform(.004, max(.005, w - s_ - .004)), r.uniform(.004, max(.005, h - s_ - .004)); o = a + u * x + v * y; t = r.random()
                    if t < .30: box(r.choice(tone), o, u, v, n, s_, s_ * r.uniform(.6, 1.2), T * 2.4); [box(tone[2], o + v * s_ * (.15 + .2 * j), u, v, n, s_ * .86, s_ * .08, T * 3.2) for j in range(4)]
                    elif t < .52: box(r.choice(tone), o, u, v, n, s_ * .7, min(h * .8, s_ * 1.5), T * 1.6); box(tone[0], o + u * s_ * .1 + v * s_ * .1, u, v, n, s_ * .5, min(h * .7, s_ * 1.2), T * 2.2)
                    elif t < .80: H = r.uniform(.3, .9) * h; g = T * r.uniform(1., 2.); y0 = r.uniform(0, h - H); p0 = a + u * x + n * g * 1.6; P_ = [p0 + v * y0, p0 + v * (y0 + H)]; vv, ff = P.limb(P_, [g, g], 7, 1, 0); m.add(r.choice(tone), vv, ff); [box(tone[2], a + u * (x - g * 1.5) + v * z, u, v, n, g * 3, g, g * 3) for z in np.arange(y0 + .01, y0 + H, .022)]
                    elif t < .90: box(lamp, o, u, v, n, s_ * .5, s_ * .28, T * 2); box(tone[2], o - v * T, u, v, n, s_ * .5, T, T * 4)
                    else: W = r.uniform(.3, .8) * w; g = T * 1.1; vv, ff = P.limb([a + u * x * .3 + v * y + n * g * 1.5, a + u * min(w, x * .3 + W) + v * y + n * g * 1.5], [g, g], 7, 1, 0); m.add(r.choice(tone), vv, ff)
            elif up:
                if min(w, h) > .045 and r.random() < .55:
                    for A_, d_, L in ((a, u, w), (a + u * w, v, h), (a + v * h, u, w), (a, v, h)):              # 屋顶一圈栏杆
                        n_ = max(2, int(L / .016)); [bar(m, tone[0], tuple(A_ + d_ * L * i / n_), tuple(A_ + d_ * L * i / n_ + (0, 0, .013)), .0013) for i in range(n_ + 1)]; [bar(m, tone[0], tuple(A_ + (0, 0, z)), tuple(A_ + d_ * L + (0, 0, z)), .0013) for z in (.0065, .013)]
                for _ in range(int(min(10, w * h * 700 * much / unit ** 2) + r.random())):
                    s_ = r.uniform(.008, .020) * unit; x, y = r.uniform(.003, max(.004, w - s_)), r.uniform(.003, max(.004, h - s_)); o = a + u * x + v * y; t = r.random(); H = s_ * r.uniform(.3, .9)
                    if t < .42: box(r.choice(tone), o, u, v, n, s_, s_ * .8, H); [box(tone[2], o + u * s_ * (.12 + .2 * j) + v * s_ * .06, u, v, n, s_ * .07, s_ * .68, H + T) for j in range(4)]
                    elif t < .62: vv, ff = P.limb([o, o + (0, 0, H * 1.8), o + (0, 0, H * 1.8), o + (0, 0, H * 2.1)], [s_ * .22, s_ * .22, s_ * .36, s_ * .30], 10, 1, 0); m.add(r.choice(tone), vv, ff + [tuple(range(30, 40))])
                    elif t < .82: L = r.uniform(.3, .8) * w; g = T * 1.6; vv, ff = P.limb([o + n * g * 2, a + u * min(w * .98, x + L) + v * y + n * g * 2], [g, g], 7, 1, 0); m.add(r.choice(tone), vv, ff)
                    else: bar(m, tone[2], tuple(o), tuple(o + (0, 0, s_ * r.uniform(1.2, 3))), .0014)


def dress(m, q, r):
    """给大铁屯的桶身添零碎：立管、爬梯、箱子、小窗、一圈圈螺栓、垂下来的电缆、栏杆"""
    on = lambda D, a, z, o=0.: (D[0] + (D[2] + o) * math.cos(a), D[1] + (D[2] + o) * math.sin(a), z)
    for D, base, cols in ((q.L_, .33, ('tan4', 'iron4', 'tan3')), (q.B_, .60, ('blue3', 'iron', 'blue4')), (q.O_, .33, ('rust3', 'iron2', 'pipe2')), (q.R_, .33, ('iron3', 'iron4', 'iron2'))) + tuple((e, .32, ('iron2', 'iron4', 'pipe2')) for e in q.SM):
        top, R = D[3], D[2]; full = R > .15; around = lambda: math.radians(r.uniform(-168, -12))
        for z in np.arange(base + .02, top - .01, .045 if full else .06):                       # 一圈细箍，上面一排螺栓
            if r.random() < .55: q.hoop(m, cols[0], D[0], D[1], R - .002, R + .0055, z, z + .005, -175, 170, 60)
            n = int(R * 210); [m.box(cols[1], *on(D, math.radians(-172 + 164 * i / n), 0, .0062)[:2], z + .010, .0036, .0036, .0036, math.radians(-172 + 164 * i / n)) for i in range(n) if r.random() < .8] if full else None
        for _ in range(int(R * 95)):                                                             # 立管：一两根一起，带卡箍
            a = around(); z0 = r.uniform(base, top - .12); z1 = min(top - .01, z0 + r.uniform(.08, .36)); g = r.uniform(.0025, .0055)
            for j in range(r.choice((1, 1, 2, 3))): A = a + j * g * 2.6 / R; k = r.choice(cols + ('copper',)); q.tube(m, k, [on(D, A, z0, .002), on(D, A, z0 + .012, g + .008), on(D, A, z1 - .012, g + .008), on(D, A, z1, .002)], g, 7, .01); [m.box('iron3', *on(D, A, 0, g + .008)[:2], z, g * 3, g * 3, .004, A) for z in np.arange(z0 + .03, z1 - .02, .05)]
        for _ in range(int(R * 20)):                                                             # 带护笼的爬梯
            a = around(); z0 = r.uniform(base, top - .16); z1 = min(top + .012, z0 + r.uniform(.14, .34)); w = .008 / R; [q.bar(m, 'iron4', on(D, a + e * w, z0, .010), on(D, a + e * w, z1, .010), .0024) for e in (-1, 1)]; [q.bar(m, 'iron4', on(D, a - w, z, .010), on(D, a + w, z, .010), .0018) for z in np.arange(z0, z1, .010)]
            for z in np.arange(z0 + .04, z1, .026): p = [on(D, a + math.sin(t) * w * 1.25, z, .010 + (1 - math.cos(t)) * .011) for t in np.linspace(-1.5, math.pi * 1.5 - 0, 7)]; [q.bar(m, 'iron4', u, v, .0016) for u, v in zip(p, p[1:])]
        for _ in range(int(R * 150)):                                                            # 挂在墙上的箱子、风口、小窗
            a = around(); z = r.uniform(base + .01, top - .04); w, h = r.uniform(.008, .026), r.uniform(.008, .026); k = r.choice(cols + ('iron3', 'hole')); m.box(k, *on(D, a, 0, .004)[:2], z, r.uniform(.006, .016), w, h, a)
            if r.random() < .3: [m.box('iron3', *on(D, a, 0, .010)[:2], z + h * (.2 + .2 * j), .006, w * .8, h * .06, a) for j in range(4)]
            elif r.random() < .14: m.box('glow', *on(D, a, 0, .011)[:2], z + h * .3, .003, w * .5, h * .35, a)
        for _ in range(int(R * 16)):                                                             # 垂下来的电缆
            a = around(); b = a + r.uniform(.15, .5) * r.choice((-1, 1)); z = r.uniform(base + .1, top - .01); s = r.uniform(.015, .05); p = [on(D, a + (b - a) * f, z - s * 4 * f * (1 - f) - (r.uniform(0, .001)), .010) for f in np.linspace(0, 1, 9)]; [q.bar(m, 'iron3', u, v, .0020) for u, v in zip(p, p[1:])]
        for z in (() if not full else sorted(r.uniform(base + .05, top - .05) for _ in range(2))):                      # 挑出来的走道和栏杆
            a0 = r.uniform(-160, -90); a1 = a0 + r.uniform(35, 80); q.hoop(m, 'iron2', D[0], D[1], R, R + .022, z, z + .004, a0, a1, 70); q.ringrail(m, 'iron4', D[0], D[1], R + .021, z + .004, a0, a1, .017, .0022, 3); [q.bar(m, 'iron2', on(D, math.radians(t), z - .018, .0), on(D, math.radians(t), z, .020), .003) for t in np.arange(a0, a1, 8)]


def tietun():
    """照 Avg_bg_76_g15：地平线放低，土路收向城，城高过画面"""
    cam = dict(eye=(.4, -31, 1.7), aim=(.4, 12, 5.2), fov=35); P.heaven('大铁屯', (236, 40), 5.0, (1, .86, .68), .80); r, q = random.Random(11), np.random.default_rng(11); SOIL = '#cfae8c'
    city, _, _ = borrow('tietun', -10, .8, 14, -1.9, 14, .95, SOIL, .50); m = M(); dress(m, city, r); fittings(m, city.last, r, ('iron', 'iron2', 'iron3', 'iron4', 'blue', 'blue2', 'blue3', 'tan', 'tan2', 'tan3', 'rust', 'rust2', 'rust3', 'rust4', 'hot', 'hot2', 'conc', 'conc2', 'w1', 'w2', 'w3', 'w4', 'street', 'street2', 'r1', 'r2', 'r3', 'r4', 'orange'), (0, -1, .1), .024, .9, ('iron2', 'iron4', 'iron3', 'pipe'), unit=.7); place(m, P.city_mats({k: v for k, v in city.MAT.items() if k in m.d}, .5, SOIL, .45), .8, 14, -1.9, math.radians(-10), 14, 10, 30)
    RX, RW = .1, 3.0
    def height(x, y): e = (x - RX) / RW; side = np.abs(e); berm = np.exp(-((e + 1.42 + .10 * fbm(y * .2, y * 0, 31, 3)) / .26) ** 2) * (.62 + .30 * fbm(x * .7, y * .5, 32, 4)); return fbm(x * .22, y * .16, 3, 5) * .20 * step(1, 1.7, side) + np.maximum(berm, 0) * step(-4, -8, y) + fbm(x * 1.8, y * 1.2, 5, 4) * .035 * step(.9, 1.3, side) - .10 * np.exp(-((e - 1.25) / .14) ** 2) + .012 * np.sin(e * 19 + fbm(x * 0, y * .1, 6, 3) * 3) * (side < 1.1)
    def road(t, c, h):
        e = (t.x - RX) / RW; a = e.abs(); track = t.noise(.16, 5, .6, (1, .012, 1), 21, .15); fine = t.noise(.045, 6, .65, (1, .10, 1), 22); mid = t.noise(1.1, 6, .6, (1, .32, 1), 23); wash = t.noise(.20, 4, .5, (.25, 1, 1), 24); on = 1 - (a + mid * .035).ramp(.90, 1.04); w = t.mix('#a88765', '#e3cdb2', (track * .42 + fine * .24 + mid * .26 + wash * .10 + .50).clip()); salt = (mid * .6 + track * .55 + fine * .35 + (e - .1) * .5).ramp(.60, 1.15); w = t.mix(w, '#f1e6d6', salt * .8); wet = (mid * -.6 + track * .4).ramp(.45, 1.1); w = t.mix(w, '#7e6148', wet * .5); return t.mix(c, w, on * .96), h * (1 - on * .5) + (track * .5 + fine * .6) * on
    P.ground(P.soil('土', '#8b684b', '#c6a180', '#dfc4a4', extra=road), height, cam['eye'], 1.0, 1200, 30)
    brown = P.stones([P.rock('石1', '#7a5641', '#c49a78', .5), P.rock('石2', '#64493a', '#a98468', .5), P.rock('石3', '#8d6a55', '#d2b092', .5)], 10, 5); dark = P.stones([P.rock('黑石', '#33302f', '#6b635c', .5, dust=SOIL, dusty=.35)], 6, 9, .5); at = lambda x, y: float(height(np.array(x), np.array(y)))
    def along(n, f, size, meshes, pw=2.2, sink=.25):
        o = []
        for _ in range(n): x, y = f(); s = size * q.random() ** pw + size * .16; o.append((x, y, at(x, y) - s * sink, (s * q.uniform(.8, 1.3), s, s * q.uniform(.7, 1.1)), q.uniform(0, 6.3), q.normal() * .3, q.normal() * .3))
        P.strew(meshes, o)
    along(3400, lambda: (RX - RW * (1.40 + q.normal() * .20), -29 + 27 * q.random() ** 1.3), .27, brown); along(1600, lambda: (q.uniform(-14, 14), -29 + 34 * q.random() ** 1.5), .07, brown); along(900, lambda: (q.uniform(4.2, 13), q.uniform(-13, -3)), .26, dark, 1.6, .5); along(500, lambda: (q.uniform(3.4, 7), q.uniform(-24, -12)), .12, dark, 2, .4); along(900, lambda: (RX + q.normal() * RW * .5, -30 + 20 * q.random() ** 1.6), .030, brown, 1.5)
    dry = P.grass([P.leaf('草1', '#b39458', '#8d7a44'), P.leaf('草2', '#8f8248', '#5f6330')], 6, 3, 40, .3, 1., .010); P.strew(dry, [(x, y, at(x, y) - .02, q.uniform(.16, .42), q.uniform(0, 6)) for x, y in [(-4.6 - abs(q.normal()) * 2.2, -28 + 24 * q.random()) for _ in range(150)] + [(q.uniform(4, 12), q.uniform(-20, -4)) for _ in range(90)]]); green = P.bush([P.leaf('丛1', '#6b6a38', '#8f8450'), P.leaf('丛2', '#565c2f', '#7a7440')], 5, 3, 1200, .034); P.strew(green, [(q.uniform(-12, -5), q.uniform(-20, -2), -.02, q.uniform(.22, .6), q.uniform(0, 6)) for _ in range(38)] + [(q.uniform(5, 14), q.uniform(-10, 2), -.02, q.uniform(.2, .5), q.uniform(0, 6)) for _ in range(34)])
    # 路边的东西：大招牌、风车、桁架杆、集装箱、油桶、管线
    m = M(); bx, by = -7.35, -8.3; [P.corrugated(m, 'sheet', (bx - 1.0 + j * .66, by + j * .22, .92), (.95, .31, 0), (0, 0, 1), .68, 2.55, .11, .014, 1 if j == 1 else 0, r) for j in range(3)]; [bar(m, 'pole', (bx - 1.02, by - .05, z), (bx + 1.0, by + .62, z), .06) for z in (.9, 1.75, 2.6, 3.5)]; [bar(m, 'pole', (bx + e * .98, by + .28 + e * .33, 0), (bx + e * .98, by + .28 + e * .33, 3.55), .09) for e in (-1, 1)]; [bar(m, 'pole', (bx + e * .98 - .5, by + 1.7 + e * .33, 0), (bx + e * .98, by + .33 + e * .33, 3.0), .06) for e in (-1, 1)]; m.box('sheet3', bx + .28, by + .30, 1.9, .74, .03, 1.0, .315); m.box('white', bx - .52, by + .03, 1.35, .40, .03, .34, .315); m.box('red', bx + .1, by + .22, 1.2, .5, .03, .22, .315)
    fan(m, -5.3, -5.4, 3.05, .66, 3, 12, -.15); fan(m, 8.55, -6.8, 4.55, .78, 5, 12, .2); [tower(m, 'pole2', x, y, h, .16, .13, 16, .035) for x, y, h in ((-5.2, 2, 4.5), (6.6, 1, 4.3), (9.6, 3, 5.2), (-9.4, 3, 3.8))]
    [place_wire(a, b, s) for a, b, s in (((8.55, -6.8, 4.45), (16, -8.6, 2.5), .25), ((8.55, -6.8, 4.1), (16, -8.6, 2.1), .3), ((8.55, -6.8, 3.6), (15, -9.4, .2), .1), ((-5.3, -5.4, 2.9), (-7.4, -8.1, 3.4), .15), ((-5.3, -5.4, 2.9), (-5.2, 2, 4.3), .3), ((6.6, 1, 4.2), (8.55, -6.8, 4.3), .35), ((-5.3, -5.4, 2.7), (-6.2, -6.8, 0), .03))]
    crate(m, 'sheet2', -5.5, 1.5, 0, 1.5, 1.1, 1.25, .08); crate(m, 'sheet3', -4.1, 2.6, 0, 1.3, 1.0, .85, -.12); crate(m, 'sheet', -6.9, 2.4, 0, 1.5, 1.0, 1.0, .3); crate(m, 'red', -5.4, 1.7, 1.27, 1.2, .9, .8, -.1); [drum(m, k, x, y, at(x, y), .24, .72) for k, x, y in (('sheet2', -3.62, -2.2), ('red', -3.2, -1.6), ('sheet', -4.15, -1.9), ('red', 4.4, 1.2), ('sheet2', 4.95, 1.0))]; drum(m, 'red', -3.9, -3.2, at(-3.9, -3.2), .24, .72, .5); [m.box('pole2', -4.6 + i * .3, -1.2, .02 + .05 * (i % 2), .10, 1.6, .05, .5 + i * .1) for i in range(5)]
    for k, dy, rr in (('pipe', 0, .19), ('pipe', -.42, .15), ('pipe2', -.80, .10)):
        pts = [(4.1 + .02 * t ** 2 * 1.0 + .06 * t - dy * .7, -5.4 - t * 1.0, rr + .10) for t in np.linspace(0, 23, 14)]; pipe(m, k, pts, rr, 18, None, 3)
        for t in np.arange(1.2, 23, 2.7): x = 4.1 + .02 * t ** 2 + .06 * t - dy * .7; P.disc(m, 'pole2', (x, -5.4 - t, rr + .10), (.04 * t + .06, -1, 0), rr * .98, rr * 1.32, .07); P.disc(m, 'pole2', (x, -5.4 - t - .09, rr + .10), (.04 * t + .06, -1, 0), rr * .98, rr * 1.32, .05); m.box('pole2', x, -6.6 - t, 0, rr * 2.6, .16, .16)
    pipe(m, 'pipe2', [(4.7, -10.6, .2), (4.7, -10.6, .78), (4.95, -11.0, .92), (5.5, -13.4, .95), (6.1, -15.2, .90), (6.2, -15.5, .74), (6.2, -15.5, .2)], .075, 14, 'pole2', 8); [P.disc(m, 'red', (4.7, -10.75, .62), (0, -1, 0), .12, .15, .03, 24)]; [bar(m, 'red', (4.7 + .13 * math.cos(a), -10.75, .62 + .13 * math.sin(a)), (4.7 - .13 * math.cos(a), -10.75, .62 - .13 * math.sin(a)), .018) for a in (0, 1.05, 2.1)]
    place(m, trims(.7, SOIL)); skin, leaves = P.bark('皮', '#a98468', '#5f4636'), P.leaf('树叶', '#4c5030', '#7f7646'); P.boab(7.7, -3.2, 4.2, skin, leaves, 4, .115, .46, leafsize=.0080); P.boab(5.7, -1.2, 2.7, skin, P.leaf('树叶2', '#8d7a48', '#a99055'), 8, .10, .42, leafsize=.0095); P.boab(11.6, 4, 4.6, skin, leaves, 15, .11, .42, leafsize=.010)
    hill = P.rock('远山', '#5f6478', '#9a93a0', 30, .6, '#b8a8a4', .35); P.ridge(hill, 330, 420, 30, 23, -4); P.ridge(hill, 620, 800, 74, 27, -6); return cam


def place_wire(a, b, sag): P.wire(a, b, sag, .016, bpy.data.materials.get('缆') or P.steel('缆', '#3a332e', .7, .3))


def dayongquan():
    """照 Avg_76_i01_1：平顶红山、白镇、水车，前面一汪亮蓝的水"""
    cam = dict(eye=(.2, -25, 3.6), aim=(.2, 0, 2.4), fov=41); P.heaven('大涌泉镇', (222, 36), 3.7, (1, .88, .70), .95); r, q = random.Random(9), np.random.default_rng(9); SAND = '#e9cfae'; wall = lambda k, c, d=.45: P.plaster(k, c, .8, '#a98a72', d); stone = lambda k, a, b, s=1.: P.rock(k, a, b, 1.0, s, '#c99a78', .30)
    MT = {'wall': wall('墙', '#f4efe8'), 'wall2': wall('墙2', '#e8dfd3', .55), 'wall3': wall('墙3', '#cdbfa9', .7), 'mudw': wall('土墙', '#dccdb6', .7), 'mud': wall('泥', '#a97c55', .7), 'mud2': wall('泥2', '#8f6a47', .7), 'dome': wall('顶', '#c99a68', .6), 'dome2': wall('顶2', '#b0814f', .6), 'dome3': wall('顶3', '#d8b388', .5), 'quay': wall('码头', '#d9c8a8', .8), 'stone': wall('石台', '#a3927b', .9),
          'rk1': stone('山1', '#4a3040', '#94605a'), 'rk2': stone('山2', '#573640', '#a56a5c'), 'rk3': stone('山3', '#643f42', '#b87b62'), 'rkl': stone('山亮', '#83594c', '#d6a47c'), 'rkd': stone('山暗', '#33222f', '#6b4650'), 'top1': stone('山顶', '#5b3b35', '#a8765c'), 'top2': stone('山顶2', '#6a463b', '#bb8868'), 'top3': stone('山顶3', '#4c3231', '#92614f'), 'tal': stone('坡', '#6b4438', '#b98264'),
          'sand': P.soil('沙1', '#b79a78', '#dcc3a0', '#f0dfc4', .7), 'sand2': P.soil('沙2', '#9c7f60', '#c4a583', '#dcc3a2', .7), 'earth': P.soil('土1', '#80604a', '#a98465', '#c4a07e', .7), 'earth2': P.soil('土2', '#6a4b3a', '#8f6a51', '#ad8767', .7), 'dry': P.soil('干草地', '#6f5a3a', '#97804f', '#b59b66', .7),
          'red': P.timber('红木', '#a8432f', .5, .4), 'red2': P.timber('红木2', '#85352a', .5, .5), 'wood': P.timber('木', '#94765a', .5, .5), 'wood2': P.timber('木2', '#614a3b', .5, .6), 'white': falls()}
    trees = []
    def tweak(c): c.bottle = lambda m, r_, x, y, h, R: trees.append((x, y, c.g0(x, y), h, R))
    c, found, to = borrow('dayongquan', 6, .4, 0, 0, 10, .6, SAND, .5, MT, ('bush', 'bush2', 'bush3', 'rust', 'crown', 'crown2', 'trunk', 'lake', 'lake2', 'deep', 'shoal'), 10, tweak)
    leafs = [P.leaf('丛1', '#6d7038', '#8f8a48'), P.leaf('丛2', '#4e5a2f', '#767a3e'), P.leaf('丛3', '#a8703f', '#c88a4a'), P.leaf('丛4', '#8c8a4e', '#b3a765')]; green = P.bush(leafs, 8, 3, 520, .060); P.strew(green, [(x, y, z - s * .5, s * 1.5, q.uniform(0, 6)) for k, x, y, z, s in found if k.startswith(('bush', 'rust')) and y < 6])
    skin = P.bark('皮', '#a06a4c', '#58362a'); tl = P.leaf('树叶', '#5c6633', '#86864a'); [P.boab(*to(x, y, 0)[:2], h * 14.5, skin, tl, i, .11, .46, z=to(x, y, z)[2] - .1, leafsize=.0105) for i, (x, y, z, h, R) in enumerate(trees)]; P.boab(-13.5, 1, 4.4, skin, tl, 21, .11, .44, leafsize=.0105); P.boab(13.2, 3, 3.8, skin, tl, 26, .11, .44, leafsize=.011)
    # 水：一层细浪，底下透一点岸的颜色
    t = P.T('水'); big, small = t.noise(1.5, 5, .55, (.42, 1, 1), 1, .4), t.noise(.22, 4, .6, (.40, 1, 1), 2); near = (t.y + 25).ramp(0, 20); c2 = t.mix('#121d42', '#39678c', near); foam = ((t.noise(1.1, 6, .62, (.10, 1, 1), 7) * .6 + t.noise(.25, 5, .6, (.16, 1, 1), 8) * .4)).ramp(.42, 1.0) * near.ramp(.25, 1.0); c2 = t.mix(c2, '#e9eef6', foam * .62); water = t.finish(c2, .06, t.bump(big * .7 + small * .28, .05, .24), spec=.7, IOR=1.4); o = K.mesh('水', [(-90, -26, .30), (90, -26, .30), (90, -4.4, .30), (-90, -4.4, .30)], [(0, 1, 2, 3)], water); o.pass_index = 2
    def beach(x, y): return -.12 + .55 * step(-5.4, -3.2, y + fbm(x * .3, y * 0, 41, 4) * .9) * step(9.6, 11.5, np.abs(x - .4)) + fbm(x * .12, y * .10, 42, 5) * .5 * step(9, 14, np.abs(x)) + step(12, 60, y) * (.6 + fbm(x * .03, y * .02, 43, 5) * 1.6)
    P.ground(P.soil('岸', '#b08a68', '#dcbf9b', '#f2e0c6'), beach, cam['eye'], 12, 1500, 40, 480, 420)
    bar_ = lambda pts, w: P.obj('沙洲', *P.merge([(lambda c: ([(x, y + e * w * (.4 + .6 * math.sin(math.pi * i / (len(c) - 1))) * (1 + .3 * math.sin(i * .7)), .30 + (.055 if e == 0 else -.05)) for i, (x, y) in enumerate(c) for e in (-1, -.5, 0, .5, 1)], [(5 * i + j, 5 * i + 5 + j, 5 * i + 6 + j, 5 * i + 1 + j) for i in range(len(c) - 1) for j in range(4)]))(curve(pts, 14))]), MT['sand'], 180, 1)
    bar_([(-14, -12.6), (-8, -12.0), (-3, -11.6), (2.6, -10.6), (6.6, -9.6)], .34); bar_([(9.0, -14.6), (13, -14.0)], .18); P.strew(green, [(x + q.normal() * .3, y + q.normal() * .1, .30, q.uniform(.06, .16), q.uniform(0, 6)) for x, y in ((-8, -12), (-3, -11.6), (2, -10.7), (5.6, -9.8)) for _ in range(6)]); rocks = P.stones([MT['tal'], MT['rk3'], MT['sand2']], 8, 5); P.strew(rocks, [(x, y, .26, q.uniform(.04, .15), q.uniform(0, 6)) for x, y in [(x, float(np.interp(x, (-14, -8, -3, 2.6, 6.6), (-12.6, -12, -11.6, -10.6, -9.6))) + q.normal() * .10) for x in q.uniform(-13, 6, 80)] + [(q.uniform(-10, 11), q.uniform(-5.0, -4.6)) for _ in range(120)]]); P.strew(rocks, [(x, y, float(beach(np.array(x), np.array(y))) - .04, .05 + .34 * q.random() ** 3, q.uniform(0, 6)) for x, y in [(q.choice((-1, 1)) * q.uniform(9.8, 20), q.uniform(-5, 9)) for _ in range(420)]]); P.strew(green, [(x, y, float(beach(np.array(x), np.array(y))) - .02, q.uniform(.10, .50), q.uniform(0, 6)) for x, y in [(q.choice((-1, 1)) * q.uniform(9.6, 19), q.uniform(-4.6, 7)) for _ in range(420)]])
    m = M(); town_life(m, c, to, r); fan(m, -11.4, -2, 3.7, .95, 2, 12, .1); [m.box('white', x, y, .28, .5, .16, .07, a) for x, y, a in ((-4.4, -9.6, .3), (4.6, -8.1, -.2))]; [m.box('red', x, y, .34, .44, .12, .04, a) for x, y, a in ((-4.4, -9.6, .3), (4.6, -8.1, -.2))]
    for x, y, z, s in ((-6.2, -4, 7.9, .30), (-5.3, -4, 7.3, .24), (-4.4, -5, 8.0, .20), (-7.4, -4, 6.9, .22), (-3.4, -3, 7.2, .18), (5.2, -4, 7.6, .20), (6.1, -4, 7.2, .16)): a = r.uniform(-.3, .3); [m.add('gull', [(x, y, z), (x + e * s * .55, y + .05, z + s * .24 + e * a * s), (x + e * s * 1.25, y + .12, z + s * .06 + e * a * s * 1.6), (x + e * s * .5, y + .22 * s, z + s * .13 + e * a * s)], [(0, 1, 2, 3)]) for e in (-1, 1)]
    place(m, {**trims(.7, SAND), 'gull': P.plaster('鸥', '#ffffff', 1, dirty=0), 'wood': MT['wood'], 'wood2': MT['wood2'], 'dome': MT['dome'], 'hole': K.paint('窗洞', '#22262f', rough=.6), 'cloth1': P.plaster('布1', '#b8503a', 1, dirty=.3), 'cloth2': P.plaster('布2', '#d9a24a', 1, dirty=.3), 'cloth3': P.plaster('布3', '#4f7590', 1, dirty=.3), 'cloth4': P.plaster('布4', '#efe6d6', 1, dirty=.3)}); hill = P.rock('远山', '#7c6a86', '#b9a2ac', 30, .6, '#d9c0b8', .4); P.ridge(hill, 420, 520, 26, 33, -4, x0=-60); P.ridge(hill, 760, 900, 52, 37, -6, x0=120); return cam


def town_life(m, c, to, r):
    """镇上过日子的痕迹：窗台、木百叶、布篷、阳台、外楼梯、晾的布、顶上的水箱和烟囱、串旗"""
    S_ = [(-.095, .035, .046, .430), (.000, .010, .094, .310), (.128, .035, .064, .410), (.052, -.120, .052, .215), (-.148, -.158, .058, .135), (.212, -.020, .048, .270), (.335, -.015, .090, .245), (.425, .070, .062, .285), (-.400, .020, .070, .240), (-.290, .055, .050, .300), (.655, .055, .058, .205), (.462, -.085, .056, .165), (-.500, .060, .044, .175), (.225, -.125, .046, .120)]
    q = M()
    for x, y, R, h in S_:
        g = c.g0(x, y); on = lambda a, z, o=0.: (x + (R + o) * math.cos(a), y + (R + o) * math.sin(a), g + z)
        for _ in range(int(R * 120)):                                                            # 小窗：洞、窗台、一扇半开的百叶
            a = math.radians(r.uniform(-165, -15)); z = r.uniform(.03, h * .62); w = r.uniform(.008, .013); q.box('hole', *on(a, 0, .0005)[:2], g + z, .004, w, w * 1.6, a); q.box('wood2', *on(a, 0, .003)[:2], g + z - .003, .008, w * 1.5, .003, a); q.box('wood', *on(a, 0, .003)[:2], g + z + w * 1.6, .006, w * 1.3, .0025, a)
            if r.random() < .6: e = a + w * .95 / R; q.box(r.choice(('wood', 'cloth3', 'wood2')), *on(e, 0, .004)[:2], g + z, .0022, w * .55, w * 1.6, e + .5)
            if r.random() < .28: k = r.choice(('cloth1', 'cloth2', 'cloth4')); W = w * 1.3 / R; q.add(k, [on(a - W, z + w * 2.6, .001), on(a + W, z + w * 2.6, .001), on(a + W, z + w * 1.75, .018), on(a - W, z + w * 1.75, .018)], [(0, 1, 2, 3)])
        for _ in range(int(R * 26)):                                                             # 阳台
            a = math.radians(r.uniform(-150, -30)); z = r.uniform(.05, h * .55); W = .016 / R; n = 7; q.add('wood', [on(a + W * (2 * i / n - 1), z + e, o) for i in range(n + 1) for e, o in ((0, 0), (0, .017), (-.004, .017), (-.004, 0))], [(4 * i + j, 4 * i + 4 + j, 4 * i + 4 + (j + 1) % 4, 4 * i + (j + 1) % 4) for i in range(n) for j in range(4)]); [bar(q, 'wood2', on(a + W * (2 * i / n - 1), z, .016), on(a + W * (2 * i / n - 1), z + .013, .016), .0016) for i in range(n + 1)]; [bar(q, 'wood2', on(a + W * (2 * i / n - 1), z + .013, .016), on(a + W * (2 * i / n + 2 / n - 1), z + .013, .016), .0018) for i in range(n)]
        if r.random() < .8:                                                                      # 绕着墙往上的外楼梯
            a0 = math.radians(r.uniform(-150, -80)); n = 26; z1 = h * r.uniform(.3, .5)
            for i in range(n): a = a0 + i * .010 / R; q.box('wood', *on(a, 0, .006)[:2], g + .004 + z1 * i / n, .013, .010, .0028, a); i % 3 == 0 and bar(q, 'wood2', on(a, z1 * i / n, .012), on(a, z1 * i / n + .014, .012), .0014)
            bar(q, 'wood2', on(a0, .018, .012), on(a0 + n * .010 / R, z1 + .016, .012), .0018)
    for a, b, k in (((-.40, -.05, .15), (-.148, -.21, .12), 9), ((.052, -.17, .15), (.335, -.10, .15), 11), ((-.148, -.21, .13), (.052, -.17, .15), 9), ((.335, -.10, .14), (.60, -.09, .13), 10), ((-.60, .0, .13), (-.40, -.05, .15), 8)):               # 拉在房子之间的绳，挂着布和小旗
        P_ = lambda f: tuple(a[i] + (b[i] - a[i]) * f - (.10 * f * (1 - f) if i == 2 else 0) for i in range(3)); [bar(q, 'wood2', P_(i / 20), P_((i + 1) / 20), .0012) for i in range(20)]
        for i in range(k): f = (i + .5) / k; p, e = P_(f - .018), P_(f + .018); d = r.uniform(.010, .020); q.add(r.choice(('cloth1', 'cloth2', 'cloth3', 'cloth4', 'cloth4')), [p, e, (e[0], e[1] - .002, e[2] - d), (p[0], p[1] - .002, p[2] - d)], [(0, 1, 2, 3)])
    for k, (v, f) in q.d.items(): m.add(k, [to(*p) for p in v], f)


def falls():
    """水斗里倒下来的水：一股一股的白"""
    t = P.T('瀑布'); n = t.noise(.10, 6, .6, (1, 1, .10), 3); f = t.noise(.03, 4, .6, (1, 1, .16), 5); c = t.mix('#a9c6d6', '#ffffff', (n * .5 + f * .3 + .6).clip()); return t.finish(c, .35, t.bump(n + f * .5, .05, .9), spec=.5)


def taiyanggu():
    """太阳谷：露天大坑，后面一排厂房。官方没有全貌，用近景定稿的那座，背后换成真的层层崖壁"""
    cam = dict(eye=(-1, -25, 9.6), aim=(0, 1.5, 2.0), fov=39); P.heaven('大铁屯', (232, 36), 5.2, (1, .84, .64), 1.0); r, q = random.Random(5), np.random.default_rng(5); SOIL = '#c99a70'; earth = lambda k, a, b, u=.7: P.rock(k, a, b, u, 1.6, '#cfa27a', .35, .22); pits = {'w0': ('#6f4a38', '#b58566'), 'w0a': ('#80573f', '#c79874'), 'w0b': ('#5f3e30', '#a27257'), 'w1': ('#573829', '#96684c'), 'w1a': ('#67442f', '#a9785a'), 'w1b': ('#4a3026', '#855a42'), 'w2': ('#36261f', '#66483a'), 'w2a': ('#402d25', '#735244'), 'w2b': ('#2c1f1a', '#573d32')}
    MT = {k: earth(k, *v) for k, v in pits.items()}; ground_ = lambda k, a, b, c: P.soil(k, a, b, c, .45); MT.update({k: ground_(k, '#8d6a50', '#bb9676', '#d6b795') for k in ('b0', 'b0a', 'b1', 'b1a', 'rim', 'rim2', 'rim3', 'road', 'yard')}); MT.update({k: ground_(k, '#5f4536', '#8f6d55', '#ab8a70') for k in ('b2', 'b2a', 'talus', 'talus2', 'bank')}); MT.update({'clay': ground_('红土', '#5e2c20', '#8a4632', '#a3604a'), 'clay2': ground_('红土2', '#6b3426', '#96503a', '#ae6c54')}); MT.update({k: P.plaster(k, c, .6, '#6f5545', .9) for k, c in (('tz', '#8a5e4b'), ('tz2', '#97705c'), ('tz3', '#7a5241'), ('tz4', '#a57f6c'), ('cwall', '#7d766c'), ('cwall2', '#69635b'), ('cap', '#cdbda3'), ('cpil', '#978e80'), ('tztop', '#bfa48f'), ('h1', '#8b6e58'), ('h2', '#7a5342'))})
    black = P.rock('矿渣', '#19181b', '#4b4745', .8, .2, '#6d5b4e', .25); heaps = []
    def tweak(c): c.heap = lambda m, r_, x, y, cones, R, n=54, k=13, z0=None: heaps.append((x, y, cones, R, c.gz(x, y)))
    c, found, to = borrow('taiyanggu', 14, 0, 0, 0, 10, .55, SOIL, .48, MT, ('slag', 'slag2', 'slag3', 'slag4'), 10, tweak); coal = P.stones([black, P.rock('矿石', '#24242b', '#5c5c68', .6, .2, '#6d5b4e', .2)], 9, 7); lumps = []
    for x, y, cones, R, z in heaps:                                                               # 矿渣山：先有山形，再铺满大大小小的块
        g = np.linspace(-R * 1.12, R * 1.12, 170); X, Y = np.meshgrid(g, g); H = np.zeros_like(X)
        for dx, dy, h, s in cones: e, b = np.hypot(X - dx, Y - dy), np.arctan2(Y - dy, X - dx); H = np.maximum(H, h * 1.04 - s * e * (1 + .10 * np.sin(b * 9 + dx * 90) + .06 * np.sin(b * 21)))
        D = np.hypot(X, Y) / R; H = H + fbm(X * 26, Y * 26, 3, 5) * .014 - .10 * step(.80, 1.08, D); V = np.stack([X + x, Y + y, H + z], -1).reshape(-1, 3); V = np.array([to(*p) for p in V]); n = 170; i = np.arange((n - 1) * n).reshape(-1, n)[:, :-1].ravel(); P.obj('渣山', V, np.stack([i, i + 1, i + n + 1, i + n], 1), black, 60, 10)
        for _ in range(int(5200 * R / .285)): k = q.integers(0, len(V)); d = D.ravel()[k]; s = (.03 + .20 * q.random() ** 3.2) * (1 + .5 * (d > .7)); lumps.append((*(V[k] + q.normal(size=3) * .03), (s, s * q.uniform(.7, 1.2), s * q.uniform(.6, 1)), q.uniform(0, 6), q.normal() * .6, q.normal() * .6)) if H.ravel()[k] > .0 else None
    P.strew(coal, lumps, 10)
    def land(x, y):
        d = np.hypot(x, y); a = np.arctan2(y, x); w = fbm(x * .055, y * .055, 61, 6) * 7 + fbm(x * .22, y * .22, 62, 5) * 1.8; e = d + w - 19.5 - 4 * np.sin(a * 2 + .6); rise = lambda e0, h, s: h * step(0, s, e - e0); h = rise(0, 2.3, 1.1) + rise(3.0, 2.0, .9) + rise(6.5, 3.2, 1.2) + rise(12, 2.6, 1.0) + rise(19, 3.6, 1.3) + rise(28, 3, 2); return np.where(y > -6, h * step(-6, 4, y), 0) + fbm(x * .5, y * .5, 63, 5) * .22 * step(10, 13, d) + np.clip(e, 0, 60) * .05 - .06 - 13 * step(9.6, 9.2, d)
    P.ground(P.rock('崖', '#5f4436', '#b9957a', 2.2, 2.4, '#c8a684', .70, .25), land, cam['eye'], 9, 700, 34, 900, 1100)
    rocks = P.stones([P.rock('石1', '#7a4d36', '#c4906a', .5), P.rock('石2', '#5f3f30', '#a67757', .5)], 9, 5); z = lambda x, y: float(land(np.array(x), np.array(y))); P.strew(rocks, [(x, y, z(x, y) - .05, .05 + .55 * q.random() ** 4, q.uniform(0, 6), q.normal() * .3, q.normal() * .3) for x, y in [(q.uniform(-24, 24), q.uniform(9.5, 34)) for _ in range(2400)] + [(q.uniform(-13, 13), q.uniform(-14, -8)) for _ in range(500)]]); dry = P.bush([P.leaf('丛1', '#7d7440', '#a08a52'), P.leaf('丛2', '#5f6233', '#827a44')], 5, 3, 700, .05); P.strew(dry, [(x, y, z(x, y), q.uniform(.10, .38), q.uniform(0, 6)) for x, y in [(q.uniform(-22, 22), q.uniform(10, 30)) for _ in range(340)] + [(q.uniform(-13, 13), q.uniform(-14, -8.6)) for _ in range(60)]])
    # 坑边和厂区添的零碎：电线、油桶、货箱、管线
    f = M(); fittings(f, c.last, r, ('wall', 'pil', 'iron', 'iron2', 'iron3', 'ironp', 'cwall', 'cwall2', 'cap', 'cpil', 'r1', 'r2', 'r3', 'r4', 'r5', 'r6', 'r7', 'tz', 'tz2', 'tz3', 'tz4', 'tztop', 'h1', 'h2', 'h3', 'hull', 'hull2', 'deck', 'deck2', 'hot', 'hot2', 'shell', 'shell2'), (0, -.8, .5)); place(f, P.city_mats({k: v for k, v in c.MAT.items() if k in f.d}, .35, SOIL, .45), 0, 0, 0, math.radians(14), 10, 10, 30)
    m = M(); [drum(m, r.choice(('red', 'sheet', 'sheet2')), *to(x, y, c.gz(x, y) + .003), .12, .34) for x, y in [(r.uniform(-.2, .5), r.uniform(.52, .60)) for _ in range(14)] + [(r.uniform(-.62, -.40), r.uniform(-.62, -.52)) for _ in range(6)]]; [crate(m, r.choice(('sheet', 'red', 'sheet2', 'sheet3')), *to(x, y, c.gz(x, y)), .7, .36, .34, r.uniform(-.4, .4)) for x, y in ((-.42, -.60), (-.36, -.63), (.44, -.52), (.50, -.60), (.30, -.66))]; place(m, trims(.45, SOIL)); return cam


def hut(m, r, x, y, w, d, floors, z=0., wall=('sheet3', 'sheet', 'sheet2'), lean=0.):
    """一栋铁皮棚屋：角钢骨架，波纹铁皮一张张钉上去，走廊、铁梯、雨棚、破了的窗，顶上压着轮胎和石头"""
    H = 0
    for i, h in enumerate(floors):
        X0, X1, z0 = x - w / 2, x + w / 2, z + H; m.box('black', x, y + d / 2, z0, w * .97, d * .94, h * .98); a = X0
        while a < X1 - .05:
            s = min(r.uniform(.42, .85), X1 - a); s = X1 - a if X1 - a - s < .3 else s; t = r.random(); k = r.choice(wall)
            if t < .22 and i == 0: m.box('hole', a + s / 2, y + .02, z0, s * .8, .04, h * .82); [P.corrugated(m, 'pole2', (a + .06, y - .03, z0 + h * .80 - j * .09), (1, 0, 0), (0, 0, 1), s * .84, .085, .30, .006) for j in range(r.randint(2, 8))]
            elif t < .50:
                P.corrugated(m, k, (a, y - .02, z0 + .02), (1, 0, 0), (0, 0, 1), s * .99, h * .40, .10, .016); P.corrugated(m, r.choice(wall), (a, y - .03, z0 + h * .76), (1, 0, 0), (0, 0, 1), s * .99, h * .22, .10, .016); m.box('hole', a + s / 2, y + .0, z0 + h * .42, s * .86, .02, h * .33); [bar(m, 'pole', (a + s * f, y - .03, z0 + h * .42), (a + s * f, y - .03, z0 + h * .75), .025) for f in (.08, .5, .92)]; [bar(m, 'pole', (a + s * .06, y - .03, z0 + h * f), (a + s * .94, y - .03, z0 + h * f), .025) for f in (.42, .585, .75)]
                for f in (.29, .71):
                    if r.random() < .5: m.box(r.choice(('glass', 'glass', 'white')), a + s * f, y - .015, z0 + h * r.choice((.43, .595)), s * .36, .008, h * .15)
                if r.random() < .4: m.box('sheet2', a + s * .5, y - .16, z0 + h * .775, s * .95, .30, .015)
            else: P.corrugated(m, k, (a, y - .02, z0 + .02), (1, 0, 0), (0, 0, 1), s * .995, h * .94, .10, .018, r.choice((0, 0, 1)), r)
            if r.random() < .25: m.box(r.choice(('sheet2', 'red', 'white')), a + s * .5, y - .055, z0 + h * r.uniform(.1, .5), s * .5, .012, h * r.uniform(.2, .35), 0)
            a += s
        for e in (0, 1): P.corrugated(m, r.choice(wall), (X0 if e == 0 else X1, y, z0 + .02), (0, 1, 0), (0, 0, 1), d, h * .95, .10, .018)
        n = max(2, round(w / .85)); [P.angle_iron(m, 'pole', (X0 + w * j / n, y - .05, z0), (X0 + w * j / n, y - .05, z0 + h), .055) for j in range(n + 1)]; [P.angle_iron(m, 'pole', (X0, y - .05, Z), (X1, y - .05, Z), .055) for Z in (z0 + .03, z0 + h - .03)]; H += h
        if i < len(floors) - 1 or len(floors) == 1:
            o = .46; q = z0 + (h if i < len(floors) - 1 else h * .72)
            if i < len(floors) - 1:
                [m.box('plank', X0 + (j + .5) * w / 18, y - o / 2 - .04, q - .03, w / 18 * .92, o * r.uniform(.92, 1.06), .03) for j in range(18) if r.random() > .05]; bar(m, 'pole', (X0, y - o - .02, q - .04), (X1, y - o - .02, q - .04), .06); [bar(m, 'pole', (X0 + w * j / n, y - o, z0 if i == 0 else q - .5), (X0 + w * j / n, y - o, q + .42), .04) for j in range(n + 1)]; [bar(m, 'pole2', (X0, y - o, q + f), (X1, y - o, q + f), .022) for f in (.21, .42)]; [bar(m, 'pole2', (X0 + w * j / (n * 4), y - o, q), (X0 + w * j / (n * 4), y - o, q + .42), .012) for j in range(n * 4)]
        if r.random() < .8 or i == 0: a0 = X0 + r.uniform(.05, .3) * w; L = r.uniform(.45, .65) * w; P.corrugated(m, r.choice(wall), (a0, y - .85, z0 + h * .74), (1, 0, 0), (0, .80, .28), L, .86, .10, .016, 1, r); [bar(m, 'pole2', (a0 + L * f, y - .80, z0 + h * .75), (a0 + L * f, y - .04, z0 + h * .55), .024) for f in (.04, .5, .96)]
    top, a = z + H, x - w / 2 - .22
    while a < x + w / 2 + .1: s = r.uniform(.55, .95); u = r.uniform(-.03, .03); P.corrugated(m, r.choice(wall), (a, y - .30 + r.uniform(-.12, .05), top + .03 + u), (1, 0, 0), (0, 1, .16 + lean), s, d + .5, .12, .022, r.choice((0, 0, 1)), r); a += s * .93
    for _ in range(4): X, Y = x + r.uniform(-.4, .4) * w, y + r.uniform(.1, .8) * d; Z = top + .06 + (Y - y + .3) * (.16 + lean); v, f = P.limb([(X + .13 * math.cos(t), Y + .13 * math.sin(t), Z + .05) for t in np.linspace(0, 6.29, 14)], [.05] * 14, 8, 1, .03); m.add('hole', v, f)
    return top


def hongsha():
    """照 Avg_bg_46_g3 和 TO-6：“如今只剩它裹满沙土，孤立在荒野之中”。铁皮棚屋、兔子招牌、货箱、水罐、她喜欢的广播台，沙一直堆到窗下"""
    cam = dict(eye=(-.6, -21, 2.0), aim=(.1, 2, 2.5), fov=42); P.heaven('红砂镇', (236, 30), 4.8, (1, .82, .60), .85); r, q = random.Random(12), np.random.default_rng(12); SOIL = '#cf9a6a'; c = importlib.import_module('city_xiuzhazi'); piles = ((-5.6, .5, 2.4, .95), (-1.7, .9, 2.0, .78), (2.6, 2.6, 2.8, 1.0), (6.9, 1.1, 2.4, .95), (-9.8, 1.4, 2.8, 1.2), (4.5, .3, 1.5, .5), (-3.4, .1, 1.3, .42), (10, 3.2, 3.0, 1.4), (.6, -.4, 1.4, .35), (-7.8, -.6, 1.6, .4))
    def height(x, y):
        h = fbm(x * .10, y * .09, 3, 5) * .30
        for px, py, R, H in piles: e = np.hypot((x - px) / R, (y - py) / (R * .85)) + fbm(x * .5, y * .5, int(px * 7) + 90, 3) * .18; h = h + H * np.exp(-e ** 2 * 1.9) * (1 + .12 * fbm(x * 1.3, y * 1.3, 8, 3))
        rip = np.sin((y * 3.2 + x * .55 + fbm(x * .35, y * .35, 12, 4) * 5.5) * 2.6); fade = np.clip(1.25 - np.hypot(x + .6, y + 21) / 24, 0, 1); return h + rip * .016 * fade * step(-.3, .35, fbm(x * .22, y * .22, 13, 3)) + fbm(x * 1.6, y * 1.3, 14, 4) * .035
    def sand(t, col, h): red = (t.noise(3.4, 6, .55, (1, .42, 1), 31, .6)).ramp(-.15, .85); low = 1 - t.z.ramp(.10, .75); col = t.mix(col, '#9c4626', red * low * .75); rip = t.noise(.10, 3, .5, (.22, 1, 1), 33, .8); return col, h + rip * .55
    P.ground(P.soil('沙', '#94512f', '#c98a5a', '#e8bd8a', extra=sand), height, cam['eye'], 1.2, 1500, 36); at = lambda x, y: float(height(np.array(x), np.array(y)))
    m = M(); hut(m, r, -5.2, 1.0, 3.5, 2.6, (1.25, 1.15, 1.0)); hut(m, r, -1.4, 1.6, 3.0, 2.4, (1.3, 1.1), wall=('sheet2', 'sheet3', 'white')); hut(m, r, 6.3, 2.0, 3.7, 2.6, (1.35, .95), wall=('sheet', 'sheet3', 'red')); hut(m, r, -9.4, 2.6, 2.6, 2.2, (1.2,)); hut(m, r, 2.9, 5.4, 2.4, 1.8, (1.05,), wall=('red', 'sheet2'))
    m2 = M(); c.rabbit(m2, -.62, .052 - .02, .19, .165); c.board(m2, -.14, .150, .268, .20, .05, n=5); c.board(m2, .66, .19 - .02, .20, .17, .045, n=4); place(m2, {'sign': P.steel('招牌', '#d9a93a', .55, .34, .5, soil=SOIL, dust=.3), 'ink': P.steel('招牌黑', '#1d1c1e', .6, .25, .5, soil=SOIL), 'iron': P.steel('招牌架', '#4a4038', .6, .5, .5, soil=SOIL)}, size=10)
    [bar(m, 'pole', (x, 1.60, 2.42), (x, 1.60, 3.22), .05) for x in (-2.3, -1.4, -.5)]; [bar(m, 'pole', (x, 2.5, 2.60), (x, 1.62, 3.10), .035) for x in (-2.3, -1.4, -.5)]
    for X, Y, Z, w_, h_ in ((-1.4, 1.44, 2.68, 2.0, .5), (6.6, 1.64, 2.0, 1.7, .45)): [K.ball('灯泡', .028, (X - w_ / 2 + w_ * i / 13, Y - .06, Z + e), bpy.data.materials.get('灯泡') or K.paint('灯泡', '#ffe2a0', rough=.3, emit=1.4), sub=2) for i in range(14) for e in (-.04, h_ + .04)]
    # 广播台
    tower(m, 'pole', 2.6, 4.2, 7.2, .60, .16, 11, .055, plate='pole2'); [m.box('plank', 2.6, 4.2, z, w, w, .05) for z, w in ((2.5, 1.35), (4.9, 1.05))]; [[bar(m, 'pole2', (2.6 + a * w, 4.2 + b * w, z + f), (2.6 + e * w, 4.2 + g * w, z + f), .025) for a, b, e, g in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)) for f in (.2, .4)] for z, w in ((2.55, .66), (4.95, .51))]
    for z, dx in ((6.15, -.36), (5.35, .40), (6.55, .28)):                                                                # 三只喇叭，口朝镜头
        d = np.array((dx * .9, -1, -.10)); d = d / np.linalg.norm(d); o = np.array((2.6 + dx, 3.9, z)); v, f = P.limb([o, o + d * .16, o + d * .34, o + d * .46], [.06, .10, .24, .33], 26, 1, 0); m.add('white', v, f); v, f = P.limb([o + d * .45, o + d * .20, o + d * .1], [.31, .10, .05], 26, 1, 0); m.add('black', v, f); bar(m, 'pole2', (2.6, 4.2, z - .02), tuple(o), .035)
    bar(m, 'pole2', (2.6, 4.2, 7.1), (2.6, 4.2, 8.5), .035); [bar(m, 'pole2', (2.6 - e, 4.2, z), (2.6 + e, 4.2, z), .018) for z, e in ((7.6, .32), (7.85, .25), (8.1, .18))]; m.box('red', 2.6, 4.2, 7.1, .34, .34, .22); [bar(m, 'pole2', (2.48 + e * .24, 3.62, .2), (2.55 + e * .18, 4.0, 7.0), .02) for e in (0, 1)]; [bar(m, 'pole2', (2.48, 3.62 + .054 * z, z), (2.72, 3.62 + .054 * z, z), .014) for z in np.arange(.4, 7, .2)]
    [place_wire(a, b, s) for a, b, s in (((2.6, 4.2, 7.0), (-5.2, 1.6, 3.7), .55), ((2.6, 4.2, 6.8), (6.3, 2.4, 2.7), .35), ((2.6, 4.2, 7.0), (11, 1, .4), .05), ((2.6, 4.2, 7.0), (-.6, -.6, .3), .05), ((-3.6, 1.0, 3.3), (-2.8, 1.5, 2.5), .16), ((-.1, 1.5, 2.45), (4.6, 1.9, 2.4), .42), ((-6.9, 1.2, 3.3), (-10.5, 2.4, 1.4), .3))]
    # 散落的东西，半埋着
    [drum(m, k, x, y, at(x, y) - s, .23, .66) for k, x, y, s in (('red', -3.5, -.1, .1), ('sheet', -3.05, .1, .08), ('red', -3.25, -.45, .16), ('sheet2', 4.3, .5, .1), ('red', 4.75, .3, .2))]; [drum(m, k, x, y, at(x, y) - .12, .23, .66, a) for k, x, y, a in (('sheet2', .35, -1.0, .3), ('red', 8.8, -.6, 1.2))]; crate(m, 'sheet2', .95, .1, at(.95, .1) - .12, .9, .7, .62, .2); crate(m, 'sheet3', 1.9, .5, at(1.9, .5) - .2, .8, .6, .55, -.3); crate(m, 'red', 4.9, -.35, at(4.9, -.35) - .22, .8, .5, .45, .4); m.box('sheet', -8.2, -1.6, at(-8.2, -1.6) - .1, 1.3, .8, .05, .4); [m.box('plank', q.uniform(-7, 8), -1.5 + q.normal() * .6, at(0, -1.5) + .02, q.uniform(.5, 1.4), .12, .03, q.uniform(0, 3)) for _ in range(16)]
    for X, Y, Z in ((-8.0, 3.0, 2.0), (8.6, 3.6, 1.6)): ring_ = [(0.001, .92), (.46, .62), (.50, .60), (.50, .0), (.001, 0)]; [m.add('white', [(X + R * math.cos(i * math.tau / 26), Y + R * math.sin(i * math.tau / 26), Z + h * 1.2) for R, h in ring_[::-1] for i in range(26)], [(j * 26 + i, j * 26 + (i + 1) % 26, j * 26 + 26 + (i + 1) % 26, j * 26 + 26 + i) for j in range(4) for i in range(26)])]; [P.disc(m, 'pole2', (X, Y, Z + h), (0, 0, 1), .49, .525, .04) for h in (.12, .4, .66)]; [bar(m, 'pole', (X + a * .4, Y + b * .4, 0), (X + a * .36, Y + b * .36, Z), .06) for a in (-1, 1) for b in (-1, 1)]; [bar(m, 'pole', (X - a * .4, Y - .4, .2), (X + a * .4, Y - .4, Z - .2), .035) for a in (-1, 1)]
    place(m, {**trims(.55, SOIL), 'hole': K.paint('暗', '#141214', rough=1), 'glass': K.paint('玻璃', '#6f8a93', rough=.12, spec=.8), 'plank': P.timber('木板', '#8d7257', .5, .5)})
    dry = P.grass([P.leaf('草1', '#c9a661', '#a08848'), P.leaf('草2', '#8f8a4c', '#676b36')], 8, 3, 44, .26, 1., .011); green = P.bush([P.leaf('丛1', '#7c7440', '#a48f55'), P.leaf('丛2', '#8d6b45', '#b08a5c')], 5, 3, 900, .036); rocks = P.stones([P.rock('石1', '#7c4a33', '#c98d63', .4), P.rock('石2', '#5e4337', '#a67a5c', .4)], 8, 5); spot = lambda lo, hi, k: (lambda y: (q.uniform(-.44, .46) * (y + 21) - .6, y))(lo + (hi - lo) * q.random() ** k)
    P.strew(dry, [(x, y, at(x, y) - .02, q.uniform(.12, .42), q.uniform(0, 6), q.normal() * .12, q.normal() * .12) for x, y in [spot(-18.5, 6, 1.4) for _ in range(900)] if fbm(np.array([x * .4]), np.array([y * .4]), 77, 3)[0] > .02]); P.strew(green, [(x, y, at(x, y) - .02, q.uniform(.10, .36), q.uniform(0, 6)) for x, y in [spot(-17, 12, 1.) for _ in range(110)]]); P.strew(rocks, [(x, y, at(x, y) - s * .3, s, q.uniform(0, 6), q.normal() * .3, q.normal() * .3) for x, y, s in [(*spot(-19, 6, 1.6), .012 + .16 * q.random() ** 4) for _ in range(1800)]])
    hill = P.rock('远山', '#7d5f58', '#bb957e', 30, .8, '#dcb794', .5); mesa = lambda X, c: np.where(np.abs(fbm(X * .006, X * 0, 71, 3)) > .22, 1, .16) * 17 * (1 + .05 * fbm(X * .05, X * 0, 72, 4)); P.ridge(hill, 380, 460, 20, 41, -2, shape=mesa); P.ridge(hill, 700, 860, 44, 45, -4); return cam


def south():
    """南境：天空之镜。照 Avg_bg_76_g12：黄昏的积雨云映在一整面薄水里，斜插的结晶、裂开的冰、远处一道断崖，水里开着几朵小白花"""
    cam = dict(eye=(0, -4, 2.3), aim=(1.2, 40, 2.1), fov=46); P.heaven('南境', (300, 14), 2.0, (1, .72, .46), 1.25, .03); r, q = random.Random(4), np.random.default_rng(4)
    t = P.T('水镜'); wide, wave, tiny = t.noise(16, 5, .55, (.35, 1, 1), 1, .5), t.noise(1.6, 5, .55, (.30, 1, 1), 2), t.noise(.22, 4, .55, (.35, 1, 1), 3); crack = 1 - t.cells(5.5, (.55, 1, 1), 3).ramp(.0, .012); plate = t.cells(5.5, (.55, 1, 1), 3, 'F1'); frost = (wide * .6 + t.noise(2.4, 7, .65, (.6, 1, 1), 5) * .5).ramp(.22, .95); c = t.mix('#2c4058', '#8fa4b6', frost * .75); c = t.mix(c, '#dfe9ee', crack * frost * .8); water = t.finish(c, (.025 + frost * .22).clip(), t.bump(wave * .30 + tiny * .06 + crack * .5 * frost, .012, .50), spec=.95, IOR=1.6); o = K.mesh('水', [(-4000, -20, 0), (4000, -20, 0), (4000, 7000, 0), (-4000, 7000, 0)], [(0, 1, 2, 3)], water); o.pass_index = 2
    def ice(name, a, b, clear=.35): t = P.T(name); big, fine = t.noise(1.2, 7, .6, seed=1, warp=.6), t.noise(.14, 6, .62, seed=2); vein = (1 - t.cells(1.6, (1, 1, .22), 4).ramp(.0, .03)) * big.ramp(-.1, .7); e, bent = t.edge(.05); c = t.mix(a, b, (big * .4 + fine * .22 + .5 + e * .5).clip()); c = t.mix(c, '#f7fbfb', (vein * .45 + e * .8 + (fine * .5 + big * .5).ramp(.35, 1.2) * .5).clip()); c = t.mix(c, '#24384a', t.hollow(.8).ramp(.2, .9) * .55); return t.finish(c, (.16 + fine * .10 + vein * .3).clip(), t.bump(big * .5 + fine * .3 + vein * .4, .06, .7, bent), spec=.7, Transmission_Weight=clear, Subsurface_Weight=.25, Subsurface_Radius=(.5, .7, .8))
    clear, pale, deep = ice('晶', '#a9ccdc', '#f2fafa', .72), ice('冰', '#b9ced8', '#f7faf8', .25), ice('晶暗', '#7fa6bb', '#d3e6ec', .66)
    def shard(x, y, L, R, lean, a, mat, n=7):
        """一根结晶：不规则的棱柱，一头斜着削尖，身上有生长的台阶"""
        d = np.array((math.sin(lean) * math.cos(a), math.sin(lean) * math.sin(a), math.cos(lean))); u = np.cross(d, (.3, 1, .2)); u /= np.linalg.norm(u); w = np.cross(d, u); A = np.sort((np.arange(n) + q.uniform(-.3, .3, n)) / n * math.tau); K_ = q.uniform(.72, 1.15, n); V = []; rows = [(-.6, 1.02), (L * .22, 1.), (L * .225, .93), (L * .50, .88), (L * .505, .80), (L * .74, .74)]
        for h, k in rows: V += [tuple(np.array((x, y, 0)) + d * h + (u * math.cos(b) + w * math.sin(b)) * R * k * s) for b, s in zip(A, K_)]
        tip = np.array((x, y, 0)) + d * L + (u * q.uniform(-.4, .4) + w * q.uniform(-.4, .4)) * R; V.append(tuple(tip)); m_ = len(rows); P.obj('晶', V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m_ - 1) for i in range(n)] + [((m_ - 1) * n + i, (m_ - 1) * n + (i + 1) % n, m_ * n) for i in range(n)], mat, 12)
    for cx, cy, big, wide_, seed in ((9.2, 30, 8.6, 1.0, 1), (-9.2, 50, 6.4, .9, 2), (22, 68, 9, 1.3, 3)):
        for L, R, lean, a in ((1, 1, .06, 2.4), (.92, .8, .62, .1), (.80, .85, .98, -.2), (.62, .5, .30, 1.0), (.52, .55, .75, 3.3), (.40, .42, 1.1, 2.7), (.34, .38, .5, -1.4), (.26, .3, 1.0, -2.2), (.22, .28, .9, .9)): shard(cx + math.cos(a) * wide_ * .8 * lean, cy + math.sin(a) * wide_ * .8, big * L * q.uniform(.92, 1.08), wide_ * R, lean * q.uniform(.9, 1.1), a + q.normal() * .15, clear if q.random() < .65 else deep)
    chips = P.stones([pale, clear, deep], 9, 6, .5, 3); P.strew(chips, [(cx + q.normal() * w_, cy + q.normal() * w_ * .8, -.04, .06 + .5 * q.random() ** 3, q.uniform(0, 6), q.normal() * .4, q.normal() * .4) for cx, cy, w_, n in ((9.2, 30, 2.4, 120), (-9.2, 50, 2.4, 90), (-6.6, 12.6, 1.3, 60), (4.6, 9.6, .9, 40)) for _ in range(n)])
    P.strew(chips, [(-7.6, 13, -.25, (1.7, 1.3, 1.25), .5, .1, .1), (4.9, 9.8, -.16, (1.25, .8, .72), 2.2, -.15, .1), (-3.2, 21, -.12, (1.15, .8, .6), 1.0), (10.8, 17, -.2, (1.8, 1.1, .9), 3.0, .1, 0), (.8, 33, -.1, (1.3, .8, .7), 4.0), (-13, 27, -.1, (1.7, 1, .8), 2.0), (15, 44, -.2, (2.6, 1.4, 1.2), 5)])
    for _ in range(54):                                                                                   # 薄薄的浮冰片
        y = 6.5 + 60 * q.random() ** 1.4; x = q.uniform(-.5, .5) * (y + 6); R = q.uniform(.25, .9) * (1 + y / 40); n = q.integers(5, 9); a = np.sort(q.uniform(0, 6.28, n)); p = [(x + R * math.cos(b) * q.uniform(.7, 1.1), y + R * math.sin(b) * q.uniform(.5, .8)) for b in a]; f = M(); f.prism('冰', p, .0, .018); place(f, {'冰': pale})
    cliff = P.rock('断崖', '#2f3a48', '#8a8d92', 5, 1.2, '#b7a99a', .4); n = 520; X, F = np.meshgrid(np.linspace(-105, 24, n), np.linspace(0, 1, 60), indexing='ij'); top = 11.5 * np.clip((26 - X) / 105, .02, 1) ** .72 * (1 + .16 * fbm(X * .07, X * 0, 51, 5)) * (1 - .32 * step(.30, .36, fbm(X * .05 + 9, X * 0, 52, 2))); prof = np.interp(F, (0, .30, .42, .72, .80, 1), (0, .46, .52, .93, .985, 1.02)); Y = 90 + (X + 62) * .95 + np.interp(F, (0, .30, .42, .72, .80, 1), (0, 1.0, 3.2, 4.4, 7, 40)) + fbm(X * .10, F * 2, 53, 6) * 5 + (1 - np.abs(fbm(X * .32, F * 1.2, 54, 4))) * 2.4; i = np.arange((n - 1) * 60).reshape(-1, 60)[:, :-1].ravel(); P.obj('崖', np.stack([X, Y, prof * top - .4], -1).reshape(-1, 3), np.stack([i, i + 60, i + 61, i + 1], 1), cliff, 40, 11); P.strew(P.stones([cliff], 6, 9, .9, 3), [(x, 90 + (x + 62) * .95 + q.uniform(-3, 1), -.2, .3 + 1.8 * q.random() ** 3, q.uniform(0, 6)) for x in q.uniform(-85, 22, 130)])
    stem, petal, heart = P.leaf('茎', '#5f6f45', '#7d8a5a'), P.leaf('瓣', '#fbf7ef', '#fff6e6'), P.leaf('蕊', '#e8c063', '#e8c063')
    for x, y, h in ((1.55, 4.6, .46), (1.72, 4.7, .34), (-1.9, 5.6, .42), (3.4, 6.2, .40), (-2.05, 5.7, .30), (-.5, 8.6, .4)):                    # 水里的小白花
        b = np.array((x, y, 0.)); c_ = curve([b, b + (.02, 0, h * .5), b + (q.normal() * .06, -.02, h)], 6); P.obj('茎', *P.limb(c_, [.006] * len(c_), 6, 1, 0), stem); e = np.array(c_[-1]); V, G_ = [], []
        for i in range(6): a = i * math.tau / 6; d = np.array((math.cos(a), math.sin(a) * .8, .55)); s_ = np.array((-math.sin(a), math.cos(a), 0)); k = len(V); V += [tuple(e), tuple(e + d * .035 + s_ * .016), tuple(e + d * .066), tuple(e + d * .035 - s_ * .016)]; G_.append((k, k + 1, k + 2, k + 3))
        P.obj('花', V, G_, petal); K.ball('蕊', .010, tuple(e + (0, 0, .012)), heart, sub=2); [P.obj('叶', *P.cards(np.array([b + (0, 0, .05)]) + q.normal(size=(5, 3)) * (.03, .03, .02), q, .06), stem) for _ in (0,)]
    far = P.rock('远石', '#4a5262', '#7d8390', 8); P.ridge(far, 1500, 1700, 46, 61, -4, x0=700)
    return cam


SHOTS = {'公路': highway, '大铁屯': tietun, '大涌泉镇': dayongquan, '太阳谷': taiyanggu, '红砂镇': hongsha, '南境': south}
if __name__ == '__main__': cam = SHOTS[name](); P.shoot(target, cam, W, SAMPLES)
