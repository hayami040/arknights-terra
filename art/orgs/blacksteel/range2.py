"""巴伦基地的训练靶场，照《大地巡旅》6_020。用法：
  <Blender> -b --factory-startup --python art/orgs/blacksteel/range2.py -- wide|tall lit|dim|plates|girder|bench 输出 [--k 每个底稿像素渲几个点] [--s 每点几次]
lit、dim 是没有人的底图（钢牌不入镜，但影子和地上的倒影在）；plates 只拍钢牌，一块一张，透明底，光和底图是同一套。girder 顶梁、bench 镜头跟前的射击台，也是透明底，网页里分别贴着窗口的上沿和下沿。
单位米。x 向右，y 往里，z 向上。镜头不仰不俯，用平移把消失点挪到左边，竖线保持竖直，牌子才吊得正。"""
import json, math, pathlib, random, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); bpy.ops.wm.read_factory_settings(use_empty=True)
import kit2 as K  # noqa: E402
from kit2 import M, N, V, P3, across, add, box, edges, ibeam, many, rod, run, studs, tube, turned  # noqa: E402
A = sys.argv[sys.argv.index('--') + 1:]; KIND, WHAT, OUT = A[:3]; opt = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
TALL, DIM = KIND == 'tall', WHAT == 'dim'; L = json.loads((HERE / 'plan.json').read_text())[KIND]; S = bpy.context.scene; R = random.Random(5); KP = opt('--k', 1.)
(SW, SH), (CW, CH), F, (VX, VY), EYE = L['sheet'], L['canvas'], L['focal'], L['vanish'], L['eye']

# ---------- 料子 ----------
K.concrete('con', '#4a463d', '#7d776a'); K.concrete('con2', '#3a3730', '#625c50', rough=.72)
K.concrete('pale', '#847c6d', '#b9b1a0', panel=(3.3, 3.3, 10.05, 1.5)); K.concrete('back', '#8b8577', '#c4bdac', panel=(2.1, 2.75, .0, .0), hits=.34)
K.painted('steel', '#23221e', '#3a3832', chip=.42); K.painted('steel2', '#312f29', '#4d4a41', chip=.46); K.painted('dark', '#141410', '#24231f', chip=.34, bare='#6d6e6b'); K.painted('beam', '#2b2923', '#45413a', chip=.40, dirt=.4)
K.painted('grey', '#4b4a43', '#6d6a60', chip=.5); K.painted('olive', '#2c2f22', '#434734', chip=.52, bare='#77766b'); K.painted('redp', '#5a1210', '#8e2219', chip=.42, bare='#8a7d74'); K.painted('yel', '#8f6a1a', '#c4952c', chip=.5)
K.flat('black', '#0b0a09', .8); K.flat('rubber', '#12110f', .86); K.canvas_('sand', '#4d4432', '#7c6f54', 60.); K.brass(); K.stripe('white', '#c9c5b6', .47); K.stripe('whiteb', '#aeaca0', .44)
G = .16 if DIM else 1.          # 顶灯关掉以后，只剩壁灯和一点余光
WARM, COOL = (1., .93, .80), (.80, .97, .95); K.glow('lamp', '#fff3dc', .10 if DIM else 17.); K.glow('sconce', '#dffbf6', 20. if DIM else 46.); K.glow('red', '#ff2a16', 2.2 if DIM else 3.4); K.glow('green', '#7dffb0', 2.)
n, k = K.flooring(); FR = (1.1, 14.6, 7.6, 19.6, .30) if not TALL else (-3.0, 13.2, 3.6, 16.8, .26); K.finish_floor(n, k, (FR,))
def redwall(by, bz, bw):
    """红漆钢板，压着一排排小菱形的凸点；BS 是喷上去的，磨掉一些。越往下越黑"""
    n = N('red wall'); q = n.noise(P3(n, .8), 6, .62); mid = n.noise(P3(n, 4.6), 6, .72); fine = n.noise(P3(n, 30.), 4, .7); st = K.drips(n, 1.5); a, b = n.y / .20, n.z / .20; d = ((a + b).frac - .5).abs.most(((a - b).frac - .5).abs); tread = d.step(.30, .22); pa, pb = (n.y - 8.) / 2.4, (n.z - .4) / 2.9; e = (.5 - (pa.frac - .5).abs).least(.5 - (pb.frac - .5).abs); seam = e.step(.012, .005); own = n.white(pa.floor, pb.floor)
    c = n.ramp(q * .7 + mid * .3 + own * .10 - .05, (.34, '#4a130f'), (.52, '#762117'), (.70, '#9a3524')); worn = (mid * .66 + fine * .34); chip = (worn + e.step(.05, .0) * .10).step(.655, .675); halo = worn.step(.62, .66)
    t = n.new('ShaderNodeTexImage', extension='CLIP'); t.image = bpy.data.images.load(str(HERE / 'out/bs.png')); t.image.colorspace_settings.name = 'Non-Color'; n.link(n.vec((n.y - by) / bw, (n.z - bz) / (bw * 250 / 430)), t.inputs[0]); ink = V(n, t.outputs[0]) * worn.step(.60, .52).most(.12)
    c = n.mix(ink * .94, c, n.ramp((n.z - bz) / (bw * .58), (.0, '#7fa3a0'), (.55, '#cfccc0'), (1., '#e6ded0'))); c = n.mix(halo * .7, c, '#3a1a12'); c = n.mix(chip, c, '#6f6a62'); low = n.z.step(9.0, 1.2); tone = (1. - st.step(.50, .76) * .55) * (1. - seam * .8) * (1. - low * .82)
    n.done(n.shade(c, tone), .46 + (q - .5) * .3 + (fine - .5) * .12, chip * .6, h=tread * 1.6 + fine * .3 - seam * 5. - chip * .8, deep=.012, edge=.01, spec=.45)

