"""吊着的钢牌：厚钢板切成六边形，外圈一道凸起的红漆边，磕掉漆的地方露铁；里面一圈暗钢压条，六只螺栓；顶上焊一只吊耳，卸扣、花篮螺丝、吊杆依次接上去。range2.py 在靶场里摆它，光是同一套。"""
import math, random
from mathutils import Vector
import kit2 as K
from kit2 import M, add, box, rod, tube
T6 = [(math.sin(i * math.pi / 3), math.cos(i * math.pi / 3)) for i in range(6)]
def materials():
    if 'plate red' in M: return
    K.armour('plate red', '#4f0d0c', '#921d16', '#b9b6ae', '#2c0f0a'); K.armour('plate steel', '#1f2223', '#383c3e', '#9ea1a0', '#33241c', rough=.44, spec=.45); K.armour('plate back', '#111314', '#1c2021', '#5d6060', '#1f1713', rough=.6); K.armour('lug', '#4d4f4e', '#767876', '#c9c9c2', '#4a2f20', rough=.36, spec=.5)
def ring(m, c, prof, bev=0.):
    """六边形的一圈，prof 是截面（半径，离墙多远；负的朝镜头），首尾接起来"""
    k = len(prof); vs = [(c.x + r * a, c.y + y, c.z + r * b) for r, y in prof for a, b in T6]; fs = [(j * 6 + i, j * 6 + (i + 1) % 6, ((j + 1) % k) * 6 + (i + 1) % 6, ((j + 1) % k) * 6 + i) for j in range(k) for i in range(6)]; return add(m, vs, fs, bev, seg=3)
def bolt(m, c, r, h):
    """朝镜头的六角螺栓，底下一只垫圈"""
    a = random.Random(round(c.x * 97 + c.z * 31)).uniform(0, 1); P = [(math.cos(a + i * math.pi / 3), math.sin(a + i * math.pi / 3)) for i in range(6)]; q = [(math.cos(i * math.pi / 10), math.sin(i * math.pi / 10)) for i in range(20)]
    add(m, [(c.x + s * r * 1.45 * x, c.y - y, c.z + s * r * 1.45 * z) for s, y in ((1, 0), (1, h * .22), (.94, h * .30)) for x, z in q], [(j * 20 + i, j * 20 + (i + 1) % 20, j * 20 + 20 + (i + 1) % 20, j * 20 + 20 + i) for j in (0, 1) for i in range(20)] + [tuple(range(40, 60))])
    add(m, [(c.x + s * r * x, c.y - y, c.z + s * r * z) for s, y in ((1, h * .25), (1, h * .85), (.80, h)) for x, z in P], [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in (0, 1) for i in range(6)] + [tuple(range(12, 18))])
