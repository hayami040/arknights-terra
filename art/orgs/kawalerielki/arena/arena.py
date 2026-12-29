"""大骑士领的赛馆，成品模型。用法：blender -b --factory-startup -P arena.py -- 哪种窗口(wide|tall) 哪一遍 输出 放大几倍 采样 [裁剪 x0,y0,x1,y1（设计稿像素）]
遍：on 亮场  on2 亮场换一套站姿  off 暗场  white 看台打白光（追光照到谁，就从这张里取）  mask 屏和灯带、吊屏的屏、观众各在哪
    seed 每个观众一个随机数  place 每个像素在场馆里的哪儿  flag 旗从上到下 0 到 1  jumbo 吊屏近景（带透明）
照 references 的 arena_1（波浪白檐、桁架、倒锥吊屏）、23_G01（主席台、骑士像、灯带字）、23_G08（环形大屏、方块广告、路桩）、arena_2（夜场）。先跑 tex.py 和 people.py。"""
import bpy, sys, math, pathlib
bpy.ops.wm.read_factory_settings(use_empty=True); HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import numpy as np
from kit import *  # noqa: E402,F403
argv = sys.argv[sys.argv.index('--') + 1:]; VIEW, PASS, OUT, ZOOM, SPP = argv[0], argv[1], argv[2], float(argv[3]), int(argv[4]); CROP = [float(v) for v in argv[5].split(',')] if len(argv) > 5 else None
ROOT = HERE.parents[3]; TEX = ROOT / 'out/orgs/kawalerielki/arena/tex'; rng = np.random.default_rng(7); S = bpy.context.scene
# 两种窗口两台机位。F 是焦距（设计稿像素）；FRAME 是渲多大一块（设计稿坐标的左、上、右、下），比设计稿大一圈，窗口再宽再高也有画面
SHOTS = dict(wide=dict(cam=(0, -61, 24.9), aim=(0, 6, 11.4), f=772.1, size=(1440, 900), frame=(-130, -195, 1570, 1095)), tall=dict(cam=(0, -45, 28.5), aim=(0, 6, 15.5), f=560, size=(820, 1180), middle=440, frame=(-251, -190, 1071, 1370)))
import os
if os.environ.get('TRY'): SHOTS[VIEW].update(eval(os.environ['TRY']))
SHOT = SHOTS[VIEW]; CAM, AIM, F = V3(*SHOT['cam']), V3(*SHOT['aim']), SHOT['f']; MID = SHOT.get('middle', SHOT['size'][1] / 2)          # MID：镜头正对着的那一点在设计稿上多高（移轴，竖线不会倒）
LED = ('场边灯带', '上层灯带', '檐下灯带', '方块', '屏nearl', '屏union', '屏armorless', '屏pinus'); JLED = ('主屏', '小屏', '箍带', '下带')
import kit
DIM = {**{n: (0, .13) for n in LED[:4]}, **{n: (0, .22) for n in LED[4:]}, **{n: (0, .9) for n in JLED}, '灯条': (.25, .15), '檐口灯光': (.30, .10), '灯面': (.012, 0), '边灯': (.35, .3), '包厢光': (.55, .5), '台阶灯': (1, 1), '青灯': (.8, .8), '口光': (.6, .6), '角灯光': (.7, .7)}
SPOTS = {'泛光': 0, '追光': 0, '染色': .055, '远台': .05, '主席台灯': .05, '碑灯': .22, '像灯': .14, '旗灯': .05, '台沿光': .22, '台沿侧光': .25, '墙洗光': .14}
if PASS in ('on', 'on2'): kit.LIT = lambda n: (0, 1) if n in LED + JLED else (1, 1)          # 屏和灯带的画面留给网页画，这里只要它们照出来的光
elif PASS in ('off', 'jumbo'): kit.LIT = lambda n: DIM.get(n, (.3, .3)); kit.BULB = lambda n: SPOTS.get(n, 1)
else: kit.LIT = lambda n: (0, 0); kit.BULB = lambda n: 1 if n == '白光' else 0

steel = Mat('钢'); steel.put(base=(.34, .36, .39), metal=.85, rough=steel.ramp(steel.noise(3., 5), .3, .7, .28, .50)); steel = steel.m
iron = solid('黑铁', (.035, .038, .043), .42, .7); black = solid('黑', (.010, .011, .013), .55); stand = concrete('看台混凝土', .20); light_con = concrete('主席台混凝土', .40, calm=.32); pale = concrete('白檐', .66, tint=(1., 1., .99), calm=.3); rubber = solid('胶', (.02, .021, .023), .8)
white = glow('灯条', 3.2, 9, (.78, .92, 1)); warm = glow('台阶灯', 1.5, 5, (1, .70, .36), quiet=True); cyan = glow('青灯', 3., 12, (.18, .86, 1), quiet=True); lampface = glow('灯面', 26., 40, (.80, .93, 1), quiet=True)
rib_lo = glow('场边灯带', 1.35, 3.4, image=TEX / 'ribbon.png'); rib_up = glow('上层灯带', 1.25, 3., image=TEX / 'ribbon.png'); rib_top = glow('檐下灯带', 1.35, 3., image=TEX / 'ribbon.png'); blocks = glow('方块', .9, 2.2, image=TEX / 'blocks.png')