# ---------- 形体 ----------
XL, XR, ZT, YB = (-5.6, 8.6, 17.5, 46) if TALL else (-10, 13, 13, 60)
box('floor', -42, 42, -8, YB + 6, -1, 0); box('dark', -42, 42, -8, YB + 6, ZT, ZT + 1)
def bay(i, s):
    """一根柱子连同它后面那一段墙。s 是 -1 左 1 右；u 是离柱面多深，正的往墙里"""
    X = XL if s < 0 else XR; y = 20.5 + i * 4.4 * (YB - 20) / 40; P = lambda u, v: tuple(sorted((X + s * u, X + s * v))); wd = 1.9 if (i + (s > 0)) % 2 else 1.4; body = ('con' if (i + (s > 0)) % 2 else 'steel2') if s > 0 else ('steel2' if i % 2 else 'con2')
    B = lambda m, u, v, y0, y1, z0, z1, b=.02: box(m, *P(u, v), y0, y1, z0, z1, b)
    run(body, [(X + s * u, z) for u, z in ((-.34, 0), (-.34, .5), (0, 1.5), (0, ZT - 3.2), (-1.0, ZT - 1.6), (-1.0, ZT), (1.6, ZT), (1.6, 0))], y, y + wd, .045)          # 柱身：脚上放大，头上挑出去托梁
    for z0, z1 in ((1.75, 4.05), (6.75, 8.35), (8.5, ZT - 3.4)): B('steel' if body[:3] == 'con' else 'grey', -.09, .02, y + .20, y + wd - .20, z0, z1, .025)          # 贴在柱面上的钢板
    face = X - s * .09; studs('grey', [(face, y + q, z) for z0, z1 in ((1.75, 4.05), (6.75, 8.35), (8.5, ZT - 3.4)) for q in (.30, wd - .30) for z in (z0 + .14, (z0 + z1) / 2, z1 - .14)], (-s, 0, 0), .045, .035)
    B('dark', -.14, 0, y - .05, y + wd + .05, 4.22, 4.44); B('dark', -.14, 0, y - .05, y + wd + .05, 6.36, 6.58); B('dark', -.46, 0, y - .10, y + wd + .10, 0, .16)          # 箍和踢脚
    # 朝着镜头的那一面：一条竖槽、两根管、一只接线盒
    many('steel', [(*P(.30, .40), y - .07, y, .2, ZT - 1.7), (*P(1.05, 1.15), y - .07, y, .2, ZT - 1.7)], .01); many('black', [(*P(.40, 1.05), y - .012, y + .02, 1.2, ZT - 2.2)]); rod('grey', (X + s * .60, y - .09, .1), (X + s * .60, y - .09, ZT - 1.8), .055); rod('steel2', (X + s * .82, y - .08, 1.0), (X + s * .82, y - .08, ZT - 1.8), .035)
    B('grey', .46, .98, y - .20, y - .03, 2.4, 3.1, .02); many('dark', [(*P(.48, .72), y - .13, y - .03, z, z + .07) for z in (4.6, 6.6, 8.6)])
    # 壁灯：上下出光的扁盒子，外面一圈护栏
    zl, yc = 5.0, y + wd / 2; B('dark', -.30, .0, yc - .52, yc + .52, zl + .42, zl + .54); B('dark', -.30, .0, yc - .52, yc + .52, zl - .10, zl + .02); B('sconce', -.23, -.02, yc - .44, yc + .44, zl + .03, zl + .41, .02); many('dark', [(*P(-.31, -.24), yc + q - .018, yc + q + .018, zl - .02, zl + .46) for q in (-.50, -.25, 0, .25, .50)]); g = 1.15 if s > 0 else 1.
    lamp(X - s * .52, yc, zl - .14, .5, .7, 620 * g, COOL, (s * .62, 0, -1), 118); lamp(X - s * .46, yc, zl + .60, .5, .7, 400 * g, COOL, (s * .62, 0, 1), 118)
    if i in (0, 2, 5): B('red', -.115, -.085, y + wd - .13, y + wd - .07, .6, 4.0, 0); B('dark', -.10, .01, y + wd - .16, y + wd - .04, .5, 4.1, .01)
    if i % 3 == 0: many('grey', [(*P(-.07, .02), y + .26 + j * (wd - .52) / 9, y + .26 + (j + .5) * (wd - .52) / 9, 9.05, 9.75) for j in range(9)])
    # 两柱之间：往里缩的钢板墙，横的槽钢、竖的管、一只柜子
    y1 = y + wd; B('dark', 1.6, 2.1, y1, y + 5.2, 0, ZT); [B('steel', 1.36, 1.62, y1, y + 5.0, z, z + .20, .02) for z in (1.4, 3.9, 6.4, 8.9)]; [rod('steel2' if j % 2 else 'grey', (X + s * (1.30 - .13 * j), y1 + .30 + .16 * j, 0), (X + s * (1.30 - .13 * j), y1 + .30 + .16 * j, ZT), .06 - .008 * j) for j in range(3)]
    h = 2.1 + R.random() * .5; B('olive' if (i + (s > 0)) % 2 else 'grey', .55, 1.5, y1 + .95, y1 + 2.15, .12, h, .03); many('dark', [(*P(.52, .56), y1 + 1.02 + q, y1 + 1.06 + q, .3, h - .2) for q in (.52,)] + [(*P(.50, .55), y1 + 1.05, y1 + 1.5, h - .55 - j * .10, h - .51 - j * .10) for j in range(4)])
