"""信标塔的中控室，照 references/orgs/milliarium/Avg_bg_51_g3_beaconctrlroom.png（1024×576）搭。只对照，不取像素。海图不在这里，网页自己画。
地面整个是一面静水（官方图里地面也映着光），做法照泽地部族那一版：真的镜面加几毫米高的水纹，不在上面平着盖雾。

三个镜头都从海图的投影反算出来（site/orgs/milliarium/chart.js 的 at()），所以圆盘、水、屋子在同一个透视里：
  high  首屏，仰角 35°，看下去全是水，屋子只在水里出现      tall  竖窗的首屏，仰角 65.5°      low  档案，官方图那个平视的机位
单位：海图的盘半径 R = 2.78，盘面在 z = 0，水在 z = -GAP·R。官方图上的像素加深度用 P() 换成屋里的点。
用法：art/orgs/milliarium/room.sh high|tall|low [盘的半径渲多少像素] [采样]      产物 out/orgs/milliarium/<镜头>.npy、<镜头>_wet.png（哪里是水）"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / 'out/orgs/milliarium'
A = sys.argv[sys.argv.index('--') + 1:]
SHOT = A[0] if A else 'high'
PX = float(A[1]) if len(A) > 1 else 300.
SAMPLES = int(A[2]) if len(A) > 2 else 48
R, GAP, FAR = 2.78, .10, 1.47
D, HE, F, CX = 14., 2.3, 683., 522.
HY = 268 - F * HE / D                                   # 官方图的地平线
# 每个镜头：压扁多少、近大远小、图的四边离盘心几个半径（左上右下）
SHOTS = {'high': (.574, .10, (-2.15, -1.02, 2.15, .92)), 'tall': (.91, .10, (-1.5, -1.6, 1.5, 1.8)), 'low': (HE / D, R / D, (-3.41, -3.08, 6.18, 2.45))}

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
rng = np.random.default_rng(4)


def P(x, y, d): return Vector(((x - CX) * d / F, d - D, HE - (y - HY) * d / F))


def rgb(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return (*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1)


# ---------- 料子 ----------
class Mat:
    """一份料子和它的节点，少写几行"""

    def __init__(self, name, colour, rough=.5, metal=0., glow=0., tint=None, ior=1.5):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.b = self.t.nodes['Principled BSDF']
        self.set('Base Color', rgb(colour)), self.set('Roughness', rough), self.set('Metallic', metal), self.set('IOR', ior)
        if glow: self.set('Emission Color', rgb(tint or colour)), self.set('Emission Strength', glow)

    def set(self, slot, value): self.b.inputs[slot].default_value = value
    def node(self, kind, **props):
        n = self.t.nodes.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n
    def link(self, a, b): self.t.links.new(a, b)

    def noise(self, scale, detail=5, stretch=(1, 1, 1), space='Object'):
        c = self.node('ShaderNodeTexCoord') if space == 'Object' else self.node('ShaderNodeNewGeometry')
        m = self.node('ShaderNodeMapping')
        m.inputs['Scale'].default_value = stretch
        n = self.node('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
        self.link(c.outputs['Object' if space == 'Object' else 'Position'], m.inputs[0]), self.link(m.outputs[0], n.inputs['Vector'])
        return n.outputs['Fac']

    def spread(self, value, low, high, a=.3, b=.7):
        r = self.node('ShaderNodeMapRange')
        for k, v in (('From Min', a), ('From Max', b), ('To Min', low), ('To Max', high)): r.inputs[k].default_value = v
        self.link(value, r.inputs['Value'])
        return r.outputs['Result']

    def bump(self, height, distance, strength=1., after=None):
        q = self.node('ShaderNodeBump')
        q.inputs['Distance'].default_value, q.inputs['Strength'].default_value = distance, strength
        self.link(height, q.inputs['Height'])
        if after: self.link(after, q.inputs['Normal'])
        self.link(q.outputs[0], self.b.inputs['Normal'])
        return q.outputs[0]


def metal(name, colour, rough, amount=1., grain=.0012, worn=.10):
    """拉过丝的金属：丝顺着长的方向，亮暗一片一片的"""
    m = Mat(name, colour, rough, amount)
    m.link(m.spread(m.noise(3.2, 6), max(.05, rough - worn), rough + worn * 1.3), m.b.inputs['Roughness'])
    fine = m.noise(60, 4, (1, 1, .03))
    m.bump(fine, grain, .7, m.bump(m.noise(1.1, 3), .010, .5))
    mix = m.node('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY')
    mix.inputs['Factor'].default_value = 1
    mix.inputs['A'].default_value = rgb(colour)
    grey = m.spread(m.noise(1.7, 7), .55, 1.12)
    comb = m.node('ShaderNodeCombineColor')
    for k in range(3): m.link(grey, comb.inputs[k])
    m.link(comb.outputs[0], mix.inputs['B'])
    m.link(mix.outputs['Result'], m.b.inputs['Base Color'])
    return m.m


def water():
    """静水：镜面，几毫米高的水纹，一片皱一片平。水是暗的，颜色全靠映"""
    m = Mat('水', '#071114', .018, 0, ior=2.35)
    wide = m.noise(.55, 2, (1, 1.6, 1), 'Position')
    soft = m.noise(2.6, 3, (1, 1.5, 1), 'Position')
    fine = m.noise(9., 3, (1, 1.8, 1), 'Position')
    gust = m.spread(m.noise(.35, 2, space='Position'), .15, 1., .38, .66)
    times = m.node('ShaderNodeMath', operation='MULTIPLY')
    m.link(fine, times.inputs[0]), m.link(gust, times.inputs[1])
    m.bump(times.outputs[0], .0050, 1., m.bump(soft, .0075, 1., m.bump(wide, .016, 1.)))
    return m.m


M = dict(water=water(),
         rib=metal('肋', '#a3946a', .40, .42), ribd=metal('肋背', '#3b3a31', .5, .4), web=metal('肋心', '#4f4b38', .50, .40), edge=metal('金边', '#d9c285', .20, 1., .0006, .06),
         panel=metal('浅板', '#98906c', .44, .42), dark=metal('座', '#20292b', .24, .55, .0004, .06), stone=metal('台', '#20292c', .30, .55), brass=metal('地纹', '#b39a5c', .24, 1., .0004, .06),
         glass=Mat('青玻璃', '#1c3640', .10, .0).m, pillar=metal('柱', '#97927a', .42, .4), hill=Mat('远山', '#3c4a4c', 1.).m,
         ring=Mat('亮环', '#fff0c8', .5, 0, .70, '#ffd48a').m, ring2=Mat('亮环暗', '#ffe6b0', .5, 0, .11, '#ffcf80').m, lamp=Mat('灯头', '#fff0c8', .5, 0, 5., '#ffe6b0').m)
wood = Mat('棕墙', '#3a2b1a', .46, .0)
wood.link(wood.spread(wood.noise(5, 6, (.12, 1, 1)), .30, .62), wood.b.inputs['Roughness'])
wood.bump(wood.noise(26, 6, (.05, 1, 1)), .004)
M['wood'] = wood.m


# ---------- 形状 ----------
def mesh(name, v, f, m, smooth=False, bevel=0.):
    q = bpy.data.meshes.new(name)
    q.from_pydata([tuple(p) for p in v], [], f)
    q.materials.append(M[m])
    o = bpy.data.objects.new(name, q)
    S.collection.objects.link(o)
    if smooth: q.shade_smooth()
    if bevel:
        b = o.modifiers.new('倒角', 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    return o


def bar(a, b, side, deep, w0, w1, outline, m, bevel=.006):
    """沿着 a→b 拉出来的一根条，outline 是截面 [(横着几成宽, 往里多厚)]"""
    ring = lambda p, w: [p + side * (x * w) + deep * y for x, y in outline]
    v, n = ring(a, w0) + ring(b, w1), len(outline)
    return mesh('条', v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, bevel=bevel)


def rib(a, b, wa, wb, thick, m='rib'):
    """一根大肋片：a、b 是中线两端（官方像素加深度），wa、wb 是官方像素里多宽。两边凸起来的翼，中间凹下去一道，槽底压一条金线，翼上隔一段一道接缝"""
    (ax, ay, ad), (bx, by, bd) = a, b
    l = math.hypot(bx - ax, by - ay)
    nx, ny = -(by - ay) / l, (bx - ax) / l
    A0, B0 = P(*a), P(*b)
    side = (P(ax + nx, ay + ny, ad) - A0).normalized()
    along = (B0 - A0).normalized()
    deep = along.cross(side).normalized()
    if deep.dot((A0 + B0) / 2 - Vector((0, -D, HE))) < 0: deep = -deep          # 带槽的一面朝着平视的镜头
    w0, w1 = wa * ad / F, wb * bd / F
    bar(A0, B0, side, deep, w0, w1, [(-.5, 0), (-.24, 0), (-.24, thick), (-.5, thick)], m)
    bar(A0, B0, side, deep, w0, w1, [(.24, 0), (.5, 0), (.5, thick), (.24, thick)], m)
    bar(A0, B0, side, deep, w0, w1, [(-.25, thick * .38), (.25, thick * .38), (.25, thick), (-.25, thick)], 'web', 0)
    bar(A0, B0, side, deep, w0, w1, [(-.028, thick * .30), (.028, thick * .30), (.028, thick * .40), (-.028, thick * .40)], 'edge', 0)
    for s in (-1, 1): bar(A0, B0, side, deep, w0, w1, [(s * .5 - .018, -.012), (s * .5 + .018, -.012), (s * .5 + .018, thick * .5), (s * .5 - .018, thick * .5)], 'edge', 0)
    n = int((B0 - A0).length / .85)
    for i in range(1, n):                                                # 接缝
        t = i / n
        c, w = A0.lerp(B0, t), w0 + (w1 - w0) * t
        for s in (-.37, .37): bar(c + side * (s * w) - along * .012, c + side * (s * w) + along * .012, side, deep, w, w, [(-.126, -.004), (.126, -.004), (.126, .012), (-.126, .012)], 'ribd', 0)


def lathe(prof, m, n=220, a0=0., a1=math.tau, bevel=0.):
    full = a1 - a0 > math.tau - 1e-6
    t_ = np.linspace(a0, a1, n, endpoint=not full)
    v = [(r * math.cos(t), r * math.sin(t), z) for r, z in prof for t in t_]
    k = len(prof)
    return mesh('旋', v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n if full else n - 1)], m, True)


def tube(pts, r, m, cyclic=False):
    c = bpy.data.curves.new('管', 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r, 3
    s = c.splines.new('POLY')
    s.points.add(len(pts) - 1)
    s.use_cyclic_u = cyclic
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(M[m])
    o = bpy.data.objects.new('管', c)
    S.collection.objects.link(o)
    return o


arc = lambda r, z, a0=0., a1=360., n=300: [(r * math.cos(t), r * math.sin(t), z) for t in np.radians(np.linspace(a0, a1, n, endpoint=a1 - a0 < 360))]
WET = -GAP * R
flat = SHOT != 'low'

# ---------- 水 ----------
mesh('水', [(-90, -30, WET), (90, -30, WET), (90, 90, WET), (-90, 90, WET)], [(0, 1, 2, 3)], 'water')
# 水面上一圈圈细铜线，照官方图圆台前面那一片弧；有几段断开，不是整圈
for i, r in enumerate(np.arange(4.72, 9.9, .34)):
    start = float(rng.uniform(0, 360))
    for k in range(3):
        a = start + k * 120 + float(rng.uniform(-12, 12))
        tube(arc(r, WET + .004, a, a + float(rng.uniform(84, 112)), 160), .0075 if i % 3 else .013, 'brass')
for a in np.radians((-164, -139, -113, -90, -67, -41, -16, 16, 164)):    # 往外放射的几道缝，一截一截的
    u = Vector((math.cos(a), math.sin(a), 0))
    for q0, q1 in ((4.9, 7.4), (7.8, 8.6), (9.4, 15)): tube([u * q0 + Vector((0, 0, WET + .003)), u * q1 + Vector((0, 0, WET + .003))], .0065, 'brass')

# ---------- 海图的托：贴着水的一圈环，六组薄脚扎进水里托住它，环上隔一段一个灯头 ----------
edge = FAR * R
tube(arc(edge, -.02), .015, 'ring', True)
tube(arc(edge + .13, -.05), .008, 'ring2', True)
lathe([(edge + .04, -.05), (edge + .30, -.075), (edge + .34, -.10), (edge + .30, -.125), (edge + .04, -.10), (edge + .04, -.05)], 'stone')
tube(arc(edge + .34, -.10), .010, 'edge', True)
for i in range(72):
    a = i * math.tau / 72
    u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    c = u * (edge + .19) + Vector((0, 0, -.068))
    q = .030 if i % 6 else .055
    mesh('灯座', [c + u * x * q * 1.6 + w * y * q for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [c + u * x * q * 1.3 + w * y * q * .7 + Vector((0, 0, .022)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 'edge')
    if i % 6 == 0: tube([c + Vector((0, 0, .024)) - w * .02, c + Vector((0, 0, .024)) + w * .02], .008, 'lamp')
for i in range(12):                                                      # 薄脚：贴着水往外伸的尖片
    a = math.radians(15 + i * 30)
    u, w = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    long = (1.25, .8)[i % 2]
    top = [u * (edge + .22) + w * .34, u * (edge + .22) - w * .34, u * (edge + .22 + long) - w * .03, u * (edge + .22 + long) + w * .03]
    z0, z1 = Vector((0, 0, -.105)), Vector((0, 0, WET - .05))
    mesh('脚', [p + z0 for p in top[:2]] + [p + Vector((0, 0, WET + .03)) for p in top[2:]] + [p + z1 for p in top], [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'stone', bevel=.012)
    for s in (-1, 1): tube([u * (edge + .24) + w * .33 * s + z0 + Vector((0, 0, .006)), u * (edge + .20 + long) + w * .03 * s + Vector((0, 0, WET + .036))], .008, 'edge')

# ---------- 圆台后面的石阶 ----------
for r0, r1, z in ((5.02, 5.42, -.12), (5.42, 5.86, .03), (5.86, 6.6, .20)):
    lathe([(r0, WET - .05), (r0, z - .012), (r0 + .012, z), (r1, z), (r1, z - .1)], 'stone', 260, math.radians(12), math.radians(168))
    tube(arc(r0 + .006, z + .002, 12, 168), .0065, 'edge')
    tube(arc(r0 - .004, z - .075, 14, 166), .0045, 'ring2')

# ---------- 两边的大肋片 ----------
# 脚都落在座位最高一排的后面
L = [((112, 0), (246, 236), 25, 15, 6.5, 13.5), ((62, 0), (222, 226), 27, 14, 6.2, 13.5), ((8, 0), (196, 222), 28, 14, 5.9, 13.5), ((-60, 0), (170, 221), 30, 13, 5.6, 13.5),
     ((-150, 0), (142, 220), 32, 12, 5.3, 13.5), ((-280, 0), (112, 219), 34, 12, 5, 13.5), ((-470, 0), (80, 219), 36, 11, 4.8, 13.5), ((-760, 0), (46, 219), 38, 11, 4.6, 13.5)]
for (ux, uy), (lx, ly), wu, wl, du, dl in L:
    for s in (-1, 1):
        f = lambda x: CX + s * (CX - x)
        ex = 1.35
        x2, y2, d2 = lx + (ux - lx) * (1 + ex), ly + (uy - ly) * (1 + ex), max(2.6, dl + (du - dl) * (1 + ex * .55))          # 往画面上方接着伸
        rib((f(x2), y2, d2), (f(lx), ly, dl), wu * 1.25, wl * .92, .16)
for i in range(7):                                                       # 里面一排浅的，从圆台后面放射出来
    for s in (-1, 1):
        t = i / 6
        f = lambda x: CX + s * (CX - x)
        rib((f(356 - 122 * t), 140 + 44 * t, 21), (f(300 - 60 * t), 258 - 22 * t, 17), 27 - 6 * t, 9, .1, 'panel')

# 肋片的脚底下各有一个墩子，一直落进水里，不悬空
for feet, wide in (([(lx, ly, dl) for _, (lx, ly), _, _, _, dl in L], .30), ([(300 - 60 * i / 6, 258 - 22 * i / 6, 17) for i in range(7)], .24)):
    for x, y, d in feet:
        for s in (-1, 1):
            foot = P(CX + s * (CX - x), y, d)
            if foot.z < WET + .02: continue
            c, z1, z0 = Vector((foot.x, foot.y + .08, 0)), foot.z + .03, WET - .1
            ring = lambda k, z: [c + Vector((a * wide * k, b * wide * k, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            mesh('墩', ring(1.25, z0) + ring(.8, z1), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 'stone', bevel=.02)
            mesh('墩沿', ring(.86, z1 - .02) + ring(.86, z1 + .015), [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], 'edge')

# ---------- 正中的三角架、棕墙、柱 ----------
for s in (-1, 1):
    f = lambda x: CX + s * (CX - x)
    rib((f(507), -46, 20), (f(292), 262, 17.5), 24, 26, .5, 'panel')
    rib((f(519), -30, 20.4), (f(322), 262, 18), 9, 12, .3, 'web')
    mesh('青玻璃', [P(f(326), 262, 19.3), P(f(520), -34, 20.8), P(f(520), 60, 20.6), P(f(372), 262, 19.3)], [(0, 1, 2, 3)], 'glass')
    for k in range(1, 6): tube([P(f(326 + 194 * k / 6), 262 - 296 * k / 6, 19.2), P(f(372 + 148 * k / 6), 262 - 202 * k / 6, 19.2)], .012, 'edge')          # 玻璃上的格条
mesh('棕墙', [P(CX - 235, 262, 20.1), P(CX + 235, 262, 20.1), P(CX + 4, -40, 21.5), P(CX - 4, -40, 21.5)], [(0, 1, 2, 3)], 'wood')
for k in range(26):                                                      # 横板一块压着一块
    y0, y1 = 262 - k * 11, 262 - (k + 1) * 11 + 1.4
    w0, w1 = ((y + 40) / 302 * 232 for y in (y0, y1))
    if w1 < 8: break
    d0 = 19.95 + (262 - y0) / 302 * 1.4
    mesh('板', [P(CX - w0, y0, d0 - .07), P(CX + w0, y0, d0 - .07), P(CX + w1, y1, d0), P(CX - w1, y1, d0)], [(0, 1, 2, 3)], 'wood')
for x in (512, 541):
    a, b = P(x, 262, 18.6), P(x, -300, 18.6)
    bar(a, b, Vector((1, 0, 0)), Vector((0, 1, 0)), .27, .27, [(-.5, 0), (-.2, 0), (-.2, .06), (.2, .06), (.2, 0), (.5, 0), (.5, .3), (-.5, .3)], 'pillar')
    bar(a, b, Vector((1, 0, 0)), Vector((0, 1, 0)), .27, .27, [(-.05, .045), (.05, .045), (.05, .062), (-.05, .062)], 'edge', 0)

# ---------- 两边一排排弯下来的座：一排比一排低，前沿翻下来接到下一排，最前一排落进水里；沿上一道金 ----------
def seats(s):
    f = lambda x: CX + s * (CX - x)
    rows = []
    for i in range(16):
        q = i / 10
        d0 = 12.8 - 2.6 * q                                              # 最近的一排也离得远，底下才露得出水
        pts = [(-900 - 80 * q, 219 + 74 * q), (-300, 220 + 74 * q), (110 + 20 * q, 222 + 73 * q), (184 + 23 * q, 226 + 73 * q), (216 + 24 * q, 236 + 72 * q), (229 + 25 * q, 253 + 70 * q), (233 + 25 * q, 282 + 66 * q)]
        fine = np.array([[np.interp(u, [0, .12, .3, .5, .68, .85, 1], [p[j] for p in pts]) for j in (0, 1)] for u in np.linspace(0, 1, 90)])
        ker = np.ones(9) / 9
        fine = np.stack([np.convolve(np.pad(fine[:, j], 4, 'edge'), ker, 'valid') for j in (0, 1)], 1)
        rows.append([P(f(x), y, d0) for x, y in fine])
    for i, front in enumerate(rows):
        k = (12.8 - .26 * i) / 9
        back = [p + Vector((0, .80 * k, .02)) for p in front]
        drop = .46 * k
        lip = [Vector((p.x + s * .02, p.y + .05 * k, max(p.z - drop, WET - .1))) for p in front]
        n = len(front)
        mesh('座', front + back + lip, [(j, j + 1, n + j + 1, n + j) for j in range(n - 1)] + [(2 * n + j, 2 * n + j + 1, j + 1, j) for j in range(n - 1)], 'dark', True)
        tube([p + Vector((0, -.004, .004)) for p in front], .0058 * k, 'ring2')
        tube([p + Vector((0, -.002 + .02 * k, -.10 * k)) for p in front], .0032 * k, 'brass')


seats(1), seats(-1)

# ---------- 外面：远山、暮色 ----------
X = list(range(-1400, 2600, 30))
ridge = [150 + 9 * math.sin(x * .006) + 5 * math.sin(x * .017 + 1) + 2 * math.sin(x * .05) for x in X]
n = len(X)
mesh('山', [P(a, b, 90) for a, b in zip(X, ridge)] + [P(a, 240, 90) for a in X], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'hill')
w = bpy.data.worlds.new('天')
S.world = w
w.use_nodes = True
t = w.node_tree
g, sp, r = t.nodes.new('ShaderNodeTexCoord'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB')
t.links.new(g.outputs['Generated'], sp.inputs[0]), t.links.new(sp.outputs['Z'], r.inputs[0]), t.links.new(r.outputs[0], t.nodes['Background'].inputs[0])
e = r.color_ramp.elements
e[0].position, e[0].color = 0, rgb('#9aa79f')
e[1].position, e[1].color = .80, rgb('#16303c')
for at, c in ((.13, '#6d858c'), (.42, '#33545f')): e.new(at).color = rgb(c)
t.nodes['Background'].inputs[1].default_value = .62


# ---------- 灯：海图自己是主光，只照东西和倒影，镜头里看不见 ----------
def area(at, size, power, colour, aim=(0, 0, 0)):
    d = bpy.data.lights.new('灯', 'AREA')
    d.shape, d.size, d.energy, d.color = 'DISK', size, power, rgb(colour)[:3]
    o = bpy.data.objects.new('灯', d)
    o.location = at
    o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = o.visible_glossy = False
    S.collection.objects.link(o)


core = lathe([(0, .12), (2.0, .16), (2.7, .3), (2.2, 1.0), (.9, 1.6), (0, 1.8)], 'ring', 48)
core.visible_camera = core.visible_shadow = core.visible_glossy = False        # 倒影由网页画，这里只要它的光
core.data.materials[0] = Mat('海图的光', '#ffe9b8', .5, 0, 3.4, '#ffd894').m
area((0, -1.5, 5.5), 3, 260, '#ffd894')
area((-2.5, -6, 3.5), 2, 620, '#ffdfae', (-8, 0, 4)), area((2.5, -6, 3.5), 2, 620, '#ffdfae', (8, 0, 4))
area((0, 12, 9), 9, 760, '#9fc4d2'), area((0, 2, 12), 5, 420, '#ffe2ae', (0, 6, 4))
for s in (-1, 1): area((s * 1.5, -15.5, 1.6), 1.5, 520, '#f3dcae', (s * 7, -5, 4.5))          # 两边的大肋片朝着人的那一面
for s in (-1, 1): area((s * 8, -6, 6), 5, 420, '#a9cbd2', (s * 8, 0, 0)), area((s * 3.4, -1.5, 2.2), .8, 60, '#ffd894', (s * 6, -1, 0))          # 座位的面上：天光一层，海图的光擦过来一层

# ---------- 镜头 ----------
squash, lens, (left, top, right, bottom) = SHOTS[SHOT]
c = bpy.data.cameras.new('镜头')
o = bpy.data.objects.new('镜头', c)
S.collection.objects.link(o)
S.camera = o
if flat:
    up = math.asin(squash)
    away = math.cos(up) / lens * R                                       # 离盘心多远，近大远小才和海图一样
    o.location = (0, -away * math.cos(up), away * math.sin(up))
    o.rotation_euler = (math.pi / 2 - up, 0, 0)
    focal, middle = PX * away / R, 0.
else:
    o.location = (0, -D, HE)
    o.rotation_euler = (math.pi / 2, 0, 0)
    focal, middle = PX * D / R, -(268 - HY) / (F * R / D)                # 镜头平着看，盘心在画面中线下面这么多个半径
W, H = round((right - left) * PX), round((bottom - top) * PX)
c.sensor_fit, c.sensor_width, c.lens = 'HORIZONTAL', 36, focal / W * 36
c.shift_x, c.shift_y = (left + right) / 2 * PX / W, (middle - (top + bottom) / 2) * PX / W
c.clip_end = 400
S.render.resolution_x, S.render.resolution_y = W, H
S.render.engine = 'CYCLES'
S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces = SAMPLES, True, 7
S.cycles.sample_clamp_indirect = 6
try:
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'
    p.get_devices()
    for d in p.devices: d.use = True
    S.cycles.device = 'GPU'
except Exception as error: print('用处理器渲', error)
S.view_settings.view_transform = 'Raw'
S.render.image_settings.file_format, S.render.image_settings.color_depth = 'OPEN_EXR', '16'
OUT.mkdir(parents=True, exist_ok=True)
S.render.filepath = str(OUT / f'{SHOT}.exr')
bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio                                               # 上色用的 python 读不了 exr，转一份
np.save(OUT / f'{SHOT}.npy', oiio.ImageBuf(str(OUT / f'{SHOT}.exr')).get_pixels(oiio.HALF)[..., :3])
# 哪里是水：别的东西全黑，水全白，再拍一张小的
black, white = Mat('黑', '#000000', 1.).m, Mat('白', '#000000', 1., 0, 1., '#ffffff').m
wets = M['water']
for ob in S.objects:
    if ob.type not in ('MESH', 'CURVE'):
        if ob.type == 'LIGHT': ob.hide_render = True
        continue
    for i, slot in enumerate(ob.data.materials): ob.data.materials[i] = white if slot == wets else black
for m in (black, white): m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
t.nodes['Background'].inputs[1].default_value = 0
core.hide_render = True
S.cycles.samples, S.cycles.use_denoising, S.cycles.max_bounces = 24, False, 0
S.render.resolution_percentage = 34
S.render.image_settings.file_format, S.render.image_settings.color_mode, S.render.image_settings.color_depth = 'PNG', 'BW', '8'
S.render.filepath = str(OUT / f'{SHOT}_wet.png')
bpy.ops.render.render(write_still=True)
(OUT / f'{SHOT}.json').write_text(json.dumps(dict(flat=squash, lens=lens, box=[left, top, right, bottom], size=[W, H])))
print('出图', SHOT, W, H)