# ══ 场地 ══
Z = np.load(TEX / 'field_h.npy'); gh, gw = Z.shape; X, Y = np.meshgrid(np.linspace(-A, A, gw), np.linspace(-B, B, gh)); v = np.stack([X, Y, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(gh - 1), np.arange(gw - 1), indexing='ij'); q0 = (i * gw + j).ravel()
sand = Mat('沙'); u = sand.new('UVMap').outputs[0]; col = sand.tex(TEX / 'field_c.png', at=u, ext='EXTEND'); hgt = sand.tex(TEX / 'field_h.png', raw=True, at=u, ext='EXTEND'); rgh = sand.tex(TEX / 'field_r.png', raw=True, at=u, ext='EXTEND'); fine = sand.noise(9., 8, rough=.7)
sand.put(base=col, rough=rgh, normal=sand.bump(hgt, .5, .85, n=sand.bump(fine, .012, .35)), spec=.5)
gm = sand.n.new('ShaderNodeMapping'); gm.vector_type = 'TEXTURE'; gm.inputs['Location'].default_value = (-12.6, -20.5, 0); gm.inputs['Scale'].default_value = (25.2, 29.0, 1); sand.l.new(sand.obj(), gm.inputs[0]); gobo = sand.tex(TEX / 'gobo.png', raw=True, ext='CLIP', at=gm.outputs[0]); sand.put(emit=sand.mix(gobo, (0, 0, 0), sand.mix(.35, col, (.42, .46, .50))), power=dict(on=1.15, on2=1.15, off=.10, jumbo=.10).get(PASS, 0))          # 投下来的马头盔：把那块沙照亮
mesh('沙地', v, np.c_[q0, q0 + 1, q0 + gw + 1, q0 + gw], sand.m, uv=np.stack([(X + A) / (2 * A), 1 - (Y + B) / (2 * B)], -1).reshape(-1, 2), smooth=True)
# 走道：架高的钢格板，两边栏杆、边灯，路口立着带青光的桩子
grate = Mat('格板'); w1 = grate.n.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value = 5.5; grate.l.new(grate.obj(), w1.inputs['Vector']); grate.put(base=(.17, .18, .20), metal=.7, rough=grate.ramp(grate.noise(1.2, 5), .3, .7, .30, .58), normal=grate.bump(w1.outputs[0], .03, .6)); grate = grate.m
WX, WW = 14.6, 2.3; decks = [[[s * WX, 0, .26], [WW, 2 * B + 1, .16]] for s in (-1, 1)] + [[[s * (A + WX) / 2, 0, .26], [A - WX, WW, .16]] for s in (-1, 1)]; boxes('走道', [d[0] for d in decks], [d[1] for d in decks], grate); boxes('走道边梁', [[s * WX + t * WW / 2, 0, .20] for s in (-1, 1) for t in (-1, 1)], [[.14, 2 * B + 1, .42]], iron); boxes('走道边梁2', [[s * (A + WX + 1.2) / 2, t * WW / 2, .20] for s in (-1, 1) for t in (-1, 1)], [[A - WX - 1.2, .14, .42]], iron)
runs = [([s * WX + t * (WW / 2 - .1), -B, 0], [s * WX + t * (WW / 2 - .1), B, 0]) for s in (-1, 1) for t in (-1, 1)] + [([s * (WX + 1.2), t * (WW / 2 - .1), 0], [s * A, t * (WW / 2 - .1), 0]) for s in (-1, 1) for t in (-1, 1)]; ra, rb, pa, ea, eb = [], [], [], [], []
for a, b in runs:
    a, b = V3(*a), V3(*b); n = int(np.linalg.norm(b - a) / 1.55); pa += [a + (b - a) * k / n + V3(0, 0, .3) for k in range(n + 1)]
    for z, r in ((1.32, 0), (.98, 0), (.66, 0)): ra.append(a + V3(0, 0, z)); rb.append(b + V3(0, 0, z))
    side = V3(math.copysign(.18, a[0] - math.copysign(WX, a[0])), 0, 0) if abs(b[1] - a[1]) > 1 else V3(0, math.copysign(.18, a[1]), 0); ea.append(a + side + V3(0, 0, .40)); eb.append(b + side + V3(0, 0, .40))
rods('栏杆', ra, rb, .032, steel); rods('栏杆柱', pa, np.array(pa) + V3(0, 0, 1.04), .034, steel); rods('走道边灯', ea, eb, .030, glow('边灯', 2.6, 8, (.62, .88, 1)))
bol = [[sx * WX + tx * 1.55, ty] for sx in (-1, 1) for tx in (-1, 1) for ty in (-1.6, 1.6) if not (abs(sx * WX + tx * 1.55) < WX)] + [[s * WX, t] for s in (-1, 1) for t in (-B + 1.2, B - 7)]
for k, (x, y) in enumerate(bol): lathe(f'桩{k}', (x, y, .2), [(.0, 0), (.48, 0), (.36, 1.15), (.30, 1.22), (0, 1.22)], iron, 8, False); lathe(f'桩光{k}', (x, y, .2), [(.445, .42), (.425, .60)], cyan, 8, False)
sweep('场边地', [(-1.4, .10), (2.3, .10)], concrete('场边', .13)); sweep('场边沿', [(-1.5, -.2), (-1.5, .16), (-1.36, .16)], iron)
# ══ 看台 ══
def tier(name, d0, z0, rows, deep, rise):
    p = [(d0, z0)]
    for k in range(rows): p += [(d0 + k * deep, z0 + (k + 1) * rise), (d0 + (k + 1) * deep, z0 + (k + 1) * rise)]
    sweep(name, p, stand); return [(d0 + (k + .52) * deep, z0 + (k + 1) * rise) for k in range(rows)]
L0, L1 = (3., 2.2, 20, .82, .40), (17.8, 14.2, 25, .80, .58); low, high = tier('下层', *L0), tier('上层', *L1)
sweep('场边墙', [(2.2, 0), (2.2, 2.95), (2.5, 2.95), (2.5, 2.4)], iron); sweep('场边灯带', [(2.12, .55), (2.12, 1.75)], rib_lo, uvs=64); sweep('场边方块', [(2.12, 1.86), (2.12, 2.50)], blocks, uvs=62); sweep('场边亮线', [(2.05, 2.62), (2.05, 2.76)], white)
sweep('下层后', [(19.4, 10.2), (19.42, 10.4)], stand); sweep('包厢', [(19.6, 10.4), (19.6, 12.3)], glow('包厢光', .55, 2.2, (1, .74, .44))); g, _ = around(19.5, 1.45); x, y = ring(g, 19.5); boxes('包厢框', np.c_[x, y, np.full(len(g), 11.3)], [[.14, .10, 2.]], iron, facing(g, 19.5)); g, _ = around(19.55, 5.8); x, y = ring(g, 19.55); k = rng.random(len(g)) < .45; boxes('包厢帘', np.c_[x, y, np.full(len(g), 11.3)][k], [[.05, 5.4, 1.9]], black, facing(g, 19.55)[k])
sweep('上层底', [(19.7, 12.3), (17.5, 12.2)], stand); sweep('上层前沿', [(17.45, 12.15), (17.45, 14.75), (17.75, 14.75), (17.75, 14.1)], iron); sweep('上层灯带', [(17.36, 12.45), (17.36, 13.95)], rib_up, uvs=84); sweep('上层亮线', [(17.34, 14.12), (17.34, 14.20)], white)
for nm, d, z in (('下', 2.35, 2.95), ('上', 17.6, 14.75)): g, _ = around(d, 1.6); x, y = ring(g, d); p = np.c_[x, y, np.full(len(g), z)]; rods(nm + '护栏柱', p, p + V3(0, 0, .75), .028, steel, 5); [rods(nm + f'护栏{h}', p + V3(0, 0, h), np.roll(p, -1, 0) + V3(0, 0, h), .024, steel, 5) for h in (.4, .75)]
# 过道、台阶灯、扶手；放射状的混凝土肋（arena_1 看台上最抢眼的那些斜墙）；出入口
fin_t, _ = around(11., 13.5); aisle_lo = fin_t; aisle_hi, _ = around(28., 13.5, .5); aisle_hi = aisle_hi[np.hypot(ring(aisle_hi, 24.)[0] - CAM[0], ring(aisle_hi, 24.)[1] - CAM[1]) > 17]; slope = lambda T, d: T[1] + (d - T[0]) / T[3] * T[4]
def rib(name, t, T, d0, d1, up, wide, m):
    c, s = [], []
    for a in t: p0, p1 = np.array(ring(a, d0)), np.array(ring(a, d1)); c.append((p0, p1, a))
    v, f = [], []
    for p0, p1, a in c:
        r = (p1 - p0) / np.linalg.norm(p1 - p0); n = V3(-r[1], r[0]) if False else np.array([-r[1], r[0]]); z0, z1 = slope(T, d0) + T[4], slope(T, d1) + T[4]; b = len(v)
        for sg in (-1, 1): v += [[*(p0 + n * sg * wide / 2), z0 - .6], [*(p1 + n * sg * wide / 2), z1 - .6], [*(p1 + n * sg * wide / 2), z1 + up], [*(p0 + n * sg * wide / 2), z0 + up]]
        f += [[b, b + 1, b + 2, b + 3], [b + 7, b + 6, b + 5, b + 4], [b + 3, b + 2, b + 6, b + 7], [b, b + 3, b + 7, b + 4]]
    mesh(name, v, f, m)
rib('肋', fin_t, L0, 3.1, 19.2, .62, .55, light_con)
q = np.array([[*ring(a + s, d), slope(L0, d) + .46] for a in fin_t for s in (-.028, .028) for d in np.arange(3.6, 19, 1.64)]); boxes('下阶灯', q, [[.10, .46, .05]], warm, [math.atan2(p[1], p[0]) for p in q])
q = np.array([[*ring(a, d), slope(L1, d) + .63] for a in aisle_hi for d in np.arange(18.6, 37.4, 1.6)]); boxes('上阶灯', q, [[.10, .95, .05]], warm, [math.atan2(p[1], p[0]) for p in q])
for s in (-1, 1): p0 = np.array([[*ring(a + s * .0115, 18.2), slope(L1, 18.2) + 1.45] for a in aisle_hi]); p1 = np.array([[*ring(a + s * .0115, 37.2), slope(L1, 37.2) + 1.45] for a in aisle_hi]); rods(f'扶手{s}', p0, p1, .03, steel, 5)
door = aisle_hi[::2]; door = door[np.hypot(ring(door, 24.6)[0] - CAM[0], ring(door, 24.6)[1] - CAM[1]) > 34]; dv = []
for a in door:
    f = float(facing(a, 24.)); n, r = V3(math.cos(f), math.sin(f), 0), V3(-math.sin(f), math.cos(f), 0); p = V3(*ring(a, 24.6), slope(L1, 23.6)); dv.append(p); 
    boxes('口墙', [p + r * 1.75, p - r * 1.75], [[3.4, .30, 2.9]], stand, f); boxes('口顶', [p + V3(0, 0, 1.45) - n * .1], [[3.6, 3.8, .26]], light_con, f); boxes('口里', [p + n * .2], [[.1, 3.2, 2.7]], glow('口光', .42, 2.5, (1, .80, .56)), f); boxes('口沿灯', [p + n * 1.72 + V3(0, 0, 1.40)], [[.05, 3.3, .07]], white, f)
# 上层后面：走廊、灯带、大屏后面的墙
sweep('廊', [(37.8, 28.7), (39.5, 28.7), (39.5, 31.)], black); g, _ = around(37.9, 4.4); x, y = ring(g, 37.9); boxes('廊柱', np.c_[x, y, np.full(len(g), 29.7)], [[.4, .4, 2.2]], stand, facing(g, 37.9))
sweep('檐下梁', [(37.6, 30.3), (37.6, 33.6), (38.6, 33.6)], iron); sweep('檐下亮线', [(37.5, 30.42), (37.5, 30.66)], white); sweep('檐下灯带', [(37.5, 31.0), (37.5, 33.2)], rib_top, uvs=104)
wall = Mat('墙板'); ww = wall.n.new('ShaderNodeTexWave'); wall.put(base=(.045, .048, .055), rough=.55, metal=.3, normal=wall.bump(wall.noise(2.5, 4), .02, .4)); sweep('后墙', [(38.4, 33.6), (38.4, 53)], wall.m); g, _ = around(38.2, 1.15); x, y = ring(g, 38.2); boxes('墙肋', np.c_[x, y, np.full(len(g), 43.)], [[.30, .16, 19]], iron, facing(g, 38.2))
# ══ 檐和桁架 ══
IN, EX, TOP = 13., 42., 48.; WV = lambda t, d: 2.6 * np.cos(4 * t) * np.interp(d, [IN, 26, EX], [.9, .5, .1])
sweep('檐', [(IN - .05, TOP - .55), (IN - .35, TOP - .1), (IN - .2, TOP + .55), (IN + .6, TOP + .95), (20, TOP + 2.3), (28, TOP + 3.6), (EX, TOP + 4.2)], pale, wave=WV, smooth=True); sweep('檐底', [(IN + .05, TOP - .6), (20, TOP + .1), (28, TOP + 1.1), (EX, TOP + 1.2)], pale, wave=WV, smooth=True); sweep('檐口灯', [(IN - .42, TOP - .30), (IN - .42, TOP - .02)], glow('檐口灯光', 3.0, 10, (.80, .93, 1)), wave=WV)
g, _ = around(24., 3.4); ra, rb = [], []
for a in g: d = np.linspace(IN + .4, 40, 9); x, y = ring(np.full(9, a), d); z = np.interp(d, [IN, 20, 28, EX], [TOP - .75, TOP - .05, TOP + .95, TOP + 1.05]) + WV(np.full(9, a), d); p = np.c_[x, y, z]; ra.append(p[:-1]); rb.append(p[1:])
rods('檐底肋', np.concatenate(ra), np.concatenate(rb), .13, light_con, 6)
g = np.linspace(0, 2 * PI, 145)[:-1]; x, y = ring(g, IN + 2.2); truss('环架', np.c_[x, y, TOP - 2.3 + WV(g, IN)], (0, 0, 1), 1.9, 1.9, steel, .085, True)
arch = lambda x, z, X, lift: z + lift * (1 - (x / X) ** 2)
for k, (y, z, lift) in enumerate(((-1.4, 43.6, 5.2), (9.4, 43.6, 5.2), (-25, 47.5, 7.5), (30, 47.5, 7.5), (21, 49., 8.))): xx = np.linspace(-A - 15, A + 15, 53); truss(f'横架{k}', np.c_[xx, np.full(53, y), arch(xx, z, A + 15, lift)], (0, 0, 1), 1.7, 2.0, steel, .10 if k < 2 else .08)
for k, xo in enumerate((-30, -15, 15, 30)): yy = np.linspace(-B - 12, B + 14, 41); truss(f'纵架{k}', np.c_[np.full(41, xo), yy, arch(yy, 49.6, B + 14, 7.)], (0, 0, 1), 1.4, 1.6, steel, .07)
# 灯：每组两排，一个个灯头，带灯罩和吊臂
hous = [(0, -.05), (.30, -.05), (.34, .12), (.25, .52), (.10, .62), (0, .62)]; n = 12; t = np.arange(n) / n * 2 * PI; HV = np.array([[r * math.cos(a), r * math.sin(a), z] for r, z in hous for a in t]); HF = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(hous) - 1) for j in range(n)]; DV = np.r_[[[0, 0, -.075]], np.c_[.27 * np.cos(t), .27 * np.sin(t), np.full(n, -.075)]]; DF = [[0, j + 1, (j + 1) % n + 1] for j in range(n)]; LP, LZ, BAR = [], [], []; FLOOD = np.radians([22, 40, 64.5, 78, 102, 115.5, 140, 158, 200, 222, 318, 340])
for a in FLOOD:
    x, y = ring(np.array(a), IN + 1.6); z = TOP - 2.7 + float(WV(a, IN)); f = float(facing(a, IN)); r = V3(-math.sin(f), math.cos(f), 0); c = V3(x, y, z); aim = V3(-x * .15, -y * .15, 0) - c; aim /= np.linalg.norm(aim)
    for u in range(-4, 5):
        for w_ in (0, 1): LP.append(c + r * u * .74 - V3(0, 0, w_ * .74)); LZ.append(-aim)
    for w_ in (0, 1): BAR.append((c + r * -3.4 - aim * .62 - V3(0, 0, w_ * .74), c + r * 3.4 - aim * .62 - V3(0, 0, w_ * .74)))
    for u in (-3, 0, 3): BAR.append((c + r * u - aim * .62 - V3(0, 0, .74), c + r * u - aim * .62 + V3(0, 0, .5)))