def lamp(x, y, z, w, l, p, colour=WARM, aim=(0, 0, -1), spread=180., cast=True):
    d = bpy.data.lights.new('灯', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = w, l; d.energy = p; d.color = colour; d.spread = math.radians(spread); d.use_shadow = cast; o = bpy.data.objects.new('灯', d); o.location = (x, y, z); o.rotation_euler = Vector(aim).to_track_quat('-Z', 'Y').to_euler(); K.col.objects.link(o); return o
for i in range(9):
    if 20.5 + i * 4.4 * (YB - 20) / 40 < YB - 2: bay(i, -1); bay(i, 1)

# 顶：工字钢纵梁、横梁、吊着的消声箱、风管、线槽、灯
for x in (XL + 1.2, XL * .38, 1.2, XR * .52, XR - 1.4): run('beam', ibeam(x, ZT - .42, .86, .86), 5, YB, .012); studs('grey', [(x + q, y, ZT - 1.28) for y in [6 + 2.2 * j for j in range(25)] if y < YB for q in (-.28, .28)], (0, 0, -1), .05, .05)
for i in range(13):
    y = 9 + i * 4.4
    if y < YB: across('beam', [(y + a, z) for a, z in ibeam(0, ZT - .05, .60, .62)], XL - 3, XR + 3, .012)
for y, xs in ((15.5, (-5.2, 3.2, 9.0)), (24.5, (-5.4, 4.4)), (34, (-1.6, 8.4)), (44, (-4, 5.4))):
    for x in xs:
        if XL + 1 < x < XR - 2 and y < YB - 3:
            z = ZT - 2.55; box('grey', x - 1.7, x + 1.7, y, y + 2.5, z, z + .86, .035); box('steel2', x - 1.78, x + 1.78, y - .08, y + 2.58, z + .30, z + .42, .02); many('dark', [(x - 1.5, x + 1.5, y + .16 + j * .28, y + .32 + j * .28, z - .05, z + .02) for j in range(8)]); studs('steel2', [(x + a, y - .08, z + .36) for a in (-1.5, -.75, 0, .75, 1.5)], (0, -1, 0), .04, .03)
            for a in (-1.3, 1.3): [rod('steel2', (x + a, y + b, z + .8), (x + a, y + b, ZT - .5), .035) for b in (.4, 2.1)]
LX = (-2.6, 3.4) if TALL else (-3.2, 5.4)
for i in range(7):
    for x in LX:
        y = 12.5 + i * 6.4 + (x > 0) * 3.2
        if y > YB - 2: continue
        z = ZT - 1.75; box('dark', x - 1.02, x + 1.02, y - .10, y + .82, z, z + .30, .02); box('lamp', x - .90, x + .90, y, y + .72, z - .025, z + .02, 0); many('dark', [(x - .94 + j * .47 - .012, x - .94 + j * .47 + .012, y - .02, y + .74, z - .07, z - .03) for j in range(5)]); [rod('steel2', (x + a, y + .36, z + .3), (x + a, y + .36, ZT - .4), .022) for a in (-.8, .8)]
        lamp(x, y + .36, z - .10, 1.7, .7, 560 * G, WARM, (0, 0, -1), 140)
def duct(x, z, r, y0, y1, m='grey'):
    rod(m, (x, y0, z), (x, y1, z), r, 28); y = y0 + .8
    while y < y1: rod('steel2', (x, y - .05, z), (x, y + .05, z), r * 1.07, 28); y += 2.6
duct(XL + 2.6, ZT - 1.75, .52, 8, YB); duct(XR - 3.0, ZT - 1.45, .30, 8, YB, 'steel2'); duct(XR - 3.7, ZT - 1.40, .20, 8, YB, 'steel2')
for x in (XL * .62, 3.9): run('steel2', [(x - .36, ZT - 1.45), (x - .36, ZT - 1.66), (x + .36, ZT - 1.66), (x + .36, ZT - 1.45), (x + .32, ZT - 1.45), (x + .32, ZT - 1.62), (x - .32, ZT - 1.62), (x - .32, ZT - 1.45)], 7, YB); [tube('rubber', [(x + q, y, ZT - 1.54 + .03 * math.sin(y * .9 + q * 9)) for y in range(7, int(YB))], .045) for q in (-.2, -.06, .10, .22)]
for x, y, l in ((XL * .62 + .2, 17, 5.2), (3.9, 26, 6.0), (-1.4, 30, 5.0)): tube('rubber', [(x + l * t, y, ZT - 1.5 - 1.15 * 4 * t * (1 - t)) for t in [j / 24 for j in range(25)]], .04)          # 垂下来的电缆
for y0, x0, x1 in ((15.6, -2.6, .8), (24.4, 2.0, 5.6), (28.8, -8.6, -4.6), (33.2, 2.0, 5.6), (20.0, 7.6, 11.4)): many('grey', [(max(x0, XL), min(x1, XR), y0 + .3 + j * .29, y0 + .42 + j * .29, ZT - .60, ZT - .44) for j in range(13)])

# 尽头：打得坑坑洼洼的水泥墙、一口黑窗、收弹的斜钢板
BX0, BX1 = (-4.2, 2.6) if TALL else (-6.5, 6.3); BZ = 8.6 if TALL else 11.0; box('dark', XL - 2, XR + 2, YB, YB + 1, 0, ZT, .02); w1, w2 = BX0 + (BX1 - BX0) * .36, BX0 + (BX1 - BX0) * .66
box('back', BX0 + .03, w1 - .03, YB - .6, YB, 0, BZ, .05); box('back', w1 + .03, w2 - .03, YB - .6, YB, 0, BZ * .56, .05); box('back', w2 + .03, BX1 - .03, YB - .6, YB, 0, BZ, .05); box('black', w1, w2, YB - .2, YB - .1, BZ * .58, BZ); box('steel2', w1 - .25, w2 + .25, YB - .95, YB - .45, BZ * .555, BZ * .60, .03); many('steel', [(w1 + (w2 - w1) * q - .05, w1 + (w2 - w1) * q + .05, YB - .32, YB - .22, BZ * .6, BZ) for q in (.0, .25, .5, .75, 1.)]); box('steel2', BX0 - .3, BX1 + .3, YB - .8, YB - .3, BZ, BZ + .35, .03)
for a, b in ((XL + .2, BX0 - .4), (BX1 + .4, XR - .2)):
    for j in range(5): z = .3 + j * 2.2; across('steel', [(YB - .2, z + 2.0), (YB - 1.7, z), (YB - 1.6, z - .06), (YB - .1, z + 1.94)], a, b)          # 两边：一片片斜着的收弹钢板
lamp((BX0 + BX1) / 2, YB - 6, ZT - 1.9, BX1 - BX0 + 3, 1.2, 5200 * G * (.45 if TALL else 1) + 420, (1, .95, .84), (0, .86, -1), 120).visible_volume_scatter = False; lamp((BX0 + BX1) / 2, YB - 5, .5, BX1 - BX0, .4, 420 * G, COOL, (0, .9, .8), 130)
def barrier(x0, x1, y, h=1.5, m='con2'):
    run_ = [(y - .42, 0), (y - .42, .16), (y - .18, .52), (y - .12, h), (y + .12, h), (y + .18, .52), (y + .42, .16), (y + .42, 0)]; k = max(1, round((x1 - x0) / 2.6)); w = (x1 - x0) / k
    for j in range(k): across(m, run_, x0 + j * w + .03, x0 + (j + 1) * w - .03, .04); many('black', [(x0 + (j + q) * w - .22, x0 + (j + q) * w + .22, y - .43, y - .30, 0, .12) for q in (.25, .75)])
def bags(x, y, nx, nz, turn=0.):
    """沙袋：一层压一层，错半只"""
    for r_ in range(nz):
        for j in range(nx - r_ % 2):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1); o = bpy.context.object; o.data.materials.append(M['sand']); u = (j - (nx - 1) / 2 + (r_ % 2) * .5) * .80
            for p in o.data.vertices: q = p.co; q.x = math.copysign(abs(q.x) ** .52, q.x); q.y = math.copysign(abs(q.y) ** .62, q.y); q.z = math.copysign(abs(q.z) ** .72, q.z) - .10 * (1 - abs(q.x)) * 0
            o.scale = (.42, .27, .155); o.location = (x + u * math.cos(turn) + R.uniform(-.03, .03), y + u * math.sin(turn) + R.uniform(-.03, .03), .15 + r_ * .262); o.rotation_euler = (R.uniform(-.05, .05), R.uniform(-.06, .06), turn + R.uniform(-.10, .10)); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.update()