def plate(c, s, i, top):
    """c 是牌子正中，s 是头像多宽（米），top 是吊杆通到多高"""
    materials(); c = Vector(c); d = s * .085; f = s * .739; W = Vector
    ring('plate red', c, [(f, d), (f, -d * .25), (f - s * .012, -d * .62), (s * .668, -d * .62), (s * .654, -d * .30), (s * .654, d)], s * .006)          # 红边：厚，外沿倒了角
    ring('plate steel', c, [(s * .656, d), (s * .656, -d * .02), (s * .590, -d * .02), (s * .578, d * .45), (s * .578, d)], s * .003)          # 暗钢压条，往里斜进去
    add('plate back', [(c.x + s * .60 * a, c.y + d * .5, c.z + s * .60 * b) for a, b in T6], [tuple(range(6))])
    for a, b in T6: bolt('lug', c + W((a * s * .623, -d * .02, b * s * .623)), s * .0125, s * .020)
    # 顶上：吊耳、卸扣、花篮螺丝、吊杆
    z = c.z + f; e = s * .062; y = c.y; k = 14; hole = z + e * .95
    prof = [(-e * 1.25, z - e * .75), (-e * .92, hole)] + [(e * .92 * math.cos(math.pi - math.pi * j / k), hole + e * .92 * math.sin(math.pi * j / k)) for j in range(1, k)] + [(e * .92, hole), (e * 1.25, z - e * .75)]; inner = [(e * .42 * math.cos(2 * math.pi * j / 20), hole + e * .42 * math.sin(2 * math.pi * j / 20)) for j in range(20)]
    import bpy
    q = bpy.data.curves.new('耳', 'CURVE'); q.dimensions = '2D'; q.fill_mode = 'BOTH'; q.extrude = e * .26; q.bevel_depth = e * .06; q.bevel_resolution = 2
    for P in (prof, inner): sp = q.splines.new('POLY'); sp.points.add(len(P) - 1); [setattr(sp.points[j], 'co', (c.x + p[0], p[1], 0, 1)) for j, p in enumerate(P)]; sp.use_cyclic_u = True
    q.materials.append(M['lug']); o = bpy.data.objects.new('耳', q); o.rotation_euler = (math.pi / 2, 0, 0); o.location.y = y; K.col.objects.link(o)
    h = hole; R = e * .78; top_ = h + e * 2.05; tube('lug', [(c.x - R, y, h - e * .12), (c.x - R, y, h + e * .9)] + [(c.x - R * math.cos(math.pi * j / 12), y, h + e * .9 + R * 1.15 * math.sin(math.pi * j / 12)) for j in range(1, 12)] + [(c.x + R, y, h + e * .9), (c.x + R, y, h - e * .12)], e * .20, 12)          # 卸扣
    rod('lug', (c.x - R * 1.55, y, h), (c.x + R * 1.42, y, h), e * .23, 14); rod('plate steel', (c.x - R * 1.62, y, h), (c.x - R * 1.36, y, h), e * .40, 6)          # 穿过吊耳的销子
    a = top_ - e * .30; rod('lug', (c.x, y, a - e * .15), (c.x, y, a + e * .55), e * .30, 16); b = a + e * .55; [rod('lug', (c.x + g * e * .40, y, b), (c.x + g * e * .40, y, b + e * 2.7), e * .15, 10) for g in (-1, 1)]; [rod('lug', (c.x, y, u), (c.x, y, u + e * .42), e * .56, 6) for u in (b, b + e * 2.4)]; rod('plate steel', (c.x, y, b), (c.x, y, b + e * 2.7), e * .16, 10)          # 花篮螺丝
    rod('plate steel', (c.x, y, b + e * 2.7), (c.x, y, top), .031, 14); rod('lug', (c.x, y, b + e * 2.82), (c.x, y, b + e * 3.1), e * .32, 6)

# ---------- 顶梁：工字钢，每个人的吊杆上头一只抱住下翼缘的滑车 ----------
def girder(x0, x1, y, z, hung):
    """z 是梁的下沿；hung 是每根吊杆的横坐标"""
    from kit2 import across, ibeam, many, studs
    materials(); H = .60; across('beam', [(y + a, b) for a, b in ibeam(0, z + H, .44, H, .05, .065)], x0, x1, .008); many('beam', [(x, x + .05, y - .20, y - .02, z + .065, z + H - .065) for x in [x0 + 1.7 * j for j in range(int((x1 - x0) / 1.7))]], .006); studs('lug', [(x, y - .16, z) for x in [x0 + .425 * j for j in range(int((x1 - x0) / .425))]], (0, 0, -1), .022, .022)
    for x in hung:
        for s in (-1, 1): box('lug', x - .17, x + .17, y + s * .24 - .018, y + s * .24 + .018, z - .24, z + .22, .008); [rod('plate steel', (x + q, y + s * .07, z + .115), (x + q, y + s * .22, z + .115), .055, 20) for q in (-.10, .10)]; [bolt('lug', Vector((x + q, y - .262, z + .115)), .026, .03) for q in (-.10, .10)] if s < 0 else None
        rod('lug', (x, y - .30, z - .15), (x, y + .30, z - .15), .040, 16); bolt('plate steel', Vector((x, y - .28, z - .15)), .040, .05); rod('lug', (x, y, z - .15), (x, y, z - .32), .052, 14)
