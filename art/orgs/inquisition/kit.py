"""审判庭几样东西的模型，hall.py、things.py 共用。
提灯照愚人号先导 PV 1:16.4、0:52.4 和 Avg_27_i31（达里奥提着的那盏）：黑铁座外扩，座上一圈镂空的花体；座沿伸出一圈箭头样的小爪托住玻璃；锥形玻璃罩下宽上窄；
两根铁丝交叉绕在罩外，一道横箍；两根扁的侧臂往上收；顶盖鼓起，刻着叶子样的镂空，下沿一排散热孔；两只耳朵挂着提梁。"""
import bpy, math
from mathutils import Vector

def mat(name, colour, rough=.7, metal=0., glow=None, power=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = (*glow, 1); b.inputs['Emission Strength'].default_value = power
    return m
def worn(m, scale=9., dark=(.012, .011, .013), light=(.055, .050, .058), rust=(.10, .045, .025), bump=.25, dent=.01, rusty=.5):
    """用旧的铁：大块深浅、星星点点的锈、棱角磨亮。按物体自己的坐标铺"""
    t = m.node_tree; N = t.nodes.new; link = t.links.new; b = t.nodes['Principled BSDF']; tc = N('ShaderNodeTexCoord')
    def noise(k, detail, rough, at=0.): mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (at, at, at); link(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale * k; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; link(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def ramp(v, a, ca, c, cc): r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = a, c; e[0].color, e[1].color = (*ca, 1), (*cc, 1); link(v, r.inputs[0]); return r.outputs[0]
    def blend(f, p, q): x = N('ShaderNodeMix', ); x.data_type = 'RGBA'; link(f, x.inputs[0]); link(p, x.inputs[6]) if hasattr(p, 'links') else setattr(x.inputs[6], 'default_value', (*p, 1)); link(q, x.inputs[7]) if hasattr(q, 'links') else setattr(x.inputs[7], 'default_value', (*q, 1)); return x.outputs[2]
    body = ramp(noise(1, 9, .66), .30, dark, .72, light); spot = ramp(noise(2.3, 10, .72, 3.), .74 - .22 * rusty, (0, 0, 0), .84 - .16 * rusty, (1, 1, 1)); c = blend(spot, body, rust)
    geo = N('ShaderNodeNewGeometry'); rub = ramp(geo.outputs['Pointiness'], .515, (0, 0, 0), .60, (.55, .55, .55)); c = blend(rub, c, (.24, .215, .235)); link(c, b.inputs['Base Color'])
    link(ramp(noise(3.1, 8, .7, 7.), .3, (.30, .30, .30), .75, (.68, .68, .68)), b.inputs['Roughness'])
    u = N('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = dent; link(noise(4.2, 9, .74, 1.), u.inputs['Height']); link(u.outputs[0], b.inputs['Normal']); return m

def put(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o
def box(at, size, m, turn=(0, 0, 0), round_=0.):
    a, b, c = (q / 2 for q in size); V = [(a * (1 if i & 1 else -1), b * (1 if i & 2 else -1), c * (1 if i & 4 else -1)) for i in range(8)]
    me = bpy.data.meshes.new('box'); me.from_pydata(V, [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); me.materials.append(m); o = bpy.data.objects.new('box', me); o.location = at; o.rotation_euler = turn; bpy.context.scene.collection.objects.link(o)
    if round_: b = o.modifiers.new('b', 'BEVEL'); b.width = round_; b.segments = 2
    return o
def ball(at, r, m, n=16):
    return lathe(at, [(r * math.sin(math.pi * i / (n // 2)), -r * math.cos(math.pi * i / (n // 2))) for i in range(n // 2 + 1)], m, n)
def boxes(items, m):
    """一大批同料子的方块并成一个网格：[(中心, 尺寸, 绕 y 转多少), …]，比一个个加快得多"""
    V, F = [], []
    for (x, y, z), (a, b, c), t in items:
        k = len(V); s, q = math.sin(t), math.cos(t)
        for i in range(8): p, r, u = (a / 2 * (1 if i & 1 else -1)), (b / 2 * (1 if i & 2 else -1)), (c / 2 * (1 if i & 4 else -1)); V.append((x + p * q + u * s, y + r, z - p * s + u * q))
        F += [(k, k + 2, k + 3, k + 1), (k + 4, k + 5, k + 7, k + 6), (k, k + 1, k + 5, k + 4), (k + 2, k + 6, k + 7, k + 3), (k, k + 4, k + 6, k + 2), (k + 1, k + 3, k + 7, k + 5)]
    me = bpy.data.meshes.new('boxes'); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new('boxes', me); bpy.context.scene.collection.objects.link(o); return o
def rod(points, r, m, smooth=False, flat=1., res=3):
    c = bpy.data.curves.new('rod', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    for line in (points if isinstance(points[0][0], (tuple, list, Vector)) else [points]):
        if smooth: s = c.splines.new('NURBS'); s.points.add(len(line) - 1); s.use_endpoint_u = True; s.order_u = 3; c.resolution_u = 10
        else: s = c.splines.new('POLY'); s.points.add(len(line) - 1)
        for p, q in zip(s.points, line): p.co = (*q, 1)
    o = bpy.data.objects.new('rod', c); c.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def ring(at, R, r, m, turn=(0, 0, 0), stretch=(1, 1, 1), n=32):
    k = 10; V = [((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)) for u in (2 * math.pi * i / n for i in range(n)) for v in (2 * math.pi * j / k for j in range(k))]
    me = bpy.data.meshes.new('ring'); me.from_pydata(V, [], [(i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new('ring', me); o.location = at; o.rotation_euler = turn; o.scale = stretch; bpy.context.scene.collection.objects.link(o); return o
def lathe(at, profile, m, n=64, soft=0.):
    """把一条轮廓 [(半径, 高)…] 转一圈。soft 是把硬棱磨圆多少"""
    x, y, z = at; V = []; F = []; k = len(profile)
    for i in range(n): a = 2 * math.pi * i / n; V += [(r * math.cos(a), r * math.sin(a), h) for r, h in profile]
    for i in range(n):
        for j in range(k - 1): F.append((i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1))
    me = bpy.data.meshes.new('lathe'); me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new('lathe', me); o.location = at; bpy.context.scene.collection.objects.link(o)
    for f in me.polygons: f.use_smooth = True
    if soft: b = o.modifiers.new('b', 'BEVEL'); b.width = soft; b.segments = 3; b.limit_method = 'ANGLE'; b.angle_limit = .5
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = .8
    return o

GLASS = [(.148, .190), (.160, .205), (.166, .235), (.165, .285), (.158, .350), (.147, .430), (.135, .510), (.126, .570), (.122, .600)]
def glass_r(h):
    for (a, p), (b, q) in zip(GLASS, GLASS[1:]):
        if p <= h <= q: return a + (b - a) * (h - p) / (q - p)
    return GLASS[0][0] if h < GLASS[0][1] else GLASS[-1][0]

# 座上那一圈花体，六个笔画样的图案轮着排（照 PV 1:16.4 的感觉画的弯钩，不是哪种文字）。x 是绕着走的宽，y 是高，都在 -1 到 1
SCRIPT = [[[(-.7, -.8), (-.7, .3), (-.2, .9), (.4, .6), (.2, .1), (-.3, .2)], [(.1, .1), (.6, -.3), (.8, -.9)]], [[(0, .95), (-.55, .2), (0, -.35), (.55, .2), (0, .95)], [(0, -.35), (0, -.95)]], [[(-.8, .7), (-.2, .9), (-.1, .2), (-.7, -.2), (-.4, -.9), (.3, -.7)], [(.2, .8), (.7, .4), (.4, -.2), (.8, -.8)]],
          [[(-.6, .9), (-.6, -.9)], [(-.6, .1), (.1, .3), (.6, .9)], [(-.1, .2), (.3, -.5), (.8, -.8)]], [[(-.8, -.6), (-.2, -.9), (.1, -.2), (-.3, .5), (.2, .95), (.8, .6)], [(.5, -.1), (.8, -.6), (.5, -.95)]], [[(0, .95), (0, -.95)], [(-.6, .35), (0, .1), (.6, .35)], [(-.45, -.45), (0, -.2), (.45, -.45)]]]

def lantern(at, s, iron, edge, glass, flame, fine=True, pierced=None):
    """座底在 at，整体按 s 放大（顶盖到 .83，提梁到 1.05）。返回（玻璃罩，火，挡在玻璃前面的铁件）。pierced 是镂空处透出来的光，不给就用铁的亮边代替"""
    lace = pierced or edge
    x, y, z = at; P = lambda px, py, pz: (x + px * s, y + py * s, z + pz * s); T = lambda prof: [(r * s, h * s) for r, h in prof]; bars = []
    lathe(at, T([(0, 0), (.206, 0), (.218, .006), (.222, .018), (.214, .032), (.196, .044), (.182, .058), (.174, .074), (.172, .088)]), iron, soft=.004 * s)                       # 座：外扩的底盘
    lathe(at, T([(.172, .088), (.182, .092), (.184, .100), (.176, .106), (.176, .160), (.186, .166), (.188, .176), (.180, .184), (.164, .190), (.0, .190)]), iron, soft=.003 * s)     # 刻花的那一圈
    g = lathe(at, T(GLASS), glass); g.visible_shadow = False
    lathe(at, T([(.118, .592), (.140, .596), (.146, .604), (.144, .616), (.134, .624), (.134, .652), (.150, .660), (.160, .672), (.158, .684), (.140, .694), (.128, .706), (.122, .722), (.116, .742), (.098, .764), (.070, .782), (.042, .792), (.026, .797), (.020, .806), (.024, .816), (.018, .828), (0, .832)]), iron, soft=.003 * s)          # 顶盖
    for h, r in ((.100, .185), (.170, .189), (.606, .146), (.676, .161)): ring(P(0, 0, h), r * s, .0045 * s, edge, n=64)
    for q in (-1, 1):                                   # 扁的侧臂：从座上外撑，直直往上收，到顶盖下面拐进去
        o = rod([P(q * .165, 0, .070), P(q * .222, 0, .082), P(q * .252, 0, .125), P(q * .256, 0, .20), P(q * .244, 0, .36), P(q * .226, 0, .56), P(q * .214, 0, .650), P(q * .186, 0, .684), P(q * .13, 0, .690)], .0155 * s, iron, True); o.data.extrude = .012 * s
        for h, r in ((.205, .256), (.555, .227)): box(P(q * r, 0, h), (.040 * s, .052 * s, .018 * s), edge, (0, q * -.09, 0))          # 侧臂上的箍
        ring(P(q * .214, 0, .688), .019 * s, .0055 * s, edge, (math.pi / 2, 0, 0), n=20); rod([P(q * .196, 0, .688), P(q * .160, 0, .682)], .008 * s, edge)
    rod([P(q * w, 0, h) for q, w, h in [(-1, .214, .670), (-1, .217, .74), (-1, .200, .84), (-1, .160, .93), (-1, .10, 1.0), (-1, .045, 1.030), (1, .0, 1.036), (1, .045, 1.030), (1, .10, 1.0), (1, .160, .93), (1, .200, .84), (1, .217, .74), (1, .214, .670)]], .0072 * s, edge, True)
    rod([P(-.052, 0, 1.030), P(-.025, 0, 1.036), P(.025, 0, 1.036), P(.052, 0, 1.030)], .013 * s, iron, True)          # 提梁中间的握把
    for turn in (-1, 1):                                # 两根交叉的铁丝，上头挂在顶盖底下，下头收到横箍上，一根压着另一根
        bars.append(rod([P((glass_r(h) + d) * math.sin(b), -(glass_r(h) + d) * math.cos(b), h) for h, b, d in [(.262 + .322 * i / 30, turn * (-1.40 + 2.8 * (i / 30)), .009 + (.007 if turn > 0 else 0) * math.sin(math.pi * i / 30)) for i in range(31)]], .0058 * s, iron))
    for h, r in ((.262, .0062), (.584, .0055)): bars.append(ring(P(0, 0, h), (glass_r(h) + .008) * s, r * s, iron, n=64))
    n = 8
    for i in range(n):                                  # 座沿的小爪，尖头像箭镞，扶着玻璃
        b = 2 * math.pi * (i + .5) / n; c, k = math.sin(b), -math.cos(b); r0, r1 = .170, glass_r(.25) + .008
        bars.append(rod([P(c * .178, k * .178, .172), P(c * r0 * 1.03, k * r0 * 1.03, .20), P(c * r1, k * r1, .250)], .0052 * s, edge))
        bars.append(boxes([((0, 0, 0), (.020 * s, .006 * s, .020 * s), math.pi / 4)], edge)); bars[-1].location = P(c * r1, k * r1, .262); bars[-1].rotation_euler = (0, 0, b); bars[-1].scale = (.8, 1, 1.5)
    if fine:
        for i in range(12):                             # 座上的花体
            b = 2 * math.pi * i / 12; R = .1775
            for line in SCRIPT[i % 6]: q = [(b + u * .165, .133 + v * .0185) for u, v in line]; rod([P(R * math.sin(d), -R * math.cos(d), h) for d, h in q], (.0042 if pierced else .0034) * s, lace, len(q) > 2)
        for i in range(10):                             # 顶盖下沿一排散热孔
            b = 2 * math.pi * (i + .5) / 10; o = box(P(.1335 * math.sin(b), -.1335 * math.cos(b), .638), (.026 * s, .006 * s, .013 * s), pierced or mat_dark(), (0, 0, b))
        for i in range(8):                              # 顶盖上的叶子，中间一道筋
            b = 2 * math.pi * i / 8; prof = lambda h: .160 - (.044 if h > .72 else .044 * max(0, (h - .684) / .036)) - max(0, h - .742) * 1.05
            for side in (-1, 1): rod([P(prof(h) * math.sin(b + side * w) * 1.012, -prof(h) * math.cos(b + side * w) * 1.012, h) for h, w in ((.692, .0), (.706, .20), (.728, .24), (.750, .15), (.770, .0))], .0030 * s, edge, True)
    f = lathe(P(0, 0, .205), T([(0, 0), (.020, .010), (.030, .034), (.027, .062), (.016, .094), (.006, .124), (0, .140)]), flame, 24); f.visible_shadow = False
    rod([P(0, 0, .188), P(0, 0, .212)], .016 * s, iron)          # 灯芯座
    return g, f, bars
def mat_dark():
    return bpy.data.materials.get('hole') or mat('hole', (.004, .004, .005), 1.)

def rapier(foot, head, steel, iron, grip, fat=1.):
    """靠着墙的刺剑：foot 剑尖，head 剑首。护手照 愚人号_随身背包_10.png：两道斜着套在一起的环，一根弯的护指，直的横档，缠了绳的圆剑首"""
    b, e = Vector(foot), Vector(head); u = (e - b).normalized(); L = (e - b).length; at = lambda k, side=0., out=0.: b + u * L * k + across * side + face * out
    across = u.cross(Vector((0, -1, 0))).normalized(); face = across.cross(u).normalized(); face = face if face.y < 0 else -face
    turn = u.to_track_quat('Z', 'Y').to_euler(); T = lambda *q: [tuple(at(*p)) for p in q]
    V = []; me = bpy.data.meshes.new('blade'); K = 12                      # 剑身：菱形截面，往尖上收
    for i in range(K + 1): k = .74 * i / K; w = .020 * fat * min(1, .22 + k * 1.6); V += [tuple(at(k, w)), tuple(at(k, 0, .007)), tuple(at(k, -w)), tuple(at(k, 0, -.007))]
    me.from_pydata(V, [], [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(K) for j in range(4)]); me.materials.append(steel); o = bpy.data.objects.new('blade', me); bpy.context.scene.collection.objects.link(o)
    rod(T((.745,), (.80,), (.90,), (.955,)), .0165 * fat, grip, True); rod(T((.735,), (.765,)), .020 * fat, iron)
    ball(tuple(at(.975)), .034 * fat, steel, 24)
    rod(T((.76, .19), (.76, -.19)), .0095 * fat, steel); [ring(tuple(at(.76, q * .195)), .012 * fat, .007 * fat, steel, turn, n=14) for q in (-1, 1)]
    for r, k, tilt in ((.105, .735, .35), (.078, .69, .30)):          # 两道环，朝外斜着，正面看是扁的椭圆
        o = ring(tuple(at(k, 0, .02)), r, .0068 * fat, steel, n=40); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (u * math.cos(tilt) + face * math.sin(tilt)).to_track_quat('Z', 'Y')
    rod(T((.70, .075, .05), (.76, .12, .06), (.86, .115, .05), (.94, .06, .02), (.962, .012)), .0062 * fat, steel, True); rod(T((.735, -.10, .02), (.70, -.06, .06), (.68, .0, .07), (.70, .06, .05)), .0055 * fat, steel, True)