def shield(x0, x1, y, h, slot=None, m='steel2'):
    """竖着的掩体：钢板加斜撑，中间留射击口"""
    if slot: a, b, c, d = slot; box(m, x0, a, y, y + .16, .12, h, .02); box(m, b, x1, y, y + .16, .12, h, .02); box(m, a, b, y, y + .16, .12, c, .02); box(m, a, b, y, y + .16, d, h, .02); many('dark', [(a - .08, b + .08, y - .05, y + .21, c - .08, c), (a - .08, b + .08, y - .05, y + .21, d, d + .08), (a - .08, a, y - .05, y + .21, c, d), (b, b + .08, y - .05, y + .21, c, d)], .01)
    else: box(m, x0, x1, y, y + .16, .12, h, .02)
    many('dark', [(x0, x0 + .14, y - .06, y + .22, 0, h + .04), (x1 - .14, x1, y - .06, y + .22, 0, h + .04), (x0, x1, y - .06, y + .22, h - .10, h + .04)], .015); studs('grey', [(x, y - .06, z) for x in (x0 + .07, x1 - .07) for z in (.5, h * .5, h - .4)], (0, -1, 0), .05, .04)
    for x in (x0 + .5, x1 - .5): across('dark', [(y + .2, h * .72), (y + 1.7, .08), (y + 1.9, .08), (y + .2, h * .80)], x - .06, x + .06)