M = frame(LZ); stamp('灯罩', HV, HF, LP, M, iron, True); stamp('灯面', DV, DF, LP, M, lampface); rods('灯架', [b[0] for b in BAR], [b[1] for b in BAR], .05, steel)
# ══ 吊屏：圆盘顶、颈、黄框小屏、灯带箍、倒锥主屏、底盘 ══
JX, JY, JZ = 0., 4., 30.; C = V3(JX, JY, JZ); K0, K1, HH = 8.7, 7.5, 9.7
def octo(half, cut, z): h, c = half, half - cut; return [[h, -c, z], [h, c, z], [c, h, z], [-c, h, z], [-h, c, z], [-h, -c, z], [-c, -h, z], [c, -h, z]]
def shell(name, prof, m): v = [np.array(octo(h, c, z)) + C for h, c, z in prof]; k = len(v); f = [[i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j] for i in range(k - 1) for j in range(8)] + [[0, 1, 2, 3], [0, 3, 4, 7], [4, 5, 6, 7]]; return mesh(name, np.concatenate(v), f, m)
shell('吊屏芯', [(K1 - .25, 1.5, -HH / 2 - .3), (K0 - .25, 1.7, HH / 2 + .3), (K0 - .1, 1.7, HH / 2 + .5), (K0 - .1, 1.7, HH / 2 + 3.6), (6.2, 1.4, HH / 2 + 3.9), (6.2, 1.4, HH / 2 + 6.0)], iron); shell('吊屏箍下', [(K0 + .30, 1.8, HH / 2 + .35), (K0 + .42, 1.8, HH / 2 + .45), (K0 + .42, 1.8, HH / 2 + .75), (K0 + .1, 1.8, HH / 2 + .80)], steel); shell('吊屏箍上', [(K0 + .1, 1.8, HH / 2 + 3.10), (K0 + .42, 1.8, HH / 2 + 3.15), (K0 + .42, 1.8, HH / 2 + 3.42), (K0 + .1, 1.8, HH / 2 + 3.55)], steel); shell('吊屏底', [(5.8, 1.2, -HH / 2 - 1.55), (6.4, 1.3, -HH / 2 - 1.50), (K1 + .25, 1.5, -HH / 2 - .55), (K1 + .25, 1.5, -HH / 2 - .22), (K1 - .1, 1.5, -HH / 2 - .15)], iron)
lathe('圆盘', C, [(0, HH / 2 + 7.7), (5., HH / 2 + 7.5), (9.6, HH / 2 + 6.7), (10.9, HH / 2 + 6.15), (11.05, HH / 2 + 5.85), (10.6, HH / 2 + 5.6), (6.0, HH / 2 + 5.35), (0, HH / 2 + 5.3)], pale, 72); lathe('圆盘灯', C, [(11.08, HH / 2 + 5.80), (11.08, HH / 2 + 5.98)], white, 72); lathe('颈', C, [(1.1, HH / 2 + 7.4), (1.1, HH / 2 + 12)], steel, 24)
tilt = math.atan2(K0 - K1, HH); main = glow('主屏', 1.6, 4.4, image=TEX / 'city.png'); small = glow('小屏', .9, 2., image=TEX / 'small.png'); collar = glow('箍带', 1.45, 3.6, image=TEX / 'collar.png'); lower = glow('下带', 1.2, 2.6, image=TEX / 'ribbon.png')
def strip(name, half, cut, z, h, m, t2=0., own=False):
    """箍一圈的灯带：每个大面正好一枚徽加一行字，斜角接着走"""
    v, f, uv = [], [], []; a, b = octo(half - h * math.tan(t2), cut, z - h / 2), octo(half, cut, z + h / 2)
    for i in range(8): j = (i + 1) % 8; k = len(v); v += [a[i], a[j], b[j], b[i]]; f.append([k, k + 1, k + 2, k + 3]); big = i % 2 == 0; c, w = ((.5, .5) if big else (.004, .003)) if own else (1 / 6 - .004, .0905) if big else (1 / 6 + .1, .010); w0 = w * np.linalg.norm(np.array(a[j]) - a[i]) / np.linalg.norm(np.array(b[j]) - b[i]); uv += [[c - w0, 0], [c + w0, 0], [c + w, 1], [c - w, 1]]
    mesh(name, np.array(v) + C, f, m, uv=uv)