# ---------- 射击台：镜头跟前这一排，上面放着弹药箱、弹匣、耳罩和几枚弹壳 ----------
def round_(m1, m2, r=.0062, l=.045):
    a = K.turned(m1, (0, 0, 0), [(r * .96, 0), (r, l * .03), (r * .82, l * .07), (r, l * .11), (r * .97, l * .72), (r * .66, l * .82), (r * .64, l * .95)], 16); b = K.turned(m2, (0, 0, 0), [(r * .62, l * .93), (r * .62, l * 1.02), (r * .50, l * 1.17), (r * .22, l * 1.32), (r * .04, l * 1.36)], 16); return [a, b]
def tin(at, rot, decal, lid=True):
    """钢皮弹药箱：两道压筋、翻边的盖、前面的搭扣、提手；正面喷着 BS"""
    from kit2 import many
    w, d, h = .145, .075, .185; o = []
    if lid: o.append(box('tin', -w, w, -d, d, 0, h, .006))
    else: o += [box('tin', -w, w, -d, -d + .006, 0, h, .002), box('tin', -w, w, d - .006, d, 0, h, .002), box('tin', -w, -w + .006, -d, d, 0, h, .002), box('tin', w - .006, w, -d, d, 0, h, .002), box('tin', -w, w, -d, d, 0, .02, 0), add('tin', [(-w - .004, -d - .004, h), (w + .004, -d - .004, h), (w + .004, d + .004, h), (-w - .004, d + .004, h), (-w + .008, -d + .008, h + .002), (w - .008, -d + .008, h + .002), (w - .008, d - .008, h + .002), (-w + .008, d - .008, h + .002)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])]
    o.append(many('tin', [(-w - .003, w + .003, -d - .003, d + .003, z, z + .008) for z in (.018, h - .045)], .003))
    if lid:
        o += [box('tin', -w - .006, w + .006, -d - .006, d + .006, h - .020, h + .012, .006), box('tin', -w + .02, w - .02, -d + .015, d - .015, h + .012, h + .017, .004), tube('lug', [(-.055, 0, h + .015), (-.055, 0, h + .032), (-.045, 0, h + .040), (.045, 0, h + .040), (.055, 0, h + .032), (.055, 0, h + .015)], .0045, 10), box('lug', w + .004, w + .012, -.022, .022, h - .085, h + .002, .003)]; o += [tube('lug', [(w + .014, -.018, h - .03), (w + .018, -.018, h - .075), (w + .018, .018, h - .075), (w + .014, .018, h - .03)], .003, 8)]
    k = add(decal, [(-.082, -d - .0012, .046), (.082, -d - .0012, .046), (.082, -d - .0012, .046 + .0955), (-.082, -d - .0012, .046 + .0955)], [(0, 1, 2, 3)], uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.append(k); K.place(o, at, rot); return o
def muffs(at, rot):
    """射击耳罩：两只壳、一圈软垫、一道头梁，侧着搁在台面上"""
    from mathutils import Matrix
    o = []
    for s in (-1, 1):
        cup = [K.turned('shell', (0, 0, 0), [(.030, -.001), (.040, .004), (.043, .016), (.039, .030), (.026, .038), (.008, .040)], 32), K.turned('rubber', (0, 0, 0), [(.026, -.020), (.040, -.019), (.044, -.010), (.042, 0), (.030, .001)], 32), K.turned('lug', (0, 0, 0), [(.012, .039), (.012, .043), (.006, .044)], 20)]
        T = Matrix.Translation((s * .062, 0, .046)) @ Matrix.Rotation(math.radians(90 * s), 4, 'Y') @ Matrix.Diagonal((1.0, 1.22, 1, 1))
        for q in cup: q.matrix_world = T
        o += cup + [tube('lug', [(s * .100, 0, .046), (s * .106, .030, .046), (s * .104, .070, .044)], .0028, 8)]
    arc = [(.104 * math.cos(t), .070 + .100 * math.sin(t), .044 - .014 * math.sin(t)) for t in [math.pi * j / 28 for j in range(29)]]; o += [tube('shell', arc, .0085, 12), tube('rubber', arc[6:-6], .0125, 12)]; K.place(o, at, rot); return o
def bench(z0, y0, y1, px, seed=4):
    """px(底稿横坐标, 深) 换成米"""
    from kit2 import many, studs
    import bpy
    r = random.Random(seed); materials(); K.armour('bench', '#25272a', '#404446', '#a3a5a2', '#33251c', rough=.40, spec=.45); K.armour('tin', '#1d211c', '#30352c', '#8c8d84', '#33231a', rough=.44, spec=.4); K.flat('shell', '#2a2e26', .5); K.flat('mag', '#171819', .42); n = K.N('copper'); n.done('#a8603a', .24, 1., edge=0); mark = K.N('decal'); t = mark.new('ShaderNodeTexImage', extension='CLIP'); import pathlib; t.image = bpy.data.images.load(str(pathlib.Path(__file__).resolve().parent / 'out/bs.png')); t.image.colorspace_settings.name = 'Non-Color'; mark.link(mark.vec(mark.u, mark.v), t.inputs[0]); mark.done('#d9c23a', .5, edge=0); mark.link(t.outputs[0], mark.b.inputs['Alpha'])
    X0, X1 = -9, 9; box('bench', X0, X1, y0, y1, z0 - .045, z0, .010); box('bench', X0, X1, y1 - .035, y1, z0, z0 + .030, .008); box('bench', X0, X1, y0 + .05, y1, z0 - 1.2, z0 - .045, .01); many('bench', [(x, x + .05, y0 + .010, y0 + .055, z0 - 1.2, z0 - .05) for x in [X0 + .62 * j for j in range(30)]], .006); studs('lug', [(x + .025, y0 + .010, z) for x in [X0 + .62 * j for j in range(30)] for z in (z0 - .085, z0 - .19)], (0, -1, 0), .0075, .006); studs('lug', [(x, y1 - .018, z0 + .030) for x in [X0 + .31 * j for j in range(59)]], (0, 0, 1), .006, .005)
    ym = (y0 + y1) / 2; tin((px(905, ym), ym + .055, z0), .16, 'decal'); a = tin((px(1010, ym), ym + .035, z0), -.24, 'decal', lid=False); base = round_('brass', 'copper'); [setattr(q, 'location', (0, 0, -9)) for q in base]
    def shot(loc, rx, rz, both=True):
        for q in base if both else base[:1]: c = q.copy(); c.location = loc; c.rotation_euler = (rx, 0, rz); c.scale = (1.25,) * 3; K.col.objects.link(c)
    for _ in range(230): u, v = r.uniform(-.098, .098), r.uniform(-.036, .036); q = -.24; h = .160 + .030 * (1 - (u / .11) ** 2) * (1 - (v / .045) ** 2) + r.uniform(-.014, .006); shot((px(1010, ym) + u * math.cos(q) - v * math.sin(q), ym + .035 + u * math.sin(q) + v * math.cos(q), z0 + h), math.pi / 2 + r.uniform(-.30, .30), q + r.choice((1, -1)) * math.pi / 2 + r.gauss(0, .55) if abs(u) > .06 else r.uniform(0, 6.28))
    for _ in range(26): x = px(r.choice((760, 830, 1085, 1130, 1180, 600)) + r.gauss(0, 26), ym); shot((x, r.uniform(y0 + .03, y1 - .07), z0 + .0062 * 1.25), math.pi / 2, r.uniform(0, 6.28), r.random() < .45)
    muffs((px(1215, ym), ym - .05, z0), .5); K.place([box('mag', -.105, .105, -.031, .031, 0, .024, .004), many('mag', [(-.10 + .022 * j, -.090 + .022 * j, -.0325, .0325, .004, .020) for j in range(8)], .001), box('lug', .100, .112, -.027, .027, .004, .020, .002)], (px(770, ym) - .02, ym - .03, z0), .35); K.place([box('mag', -.105, .105, -.031, .031, 0, .024, .004), many('mag', [(-.10 + .022 * j, -.090 + .022 * j, -.0325, .0325, .004, .020) for j in range(8)], .001)], (px(800, ym), ym + .055, z0), -.16)