if not TALL:
    shield(6.8, 12.4, 47, 6.0, (8.6, 10.2, 3.2, 4.4)); shield(8.2, 12.6, 38.5, 4.2, None, 'olive'); shield(-9.4, -6.9, 43, 6.6, (-8.7, -7.6, 3.4, 4.6)); run('back', [(-1.6, 0), (2.8, 0), (2.2, 3.2), (-1.0, 3.2)], 45, 47, .05); box('steel2', 2.9, 5.6, 52, 52.6, 0, 5.0, .04)
    barrier(-9.2, -2.8, 23.2); barrier(5.4, 12.0, 26.4); barrier(-1.8, 4.6, 31, 1.4); bags(-7.6, 21.9, 4, 3, .1); bags(9.9, 24.9, 5, 3, -.06); K.place([box('olive', -.75, .75, -.4, .4, 0, .62, .03), box('dark', -.79, .79, -.44, .44, .40, .46, .01)], (-4.0, 21.6, 0), .3); K.place([box('olive', -.75, .75, -.4, .4, 0, .62, .03), box('dark', -.79, .79, -.44, .44, .40, .46, .01)], (6.6, 24.7, 0), -.2); K.place([box('grey', -.55, .55, -.36, .36, 0, .5, .03)], (6.5, 24.7, .62), .1)