strip('箍带', K0 + .34, 1.8, HH / 2 + 1.95, 2.2, collar, own=True); strip('下带', K1 + .10, 1.5, -HH / 2 - .98, 1.05, lower, .30)
for k in range(4):
    a = -PI / 2 + k * PI / 2; n_ = V3(math.cos(a), math.sin(a), 0); r_ = V3(-n_[1], n_[0], 0); mid_ = (K0 + K1) / 2 - .10; plate(f'主屏{k}', C + n_ * (mid_ + .02), 2 * (K0 - 1.95), HH - .5, a, main, tilt, 2 * (K1 - 1.75)); plate(f'小屏{k}', C + n_ * 6.26 + V3(0, 0, HH / 2 + 4.92), 7.4, 1.75, a, small)
    E = [[(-1, 1), (1, 1)], [(-1, -1), (1, -1)], [(-1, -1), (-1, 1)], [(1, -1), (1, 1)]]; at = lambda s, t_: C + n_ * (mid_ + .06 + t_ * (K0 - K1) / 2) + r_ * s * ((K0 - 1.8 if t_ > 0 else K1 - 1.6)) + V3(0, 0, t_ * (HH / 2 - .1)); rods(f'屏框{k}', [at(*e[0]) for e in E], [at(*e[1]) for e in E], .13, steel, 4)
    # 近看才看得见的：边框上一颗颗螺栓、转角的加强板，斜角上两排散热片
    on = lambda s, t_: at(s, -1) * (1 - t_) / 2 + at(s, 1) * (1 + t_) / 2; bp = [on(s, t_) + n_ * .10 for s in (-1, 1) for t_ in np.linspace(-.94, .94, 15)] + [at(s, t_) + n_ * .10 for t_ in (-1, 1) for s in np.linspace(-.93, .93, 21)]; bt = np.arange(6) / 6 * 2 * PI; hv = np.r_[[[0, 0, .09]], np.c_[.062 * np.cos(bt), .062 * np.sin(bt), np.full(6, .09)], np.c_[.070 * np.cos(bt), .070 * np.sin(bt), np.zeros(6)]]; stamp(f'屏框栓{k}', hv, [[0, j + 1, (j + 1) % 6 + 1] for j in range(6)] + [[j + 1, j + 7, (j + 1) % 6 + 7] for j in range(6)] + [[j + 1, (j + 1) % 6 + 7, (j + 1) % 6 + 1] for j in range(6)], bp, np.repeat(frame([n_]), len(bp), 0), steel)
    for s in (-1, 1):
        for t_ in (-1, 1): p = at(s, t_); boxes(f'屏框角{k}', [p + r_ * s * .16 + V3(0, 0, t_ * .16) + n_ * .03], [[.12, .62, .62]], iron, a)
    ca = a + PI / 4; cn, cr = V3(math.cos(ca), math.sin(ca), 0), V3(-math.sin(ca), math.cos(ca), 0)
    for t_ in np.linspace(-.90, .90, 27): f_ = (t_ + 1) / 2; h_ = K1 + (K0 - K1) * f_; cut_ = 1.5 + .2 * f_; mid2 = cn * ((h_ - .25) * 1.4142 - cut_ * .7071); [boxes(f'吊屏散热{k}', [C + mid2 + cr * s * .62 + cn * .05 + V3(0, 0, t_ * HH / 2)], [[.12, .56, .13]], steel if False else iron, ca) for s in (-1, 1)]
    c2 = a + PI / 4; d_ = V3(math.cos(c2), math.sin(c2), 0); rods(f'角灯{k}', [C + d_ * (K1 * 1.414 - 1.02) + V3(0, 0, -HH / 2 + .3)], [C + d_ * (K0 * 1.414 - 1.18) + V3(0, 0, HH / 2 - .3)], .07, glow('角灯光', 2., 5, (.55, .86, 1)))