else: shield(3.4, 7.8, 35, 5.6, (4.8, 6.2, 3.0, 4.2)); shield(-5.3, -3.4, 37, 4.4, None, 'olive'); barrier(-5.1, -1.0, 23); barrier(4.0, 8.2, 26); barrier(-1.4, 3.6, 31); bags(-3.2, 21.8, 3, 3, .1); bags(6.2, 24.6, 4, 3, -.06)

# 右边近处：浅水泥板墙，墙脚一道斜坡，上头斜挑出来的一排肋
RY0, RY1, X = 3, 20, XR + 1; box('pale', X, X + .8, RY0, RY1, 0, ZT, .02); run('con', [(X - 1.3, 0), (X + .4, 0), (X + .4, 1.75), (X - .02, 1.6)], RY0, RY1, .05); d_ = 3.4 if not TALL else 2.6
run('steel2', [(X + .6, ZT - 1.6), (X - d_, ZT + .2), (X - d_, ZT - .5), (X + .6, ZT - 2.6)], RY0, RY1, .03); [run('con', [(X + .5, ZT - 2.7), (X - d_ + .2, ZT - .55), (X - d_ + .2, ZT - 1.0), (X + .5, ZT - 3.5)], y, y + .26, .03) for y in [RY0 + 1.7 * j for j in range(10)]]
[rod('grey', (X - .16, RY0, z), (X - .16, RY1 - .3, z), .055) for z in (4.05,)]; many('dark', [(X - .20, X + .02, y - .05, y + .05, 3.92, 4.02) for y in [4 + 2.2 * j for j in range(8)]]); rod('steel2', (X - .10, RY0, 8.6), (X - .10, RY1, 8.6), .07); box('grey', X - .24, X, 17.0, 17.9, 5.0, 6.3, .02)
# 左边近处：红墙，上沿斜切，底下一道水泥脚
X = XL + .55; TOP = 12.2 if not TALL else 14.6; Y1, Y2 = 2 if not TALL else 6, 20; by, bz, bw = (14.0, 5.3, 5.6) if not TALL else (11.6, 4.2, 6.6); redwall(by, bz, bw)
v = [(Y1, .7), (Y2, .7), (Y2, TOP - 1.4), (Y2 - 1.6, TOP), (Y1, TOP)]; across('red wall', v, X - .5, X); box('con2', X - 1.4, X + .35, Y1 - 2, Y2 + .2, 0, 1.0, .05); box('steel2', X - .05, X + .5, Y2 - .02, Y2 + .6, 0, ZT, .04); rod('dark', (X + .05, Y1, 1.12), (X + .05, Y2, 1.12), .06); studs('grey', [(X, y, z) for y in [8.12 + 2.4 * j for j in range(5)] for z in (1.0, 3.1, 3.5, 6.0, 6.4, 8.9, 9.3, 11.6)], (1, 0, 0), .05, .04)
run('steel2', [(XL - .6, ZT - 2.2), (XL + 2.4, ZT + .1), (XL + 2.4, ZT - .5), (XL - .6, ZT - 2.9)], 6, 21, .03); [run('con2', [(XL - .6, ZT - 3.0), (XL + 2.0, ZT - .7), (XL + 2.0, ZT - 1.1), (XL - .6, ZT - 3.7)], y, y + .24, .03) for y in [7 + 1.7 * j for j in range(8)]]

# 地上：斜线、弹壳、牵着的线
def strip(a, b, w, m, z=.006): a, b = Vector((*a, z)), Vector((*b, z)); d = (b - a).normalized(); t = Vector((-d.y, d.x, 0)) * w / 2; add(m, [a - t, b - t, b + t, a + t], [(0, 1, 2, 3)])
for i in range(0 if TALL else 12): x = -10.4 + i * .62; strip((x, 13.2), (x + 1.6, 15.6), .22, 'white')
for i in range(8): x = 9.2 + i * .6; strip((x, 16.6), (x - 1.2, 18.6), .2, 'whiteb')
me = [turned('brass', (0, 0, 0), [(.015, 0), (.016, .006), (.012, .010), (.015, .015), (.0145, .070), (.0105, .082), (.0105, .10), (.008, .10), (.008, .03)], 14)]; base = me[0]; base.location = (0, 0, -5)
for i in range(900 if not TALL else 500):
    c = R.choice(((-1.5, 10.6, 1.6, .7), (4.5, 10.4, 1.7, .7), (2.6, 12.0, 5.0, 1.4), (-4.5, 11.0, 1.4, .8))) if not TALL else R.choice(((0, 11.2, 2.4, 1.2), (3, 12.4, 2.4, 1.4))); o = base.copy(); o.location = (R.gauss(c[0], c[2]), max(8.4, R.gauss(c[1], c[3])), .016); o.rotation_euler = (math.pi / 2 + R.uniform(-.03, .03), 0, R.uniform(0, 6.28)); K.col.objects.link(o)

# ---------- 八块钢牌：和人站的位置对上 ----------
D = 12.0 if not TALL else 8.4; U = D / F;          # 离镜头多远：最低的那块也要在地面以上，不然下半截被地板挡住光
at = lambda px, py: Vector(((px - VX) * U, D, EYE - (py - VY) * U)); HUNG = {}; import props2  # noqa: E402
for i, (who, (px, py, s)) in enumerate(L['at'].items()): before = set(bpy.data.objects); props2.plate(at(px, py), s * U, i, at(px, -140 if not TALL else -200).z); HUNG[who] = [o for o in bpy.data.objects if o not in before]
for objs in HUNG.values():
    for o in objs: o.visible_camera = WHAT == 'plates'
SOLO = WHAT in ('plates', 'girder', 'bench'); mine = set(bpy.data.objects)
if WHAT == 'girder':
    for objs in HUNG.values():
        for o in objs: o.visible_shadow = o.visible_glossy = o.visible_diffuse = False
    props2.girder(XL + .4, XR + 1.1, D, at(0, 34).z, [at(px, 0).x for px, *_ in L['at'].values()])
if WHAT == 'bench': props2.bench(EYE - (820 - VY) / F * 3.42, 2.98, 3.42, lambda q, y: (q - VX) / F * y); lamp(-.6, 2.2, 5.6, 1.6, .5, 62, (1, .93, .80), (.30, .30, -1), 120); lamp(3.4, 2.6, 4.2, .4, .4, 11, COOL, (-.55, .15, -.6), 120)
mine = [o for o in bpy.data.objects if o not in mine]