g = np.arange(12) / 12 * 2 * PI; boxes('底灯', np.c_[4.6 * np.cos(g) + JX, 4.6 * np.sin(g) + JY, np.full(12, JZ - HH / 2 - 1.57)], [[.6, .6, .05]], lampface); hang = [(sx * 7.2, sy) for sx in (-1, 1) for sy in (-1.4, 9.4)]; rods('吊索', [[x, JY + math.copysign(3.6, y - JY), JZ + HH / 2 + 6.6] for x, y in hang], [[x, y, arch(x, 43.6, A + 15, 5.2) - .6] for x, y in hang], .06, steel)
# 线阵音箱：一串弯着吊下来
for sx in (-1, 1):
    for y in (-1.4, 9.4):
        x = sx * 19.; z0 = arch(x, 43.6, A + 15, 5.2) - 1.; rods('音箱索', [[x - .5, y, z0 - 1.2], [x + .5, y, z0 - 1.2]], [[x - .5, y, z0], [x + .5, y, z0]], .035, steel); p = V3(x, y, z0 - 1.5); f = -PI / 2 if y < 4 else PI / 2; n_ = V3(math.cos(f), math.sin(f), 0); th = 0.
        for k in range(9): boxes('箱', [p], [[.85, 1.9, .50]], iron, f); boxes('网', [p + n_ * .43], [[.03, 1.7, .40]], rubber, f); th += .055; p = p + V3(0, 0, -.55) - n_ * math.sin(th) * .55
# ══ 四家的大屏和旗 ══
HOUSES = dict(nearl=155, union=120, armorless=60, pinus=25) if VIEW == 'wide' else dict(nearl=133.5, union=115, armorless=65, pinus=46.5)
def cloth(name, c, w, h, face, m, seed):
    """一面垂着的旗：上沿穿在杆里，越往下褶越深"""
    n_, r_ = V3(math.cos(face), math.sin(face), 0), V3(-math.sin(face), math.cos(face), 0); r = np.random.default_rng(seed); u, v_ = np.meshgrid(np.linspace(-.5, .5, 41), np.linspace(0, 1, 61)); p1, p2, p3 = r.uniform(0, 6.28, 3); f = (.20 * np.sin(u * 7.5 + v_ * 1.3 + p1) + .11 * np.sin(u * 15 - v_ * 2.2 + p2) + .05 * np.sin(u * 27 + v_ * 5 + p3)) * (.15 + .85 * v_ ** .7) + .28 * np.sin(v_ * 3.1 + p2) * v_; P = V3(*c) + r_ * ((u * (1 - .05 * v_))[..., None] * w) + n_ * f[..., None] + V3(0, 0, -1) * (v_[..., None] * h); i, j = np.meshgrid(np.arange(60), np.arange(40), indexing='ij'); q = (i * 41 + j).ravel(); mesh(name, P.reshape(-1, 3), np.c_[q + 41, q + 42, q + 1, q], m, uv=np.stack([u + .5, 1 - v_], -1).reshape(-1, 2), smooth=True); e = V3(*c); rods(name + '杆', [e - r_ * (w / 2 + .3)], [e + r_ * (w / 2 + .3)], .09, steel); rods(name + '坠', [e - r_ * w * .47 + V3(0, 0, -h) + n_ * f[-1, 1]], [e + r_ * w * .47 + V3(0, 0, -h) + n_ * f[-1, -2]], .07, steel); return e
def fabric(key): q = Mat('旗' + key); c = q.tex(TEX / f'flag_{key}.png', ext='EXTEND', at=q.new('UVMap').outputs[0]); weave = q.noise(26., 3); q.put(base=c, rough=.82, normal=q.bump(weave, .01, .35)); q.p.inputs['Sheen Weight'].default_value = .3; t = q.n.new('ShaderNodeBsdfTranslucent'); q.l.new(c, t.inputs[0]); mx = q.n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .30; q.l.new(q.p.outputs[0], mx.inputs[1]); q.l.new(t.outputs[0], mx.inputs[2]); q.l.new(mx.outputs[0], q.o.inputs[0]); return q.m
FAB = {k: fabric(k) for k in (*HOUSES, 'city')}
for h_, (key, deg) in enumerate(HOUSES.items()):
    a = math.radians(deg); x, y = ring(np.array(a), 36.); face = math.atan2(-y, -x); n_, r_ = V3(math.cos(face), math.sin(face), 0), V3(-math.sin(face), math.cos(face), 0); w = 25.4 if VIEW == 'wide' else 15.6; h = w * .5625; c = V3(x, y, 41.1 if VIEW == 'wide' else 39.2); plate('大屏' + key, c, w, h, face, glow('屏' + key, 1.55, 3.4, image=TEX / f'{key}.png'), .10); back = c - n_ * 1.45; boxes('屏壳' + key, [back], [[.6, w + .7, h + .7]], iron, face); u_ = n_ * math.sin(.10) + V3(0, 0, math.cos(.10)); q = lambda s, t_: c + n_ * .06 + r_ * s * (w / 2 + .12) + u_ * t_ * (h / 2 + .12); rods('屏边' + key, [q(-1, 1), q(-1, -1), q(-1, -1), q(1, -1)], [q(1, 1), q(1, -1), q(-1, 1), q(1, 1)], .16, steel, 4); g = np.linspace(-w / 2 + 1, w / 2 - 1, 7); rods('屏撑' + key, [back + r_ * s + V3(0, 0, h / 2) for s in g], [back + r_ * s - n_ * 2.2 + V3(0, 0, h / 2 + 1.5) for s in g], .10, steel); boxes('屏下灯' + key, [c + n_ * 1. + r_ * s - V3(0, 0, h / 2 + .55) for s in g], [[.3, .9, .22]], iron, face)
    for s in (-1, 1):
        for i_ in (0, 1) if VIEW == 'wide' or (key, s) in (('nearl', 1), ('pinus', -1)) else ():
            aa = a + s * math.radians(12.4 + 3.6 * i_ - (3 if VIEW == 'tall' else 0)); x2, y2 = ring(np.array(aa), 34.); f2 = math.atan2(-float(y2), -float(x2)); e = cloth(f'旗{key}{s}{i_}', (float(x2), float(y2), 46.4), 3.7, 11.6, f2, FAB[key], h_ * 8 + s * 2 + i_ + 4); rr = V3(-math.sin(f2), math.cos(f2), 0); rods('旗索', [e + rr * 1.7, e - rr * 1.7], [e + rr * 1.7 + V3(0, 0, 3.4), e - rr * 1.7 + V3(0, 0, 3.4)], .03, steel, 4)
# ══ 主席台：监正会 ══
TY, TH = B + 1.2, 8.4; hw = lambda z: 23 - 5.2 * z / TH; yf = lambda z: TY - 6.5 + 4.6 * z / TH; fv, ff = [], []
def slab(z0, z1, in0, in1, m, dy=0., name='台面'): mesh(name, [[-hw(z0) + in0, yf(z0) + dy, z0], [hw(z0) - in0, yf(z0) + dy, z0], [hw(z1) - in1, yf(z1) + dy, z1], [-hw(z1) + in1, yf(z1) + dy, z1]], [[0, 1, 2, 3]], m)
Zs = [0, .9, 2.35, 5.35, 6.8, TH]
for k in (0, 2, 4): slab(Zs[k], Zs[k + 1], 0, 0, light_con)
for k in (1, 3):                                                       # 两道长窗：凹进去，里面有冷光，一片片竖鳍
    z0, z1 = Zs[k], Zs[k + 1]; slab(z0, z1, 1.6, 1.6, glow(f'窗{k}', .075, .9, (.46, .74, .92)), .9, '窗底'); n = 74
    for sg in (-1, 1): mesh('窗侧', [[sg * hw(z0), yf(z0), z0], [sg * (hw(z0) - 2.2), yf(z0), z0], [sg * (hw(z1) - 2.2), yf(z1), z1], [sg * hw(z1), yf(z1), z1]], [[0, 1, 2, 3]], light_con)
    xs = np.linspace(-hw(z0) + 2.4, hw(z0) - 2.4, n); rods('窗鳍', [[x, yf(z0) + .35, z0] for x in xs], [[x, yf(z1) + .35, z1] for x in xs], .075, iron, 4); mesh('窗檐', [[-hw(z1), yf(z1), z1], [hw(z1), yf(z1), z1], [hw(z1), yf(z1) + 1, z1], [-hw(z1), yf(z1) + 1, z1]], [[0, 1, 2, 3]], light_con)
for sg in (-1, 1): mesh('台侧', [[sg * hw(0), yf(0), 0], [sg * hw(0), TY + 7, 0], [sg * hw(TH), TY + 7, TH], [sg * hw(TH), yf(TH), TH]], [[0, 1, 2, 3]], light_con); rods('台棱', [[sg * hw(0), yf(0), 0]], [[sg * hw(TH), yf(TH), TH]], .16, light_con, 6)
for z0, z1 in ((.0, .9), (2.35, 5.35), (6.8, TH)):                       # 清水混凝土的分缝
    xs = np.arange(-20, 21, 5.) * (hw((z0 + z1) / 2) / 23); rods('台缝', [[x * hw(z0) / hw(z1), yf(z0) - .005, z0] for x in xs], [[x, yf(z1) - .005, z1] for x in xs], .035, black, 4)