# ---------- 光 ----------
lamp(XL + 6.2, 10.5, 10.6, 2.5, 3, 640 * (.34 if DIM else 1), (1, .80, .64), (-1, .42, .02), 95)          # 红墙
lamp(XR - 6, 9, 11.4, 3, 3, 900 * G + 60, (1, .97, .90), (1, .55, -.50), 95)          # 右墙
cx, cy = (FR[0] + FR[2]) / 2, (FR[1] + FR[3]) / 2; lamp(cx, cy, ZT - 1.9, 2.4, 1.6, 3000 * (.42 if DIM else 1), (.94, 1, .97), (0, 0, -1), 46)          # 黄框那片地
lamp(1, 9, 3.2, 10, 2, 620 * G, (1, .97, .86), (0, .8, 1), 130); lamp(0, 24, 3.0, 12, 2, 520 * G, (1, .97, .86), (0, .5, 1), 140); lamp(0, 38, 3.0, 12, 2, 420 * G, (1, .97, .86), (0, .3, 1), 140)          # 地上反上来的光，托出顶上的梁
KEY = lamp(-3.5, 1.5, 11.5, 5, 2.0, 1500, (1., .96, .88), (.28, 1, -.72), 100); lamp(9, 3, 6, 1.6, 5, 420, COOL, (-.5, 1, -.05), 110)          # 照着牌子的两盏：左上主光，右边冷的一点
if TALL and SOLO: lamp(-2.5, 2.5, 5.2, 4, 1.4, 900, (1., .96, .88), (.42, 1, -.38), 95); lamp(1.5, 7.5, 13.2, 6, 1, 700, (1., .95, .86), (0, 1, .30), 120)          # 竖窗高，上面那盏主光照不到下排的牌子和顶梁，各补一盏
S.world = bpy.data.worlds.new('天'); S.world.use_nodes = True; b = S.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.42, .47, .46, 1); b.inputs[1].default_value = .022 if DIM else .05
if not SOLO and '--clear' not in A:          # 空气里的灰和硝烟：灯底下看得见光柱
    m = bpy.data.materials.new('气'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); s = t.nodes.new('ShaderNodeVolumeScatter'); s.inputs['Density'].default_value = opt('--air', .0024); s.inputs['Anisotropy'].default_value = .45; s.inputs['Color'].default_value = (.93, 1, .97, 1); t.links.new(s.outputs[0], t.nodes['Material Output'].inputs['Volume']); M['air'] = m; K.IDX['air'] = 99; o = box('air', -30, 30, 4., YB + 2, -.5, ZT + .5)

# ---------- 镜头 ----------
c = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', c); K.col.objects.link(o); S.camera = o; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * F / CW; o.location = (0, 0, EYE); o.rotation_euler = (math.pi / 2, 0, 0); mx, my = (CW - SW) / 2, (CH - SH) / 2; c.shift_x = .5 - (VX + mx) / CW; c.shift_y = ((VY + my) / CH - .5) * CH / CW; c.clip_end = 300
c.dof.use_dof = not SOLO; c.dof.focus_distance = 15; c.dof.aperture_fstop = .9          # 深处略虚，人那一层才跳出来
S.render.engine = 'CYCLES'; S.cycles.samples = opt('--s', 48); S.cycles.use_denoising = True; S.cycles.max_bounces = 7; S.cycles.diffuse_bounces = 4; S.cycles.volume_bounces = 0; S.cycles.sample_clamp_indirect = 3; S.cycles.sample_clamp_direct = 12; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False
try:
    P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices()
    for d in P.devices: d.use = d.type == 'METAL'
    S.cycles.device = 'GPU'; S.cycles.denoising_use_gpu = True
except Exception as e: print('没有显卡，用处理器', e)
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = opt('--ev', -1.35); S.render.resolution_x, S.render.resolution_y = round(CW * KP), round(CH * KP)
if WHAT == 'plates':
    S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.use_border = S.render.use_crop_to_border = True; pathlib.Path(OUT).mkdir(parents=True, exist_ok=True)
    for q in bpy.data.objects:
        if q.type != 'LIGHT' and not any(q in objs for objs in HUNG.values()): q.visible_camera = False
    for i, (who, (px, py, s)) in enumerate(L['at'].items()):
        if '--only' in A and str(i) not in A[A.index('--only') + 1]: continue
        for w, objs in HUNG.items():
            for q in objs: q.visible_camera = w == who
        x0, x1, y0, y1 = px - s * .85, px + s * .85, py - s * 1.35, py + s * .85; S.render.border_min_x, S.render.border_max_x = (x0 + mx) / CW, (x1 + mx) / CW; S.render.border_max_y, S.render.border_min_y = 1 - (y0 + my) / CH, 1 - (y1 + my) / CH; S.render.filepath = f'{OUT}/{KIND}-{i}.png'; bpy.ops.render.render(write_still=True)
elif SOLO:
    S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'; S.render.use_border = S.render.use_crop_to_border = True
    for q in bpy.data.objects:
        if q.type != 'LIGHT' and q not in mine: q.visible_camera = False
    y0, y1 = (-20, 76) if WHAT == 'girder' else (730, 900); S.render.border_min_x, S.render.border_max_x = 0, 1; S.render.border_max_y, S.render.border_min_y = 1 - (y0 + my) / CH, 1 - (y1 + my) / CH; S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
else: S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
print('拍好', KIND, WHAT)