boxes('台顶', [[0, TY + 2.6, TH + .06]], [[2 * hw(TH) + .5, 9.4, .24]], pale); boxes('台口灯', [[0, yf(TH) - .30, TH + .06]], [[2 * hw(TH) + .5, .10, .22]], white); n = 27; p = np.array([[x, yf(TH) + .15, TH + .15] for x in np.linspace(-hw(TH) + .2, hw(TH) - .2, n)]); rods('台栏柱', p, p + V3(0, 0, .95), .035, steel, 5); [rods('台栏', [p[0] + V3(0, 0, h)], [p[-1] + V3(0, 0, h)], .035, steel, 5) for h in (.5, .95)]
SY = TY + 4.2; boxes('碑', [[0, SY, TH + 6.6]], [[7.0, 1.0, 13.2]], light_con); boxes('碑边', [[s * 3.75, SY - .1, TH + 6.8] for s in (-1, 1)], [[.5, 1.4, 13.6]], pale)
for a, b in (((-3.4, 12.6), (2.6, 1.)), ((3.4, 12.6), (-2.6, 1.)), ((-1.2, 13.), (3.4, 5.)), ((1.2, 13.), (-3.4, 5.))): rods('碑线', [[a[0], SY - .53, TH + a[1]]], [[b[0], SY - .53, TH + b[1]]], .045, steel, 4)
hm = Mat('碑徽'); hm.put(base=(0, 0, 0), emit=(.90, .97, 1), power=dict(on=3.2, on2=3.2, off=.9, jumbo=.9).get(PASS, 0)); im = hm.tex(TEX / 'helm.png', raw=True, ext='CLIP', at=hm.new('UVMap').outputs[0]); tr = hm.n.new('ShaderNodeBsdfTransparent'); mx = hm.n.new('ShaderNodeMixShader'); hm.l.new(im, mx.inputs[0]); hm.l.new(tr.outputs[0], mx.inputs[1]); hm.l.new(hm.p.outputs[0], mx.inputs[2]); hm.l.new(mx.outputs[0], hm.o.inputs[0]); plate('碑徽', (0, SY - .62, TH + 5.3), 5.2, 5.2, -PI / 2, hm.m)
for s in (-1, 1): cloth(f'台旗{s}', (s * 5.25, SY - .8, TH + 11.2), 1.9, 8.4, -PI / 2, FAB['city'], 50 + s); rods('台旗柱', [[s * 5.25, SY + .1, TH]], [[s * 5.25, SY + .1, TH + 11.9]], .10, steel); rods('台旗臂', [[s * 5.25, SY + .1, TH + 11.3]], [[s * 5.25, SY - .85, TH + 11.3]], .07, steel)
exec((HERE / 'knight.py').read_text()); exec((HERE / 'crowd.py').read_text())
# ══ 光 ══
for k, a in enumerate(FLOOD): x, y = ring(np.array(a), IN + 1.6); z = TOP - 4.9 + float(WV(a, IN)); spot('泛光', (x, y, z), (-x * .12, -y * .12, 0), 3100, 60, (.82, .93, 1), .6, .6)
for a, to, c, p, s in [(118, (-29, -12, 0), (1, .10, .08), 62000, 11), (62, (29, -12, 0), (.05, .40, 1), 62000, 11), (150, (-29, 15, 0), (1, .12, .10), 44000, 10), (30, (29, 15, 0), (.06, .42, 1), 44000, 10), (96, (-3, -6, 0), (1, .95, .86), 66000, 16), (84, (3, -6, 0), (1, .95, .86), 66000, 16)]: x, y = ring(np.array(math.radians(a)), IN + 1); spot('追光', (x, y, TOP - 4), to, p, s, c, .7, .3)
for s, c in ((-1, (1, .022, .05)), (1, (.02, .33, 1))):
    for y in (-16, 8, 30): spot('染色', (s * 1.5, y * .35, 60), (s * (A + 24), y * 1.15, 14), 205000, 66, c, .9, 1)
for x in (-26, 0, 26): spot('远台', (x * .6, -4, 44), (x * 1.25, B + 24, 16), 25000, 52, (.74, .86, 1), .9, 1)
spot('主席台灯', (0, -2, 24.5), (0, B - 1, 4.5), 26000, 62, (.92, .96, 1), .8, .5); spot('碑灯', (0, B - 8, 9.5), (0, SY, TH + 7), 2600, 60, (.75, .9, 1), .8, .4)
for key, deg in HOUSES.items():
    for s in (-1, 1): a = math.radians(deg) + s * math.radians(14.2); x, y = ring(np.array(a), 22.); x2, y2 = ring(np.array(a), 34.); spot('旗灯', (float(x), float(y), 35.), (float(x2), float(y2), 40.6), 5200 * dict(union=2.4, armorless=3.).get(key, 1), 58, (1, .97, .92), .8, .5)
# 镜头前是转播台的台沿，照 23_G08 的前景：深色台面、一道钢边、一根扶手
if VIEW == 'wide':
    LY, LZ_ = CAM[1] + 5., CAM[2] - 3.74; desk = Mat('台沿'); desk.put(base=(.022, .024, .028), metal=.4, rough=desk.ramp(desk.noise(1.4, 6), .3, .7, .34, .60), normal=desk.bump(desk.noise(40., 3), .004, .4)); boxes('台沿', [[0, LY - 8., LZ_ - .25], [0, LY - .02, LZ_ - .6]], [[60, 16., .5], [60, .3, 1.3]], desk.m); rods('台沿钢边', [[-30, LY + .06, LZ_ + .02]], [[30, LY + .06, LZ_ + .02]], .045, steel, 8); boxes('台面缝', [[x, LY - 3, LZ_ + .001] for x in np.arange(-13.5, 14, 3.)], [[.025, 6, .004]], black)
    xs = np.arange(-13.5, 14, 3.); rods('台沿扶手', [[-30, LY - .25, LZ_ + .34]], [[30, LY - .25, LZ_ + .34]], .038, steel, 10); rods('台沿立柱', [[x, LY - .25, LZ_] for x in xs], [[x, LY - .25, LZ_ + .34] for x in xs], .030, steel, 8)
    spot('台沿光', (0, 26, 43), (0, LY, LZ_), 90000, 30, (.70, .86, 1), .9, .8)
    for s, c in ((-1, (1, .10, .10)), (1, (.08, .42, 1))): spot('台沿侧光', (s * 40, -6, 38), (s * 7, LY, LZ_), 42000, 34, c, .9, .8)
for k, a in enumerate(np.radians(np.arange(10, 180, 12.5))): x, y = ring(np.array(a), 22.); x2, y2 = ring(np.array(a), 38.); spot('墙洗光', (x, y, 36), (x2, y2, 47), 1500, 80, (1, .10, .10) if math.cos(a) < -.15 else (.06, .40, 1) if math.cos(a) > .15 else (.6, .8, 1), .9, .5)
if PASS == 'white':
    for a in np.radians(np.arange(-24, 205, 10)): x, y = ring(np.array(a), -12.); x2, y2 = ring(np.array(a), 21.); spot('白光', (float(x), float(y), 43), (float(x2), float(y2), 15), 21000, 58, (1, 1, 1), .95, 1.2)
    spot('白光', (0, 6, 23), (0, B + 2, 9), 9000, 60, (1, 1, 1), .8, .6)
w = bpy.data.worlds.new('夜'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*{'on': (.0045, .009, .019), 'on2': (.0045, .009, .019), 'off': (.0016, .003, .0065), 'jumbo': (.010, .014, .022)}.get(PASS, (0, 0, 0)), 1)
flat = PASS in ('mask', 'seed', 'place', 'flag')
if not flat and PASS != 'jumbo':
    fog = Mat('烟'); pv = fog.n.new('ShaderNodeVolumeScatter'); pv.inputs['Density'].default_value = .0014; pv.inputs['Anisotropy'].default_value = .3; pv.inputs['Color'].default_value = (.92, .96, 1, 1); fog.l.new(pv.outputs[0], fog.o.inputs['Volume']); [fog.l.remove(l) for l in list(fog.o.inputs['Surface'].links)]; boxes('烟', [[0, 0, 26]], [[240, 210, 56]], fog.m)
if PASS == 'jumbo':                                                     # 近景只留吊屏自己；补两道侧光，看得出钢壳的棱
    for o in S.collection.objects:
        if o.type == 'MESH' and not any(o.name.startswith(k) for k in ('吊屏', '圆盘', '颈', '箍带', '下带', '主屏', '小屏', '屏框', '角灯', '底灯', '吊索')): o.visible_camera = False
    for o in S.collection.objects:
        if any(o.name.startswith(k) for k in ('近处的人', '远处的人')): o.hide_render = True
    kit.BULB = lambda n: 1
    for s in (-1, 1): spot('壳光', (s * 26, -26, 40), (s * 5, -4, 30), 9000, 40, (1, .30, .28) if s < 0 else (.30, .55, 1), .8, .8)
    spot('壳光', (-9, -30, 44), (0, -4, 31), 7500, 40, (.85, .93, 1), .8, 1)
if flat:                                                                # 量位置用的几遍：每种料子换成一个纯色，不打光
    def paint(m, make):
        n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o, e = n.new('ShaderNodeOutputMaterial'), n.new('ShaderNodeEmission'); l.new(e.outputs[0], o.inputs[0]); make(n, l, e)
    def pure(c): return lambda n, l, e: setattr(e.inputs[0], 'default_value', (*c, 1))
    def attr(name): return lambda n, l, e: (lambda q: (setattr(q, 'attribute_type', 'INSTANCER'), setattr(q, 'attribute_name', name), l.new(q.outputs[2], e.inputs[0])))(n.new('ShaderNodeAttribute'))
    def where(n, l, e): g, m1 = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeVectorMath'); m1.operation = 'MULTIPLY_ADD'; m1.inputs[1].default_value = (.004, .004, .01); m1.inputs[2].default_value = (.5, .5, .1); l.new(g.outputs['Position'], m1.inputs[0]); l.new(m1.outputs[0], e.inputs[0])
    def down(n, l, e): u, x, r = n.new('ShaderNodeUVMap'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath'); r.operation = 'SUBTRACT'; r.inputs[0].default_value = 1; l.new(u.outputs[0], x.inputs[0]); l.new(x.outputs[1], r.inputs[1]); l.new(r.outputs[0], e.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree: continue
        k = m.name
        if PASS == 'mask': paint(m, pure((1, 0, 0) if k in LED else (0, 1, 0) if k in JLED else (0, 0, 1) if k == '人' else (0, 0, 0)))
        elif PASS == 'seed': paint(m, attr('seed') if k == '人' else pure((0, 0, 0)))
        elif PASS == 'place': paint(m, where)
        else: paint(m, down if k.startswith('旗') else pure((0, 0, 0)))
L_, T_, R_, B_ = SHOT['frame']; W, H = round((R_ - L_) * ZOOM), round((B_ - T_) * ZOOM); w0, h0 = SHOT['size']
c = bpy.data.cameras.new('机位'); o = bpy.data.objects.new('机位', c); S.collection.objects.link(o); S.camera = o; o.location = CAM; o.rotation_euler = (Vector(AIM) - Vector(CAM)).to_track_quat('-Z', 'Y').to_euler(); c.sensor_fit = 'HORIZONTAL'; c.angle_x = 2 * math.atan((R_ - L_) / 2 / F); c.shift_x = ((L_ + R_) / 2 - w0 / 2) / (R_ - L_); c.shift_y = -((T_ + B_) / 2 - MID) / (R_ - L_); c.clip_start = .2; c.clip_end = 700
if not flat and PASS != 'jumbo': c.dof.use_dof = True; c.dof.focus_distance = 85; c.dof.aperture_fstop = .9 * F / 772.1 * 1700 / (R_ - L_)
S.render.engine = 'CYCLES'; pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pf.devices]; cy = S.cycles; cy.device = 'GPU'; cy.samples = SPP; cy.use_adaptive_sampling = not flat; cy.adaptive_threshold = .015; cy.use_denoising = not flat; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.max_bounces = 0 if flat else 5; cy.diffuse_bounces = 0 if flat else 2; cy.glossy_bounces = 0 if flat else 3; cy.transparent_max_bounces = 12; cy.volume_bounces = 0; cy.sample_clamp_indirect = 5; cy.sample_clamp_direct = 40; cy.use_light_tree = True
if PASS in ('seed', 'place'): cy.pixel_filter_type = 'BOX'; cy.filter_width = .01
S.render.resolution_x, S.render.resolution_y = W, H
if CROP: S.render.use_border = True; S.render.use_crop_to_border = True; S.render.border_min_x, S.render.border_max_x, S.render.border_min_y, S.render.border_max_y = (CROP[0] - L_) / (R_ - L_), (CROP[2] - L_) / (R_ - L_), 1 - (CROP[3] - T_) / (B_ - T_), 1 - (CROP[1] - T_) / (B_ - T_)
f = S.render.image_settings; S.view_settings.view_transform = 'Raw'
if PASS == 'jumbo': S.render.film_transparent = True; f.file_format = 'PNG'; f.color_mode = 'RGBA'; f.color_depth = '16'
else: f.file_format = 'HDR'; f.color_mode = 'RGB'
# 网页要用的几个位置，投到设计稿坐标上
def seen_at(p): f_ = AIM - CAM; f_ = f_ / np.linalg.norm(f_); r_ = np.cross(f_, V3(0, 0, 1)); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, f_); d = np.atleast_2d(p) - CAM; z = d @ f_; return np.c_[w0 / 2 + d @ r_ / z * F, MID - d @ u_ / z * F, z]
if PASS == 'on':
    import json
    lamps = [[round(float(v), 1) for v in np.r_[seen_at(np.mean(LP[k * 18:(k + 1) * 18], 0))[0], np.ptp(seen_at(LP[k * 18:(k + 1) * 18])[:, 0])]] for k in range(len(FLOOD))]
    pick = rng.permutation(np.flatnonzero(P[:, 1] > -B - 14))[:1500]; ph = seen_at(P[pick] + np.c_[np.cos(FACE[pick]) * .3, np.sin(FACE[pick]) * .3, np.full(len(pick), 1.62)]); ph = ph[(ph[:, 2] > 5) & (ph[:, 0] > L_) & (ph[:, 0] < R_) & (ph[:, 1] > T_) & (ph[:, 1] < B_)]
    json.dump(dict(lamps=lamps, phones=[[round(float(a), 1) for a in p] for p in ph]), open(OUT + '.json', 'w'))
S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
