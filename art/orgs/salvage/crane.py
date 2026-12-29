"""起重机环，第二版（2026-12-29）：大桥、桥墩、双臂起重机，从正上方带一点透视地拍。
样子照《昨日海》PV 0:31.2（近看）和 1:32.4（俯看）：臂是两片青色的长甲板夹一条走缆绳的深槽，棱上是金的；桥面两侧有往外鼓的弧形栏杆，
朝里一侧有一排拱顶和一片往水里斜下去的长条格栅。位置读 out/places.json（先跑 places.mjs）。

用法：SCRIPT=crane.py sky.sh <wide|long|tall> <base|arms|shade|shade-arms|water|water-arms> 输出.png [--w 3600] [--samples 128]
  base        桥和朝外的臂，带透明，没有影子
  arms        只有朝里的臂，界面里要一条条收短
  shade       桥和朝外的臂落在水面上的影子（白是照得到，黑是照不到）
  shade-arms  朝里的臂的影子
  water       桥墩在水面上占哪几块（白），给水面画浪花和水纹用；water-arms 是吊缆入水的地方
"""
import json, math, pathlib, sys
import bpy, bmesh, numpy as np

a = sys.argv[sys.argv.index('--') + 1:]
mode, what, out = a[:3]
opt = lambda n, d: type(d)(a[a.index('--' + n) + 1]) if '--' + n in a else d
HERE = pathlib.Path(__file__).resolve().parent
P = json.load(open(HERE / 'out/places.json'))[mode]
SW, SH = P['size']
K = P['k']
MARGIN = 1.24                     # 图比版面大多少，和 salvage.js 的 RING 一致
DECK = .47 * K                    # 桥面多高。镜头按这个高度对准版面，所以桥面上的字不会歪
HIGH = 17.0                       # 镜头离桥面多高：越低透视越重
SUN = (48, 47)                    # 太阳在哪个方向、多高（度）。和云的光同一边
rng = np.random.default_rng(7)
pi = math.pi

# ---------- 场景、镜头、光 ----------

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
cy = sc.cycles
cy.samples = opt('samples', 128)
cy.use_denoising = True
cy.max_bounces = 8
crop = opt('crop', '')
if crop:
    r_ = sc.render; r_.use_border = r_.use_crop_to_border = True
    r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = map(float, crop.split(','))
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'METAL'
prefs.get_devices()
for d in prefs.devices: d.use = d.type == 'METAL'
cy.device = 'GPU'
r = sc.render
w = opt('w', 3600)
r.resolution_x, r.resolution_y = w, round(w * SH / SW)
r.film_transparent = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.image_settings.color_depth = '16'
r.filepath = str(pathlib.Path(out).resolve())
sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('镜头', bpy.data.cameras.new('镜头'))
sc.collection.objects.link(cam)
sc.camera = cam
cam.location = (0, 0, DECK + HIGH)
cam.data.sensor_fit = 'HORIZONTAL'
cam.data.angle = 2 * math.atan(SW / 100 * MARGIN / 2 / HIGH)
cam.data.clip_start = .01
cam.data.clip_end = 100

def nodes(tree):
    def new(kind, **props):
        n = tree.nodes.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n
    def put(socket, v):
        if hasattr(v, 'is_output'): tree.links.new(v, socket)
        else: socket.default_value = v
    def math_(op, *v, clamp=False):
        n = new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, q in enumerate(v): put(n.inputs[i], q)
        return n.outputs[0]
    def ramp(x, *stops):
        n = new('ShaderNodeValToRGB')
        e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (at, col) in zip(e, stops): q.position, q.color = at, (*col, 1) if len(col) == 3 else col
        put(n.inputs[0], x)
        return n.outputs[0]
    def mix(f, p, q, kind='MIX'):
        n = new('ShaderNodeMix', data_type='RGBA', blend_type=kind)
        put(n.inputs[0], f); put(n.inputs[6], (*p, 1) if isinstance(p, tuple) and len(p) == 3 else p); put(n.inputs[7], (*q, 1) if isinstance(q, tuple) and len(q) == 3 else q)
        return n.outputs[2]
    return new, put, math_, ramp, mix

# 天：正上方是青蓝的，金属的平面照出来就是青的；往天边越来越亮，朝太阳那边发金，棱照的是那一圈，所以棱是金的
az = math.radians(SUN[0])
world = bpy.data.worlds.new('天')
sc.world = world
world.use_nodes = True
new, put, M, ramp, mix = nodes(world.node_tree)
geo = new('ShaderNodeTexCoord')
sep = new('ShaderNodeSeparateXYZ')
put(sep.inputs[0], geo.outputs['Generated'])
x, y, z = sep.outputs
toward = M('ADD', M('MULTIPLY', x, math.cos(az)), M('MULTIPLY', y, math.sin(az)))
sky = ramp(z, (0, (.020, .075, .095)), (.02, (.46, .62, .68)), (.28, (.40, .62, .74)), (.66, (.20, .43, .55)), (1, (.105, .30, .40)))
warm = M('MULTIPLY', M('POWER', M('MAXIMUM', toward, 0.0), 2.2), M('GREATER_THAN', z, .015))
puff = new('ShaderNodeTexNoise')
put(puff.inputs['Vector'], geo.outputs['Generated']); puff.inputs['Scale'].default_value = 4.2; puff.inputs['Detail'].default_value = 6
cloud = M('MULTIPLY', ramp(puff.outputs[0], (.46, (0, 0, 0)), (.62, (1, 1, 1))), M('GREATER_THAN', z, .02))
c = mix(M('MULTIPLY', cloud, .42), sky, (.62, .74, .80))
c = mix(warm, c, (2.7, 1.90, .92))
bg = world.node_tree.nodes['Background']
put(bg.inputs[0], c)
bg.inputs[1].default_value = opt('sky', 1.0)

s = bpy.data.objects.new('太阳', bpy.data.lights.new('太阳', 'SUN'))
sc.collection.objects.link(s)
s.data.energy = opt('sun', 2.9)
s.data.color = (1, .90, .70)
s.data.angle = .035
s.rotation_euler = (pi / 2 - math.radians(SUN[1]), 0, pi / 2 + az)

# ---------- 料子 ----------

def metal(name, base, rough, shiny=.9, gold=.5, dirt=.5, seam=0.0):
    """base 底色；gold 磨亮的棱多金；dirt 缝里和背风处多脏。shiny 金属感"""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    new, put, M, ramp, mix = nodes(m.node_tree)
    b = m.node_tree.nodes['Principled BSDF']
    g = new('ShaderNodeNewGeometry')
    big, fine = new('ShaderNodeTexNoise'), new('ShaderNodeTexNoise')
    for n, scale, detail in ((big, 3.4 / K, 8), (fine, 34 / K, 5)):
        put(n.inputs['Vector'], g.outputs['Position']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .62
    tone = new('ShaderNodeAttribute', attribute_name='tone')
    lift = M('ADD', M('MULTIPLY', M('SUBTRACT', tone.outputs['Fac'], .5), .20), 1.0)
    hsv = new('ShaderNodeHueSaturation')
    put(hsv.inputs['Color'], (*base, 1)); put(hsv.inputs['Value'], lift)
    col = hsv.outputs[0]
    # 水汽留下的斑：大片深浅，加一点往下淌的痕
    stain = M('MULTIPLY', ramp(big.outputs[0], (.40, (1, 1, 1)), (.60, (0, 0, 0))), dirt * .62)
    col = mix(stain, col, tuple(q * f for q, f in zip(base, (.40, .52, .50))))
    # 缝里积的灰
    ao = new('ShaderNodeAmbientOcclusion', samples=8)
    ao.inputs['Distance'].default_value = .055 * K
    crease = M('SUBTRACT', 1.0, M('POWER', ao.outputs['AO'], 1.6))
    col = mix(M('MULTIPLY', crease, .55 + dirt * .4), col, (.018, .036, .040))
    # 棱：倒角处的朝向和面不一样，那里磨亮、发金
    bev = new('ShaderNodeBevel', samples=8)
    bev.inputs['Radius'].default_value = .0048 * K
    dot = new('ShaderNodeVectorMath', operation='DOT_PRODUCT')
    put(dot.inputs[0], bev.outputs[0]); put(dot.inputs[1], g.outputs['Normal'])
    edge = M('MULTIPLY', M('SUBTRACT', 1.0, ramp(dot.outputs['Value'], (.80, (0, 0, 0)), (.97, (1, 1, 1)))), M('ADD', .82, M('MULTIPLY', fine.outputs[0], .3)), clamp=True)
    col = mix(M('MULTIPLY', edge, gold), col, (.95, .74, .40))
    put(b.inputs['Base Color'], col)
    b.inputs['Metallic'].default_value = shiny
    ru = M('ADD', rough, M('MULTIPLY', M('SUBTRACT', fine.outputs[0], .5), .34))
    ru = M('ADD', ru, M('MULTIPLY', stain, .30))
    put(b.inputs['Roughness'], M('SUBTRACT', M('MAXIMUM', ru, .10), M('MULTIPLY', edge, .12 * gold), clamp=True))
    # 大块钢板不会真的平：很轻的起伏，照出来的天才有深浅
    bump = new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = .16
    bump.inputs['Distance'].default_value = .02 * K
    put(bump.inputs['Height'], M('ADD', M('MULTIPLY', big.outputs[0], .8), M('MULTIPLY', fine.outputs[0], .09)))
    put(b.inputs['Normal'], bump.outputs[0])
    return m

MATS = dict(
    slab=metal('甲板', (.70, .80, .80), .24, gold=.85, dirt=.20),
    deck=metal('桥面', (.31, .41, .42), .40, shiny=.78, gold=.40, dirt=.50),
    pale=metal('浅', (.62, .70, .67), .30, shiny=.90, gold=.75, dirt=.38),
    gold=metal('金', (.86, .64, .30), .26, shiny=1, gold=.8, dirt=.35),
    steel=metal('钢', (.25, .33, .34), .40, shiny=.8, gold=.35, dirt=.65),
    rock=metal('墩', (.19, .27, .26), .72, shiny=.10, gold=.10, dirt=.90),
    dark=metal('暗', (.022, .040, .046), .50, shiny=.5, gold=.05, dirt=.2),
    rope=metal('缆', (.42, .46, .44), .38, shiny=.8, gold=.2, dirt=.1),
    claw=metal('爪', (.055, .062, .060), .34, shiny=.9, gold=.35, dirt=.2),
)

# ---------- 搭东西用的几样 ----------

class Mesh:
    def __init__(self):
        self.v, self.f, self.m, self.t = [], [], [], []

    def add(self, k, verts, faces, tone=None):
        b = len(self.v)
        self.v += [tuple(map(float, q)) for q in verts]
        self.f += [tuple(b + i for i in f) for f in faces]
        self.m += [k] * len(faces)
        self.t += [rng.random() if tone is None else tone] * len(faces)

    def prism(self, k, at, poly, z0, z1, top=1.0, tone=None):
        """直立的块。at(s, t, z) 给出世界里的位置；top 小于 1 时上面收小一圈"""
        n = len(poly)
        c = np.mean(poly, 0)
        up = [(c[0] + (s - c[0]) * top, c[1] + (t - c[1]) * top) for s, t in poly]
        self.add(k, [at(s, t, z0) for s, t in poly] + [at(s, t, z1) for s, t in up],
                 [tuple(range(n, 2 * n)), tuple(range(n - 1, -1, -1))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], tone)

    def box(self, k, at, s0, s1, t0, t1, z0, z1, top=1.0, tone=None):
        self.prism(k, at, [(s0, t0), (s1, t0), (s1, t1), (s0, t1)], z0, z1, top, tone)

    def loft(self, k, rows, tone=None, closed=True):
        """rows：一站一站的截面，每站同样多的点（世界坐标），首尾封口"""
        n = len(rows[0])
        faces = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n if closed else n - 1)]
        if closed: faces += [tuple(range(n - 1, -1, -1)), tuple((len(rows) - 1) * n + j for j in range(n))]
        self.add(k, [q for row in rows for q in row], faces, tone)

    def tube(self, k, pts, rad, n=6, tone=None):
        pts = [np.asarray(q, float) for q in pts]
        rows = []
        for i, q in enumerate(pts):
            d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            d /= max(np.linalg.norm(d), 1e-9)
            u = np.cross(d, (0, 0, 1)) if abs(d[2]) < .95 else np.cross(d, (1, 0, 0))
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            rows.append([q + (u * math.cos(e) + v * math.sin(e)) * rad for e in np.linspace(0, 2 * pi, n, endpoint=False)])
        self.loft(k, rows, tone)

    def disc(self, k, at, rad, z0, z1, top=1.0, n=40, tone=None):
        self.prism(k, at, [(math.cos(e) * rad, math.sin(e) * rad) for e in np.linspace(0, 2 * pi, n, endpoint=False)], z0, z1, top, tone)

    def done(self, name, bevel=.0045):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        keys = list(MATS)
        for k in keys: me.materials.append(MATS[k])
        me.polygons.foreach_set('material_index', [keys.index(k) for k in self.m])
        me.attributes.new('tone', 'FLOAT', 'FACE').data.foreach_set('value', self.t)
        me.update()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(31))
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        q = o.modifiers.new('倒角', 'BEVEL')
        q.width = bevel * K
        q.segments = 2
        q.limit_method = 'ANGLE'
        q.angle_limit = math.radians(34)
        q.harden_normals = True
        return o

world_of = lambda q: np.array([(q[0] - SW / 2) / 100, -(q[1] - SH / 2) / 100])

def frame(o, d, lift=0.0, slope=0.0):
    """站在 o、朝 d 的一套坐标：s 往前，t 往左，z 往上（都已乘过 K）。slope：每往前一格抬高多少"""
    o, d = np.asarray(o, float), np.asarray(d, float) / np.hypot(*d)
    n = np.array([-d[1], d[0]])
    return lambda s, t, z: (*(o + d * s * K + n * t * K), (z + lift + slope * s) * K)

# ---------- 一条臂 ----------

def arm(m, o, d, long, lift, slope, drop=False):
    """两片长甲板夹一条深槽，槽里走缆绳，中间一个活节，头上金夹口和黑爪子。long 是水平伸多远（已除 K）"""
    A = frame(o, d, lift, slope)
    e = long - .085                                       # 甲板到这里为止，后面是夹口和爪子
    j = .10 + (e - .10) * .36                              # 活节
    g = .023                                              # 槽的半宽
    def slab(q, s0, s1, wide0, wide1, round0, chisel, tone):
        """一片甲板：顶面平，靠外一条斜面。round0 根上收圆，chisel 头上削尖"""
        stops = [s0]
        if round0: stops += [s0 + round0 * f for f in (.10, .28, .55)]
        stops += [s0 + round0, s1 - chisel] + ([s1 - chisel * .45, s1] if chisel else [s1])
        rows = []
        for s_ in stops:
            f = (s_ - s0) / max(s1 - s0, 1e-6)
            wide = wide0 + (wide1 - wide0) * f
            if round0 and s_ < s0 + round0: wide *= .30 + .70 * math.sqrt(max(0, 1 - (1 - (s_ - s0) / round0) ** 2))
            down = 0.0
            if chisel and s_ > s1 - chisel: h = (s_ - s1 + chisel) / chisel; wide *= 1 - .46 * h; down = .034 * h
            face = min(.020, wide * .34)                  # 外侧斜面多宽
            rows.append([A(s_, q * t, z) for t, z in ((g, -.085), (g, -.007 - down), (g + .007, 0 - down), (g + wide - face, 0 - down), (g + wide, -.026 - down), (g + wide, -.085))])
        m.loft('slab', rows, tone)
    m.box('dark', A, .05, e, -g * 1.1, g * 1.1, -.090, -.062)
    for t in np.linspace(-.0155, .0155, 5): m.tube('rope', [A(.06, t, -.036), A(e + .02, t, -.036)], .0021 * K, 5)
    for s_ in np.arange(.16, e - .05, .085): m.box('steel', A, s_, s_ + .007, -g, g, -.034, -.022)
    for q in (-1, 1):
        near = rng.random()
        slab(q, .07, j - .030, .054, .048, .050, .030, near)
        cuts = np.linspace(j + .010, e, max(2, round((e - j) / .42)) + 1)          # 长的那段分两三块板，接缝看得出
        for i in range(len(cuts) - 1): slab(q, cuts[i] + (.0022 if i else 0), cuts[i + 1], .071, .071, .040 if i == 0 else 0, .070 if i == len(cuts) - 2 else 0, near + (rng.random() - .5) * .3)
        # 甲板外缘下面的一条边梁，隔一段一个托架
        m.box('steel', A, .10, e - .10, q * (g + .061), q * (g + .076), -.110, -.060)
        for s_ in np.arange(j + .10, e - .10, .115): m.box('gold', A, s_, s_ + .014, q * (g + .064), q * (g + .082), -.100, -.044)
        # 活节：圆销加两片夹板
        m.box('gold', A, j - .040, j + .026, q * (g + .004), q * (g + .036), -.080, .012, .92)
        m.box('dark', A, j - .012, j + .000, q * (g + .000), q * (g + .046), -.080, .0145)
        # 夹口
        m.prism('gold', A, [(e - .012, q * .010), (e + .026, q * .008), (e + .040, q * .030), (e + .030, q * .070), (e - .012, q * .062)], -.088, .006, .94)
        m.box('pale', A, e + .000, e + .020, q * .020, q * .054, .004, .016, .8)
    m.box('steel', A, e + .022, e + .044, -.062, .062, -.078, -.040)
    for t in np.linspace(-.060, .060, 7):                  # 爪子，往下弯
        m.tube('claw', [A(e + .036, t, -.050), A(e + .062, t * 1.05, -.058), A(e + .080, t * 1.10, -.095), A(e + .083, t * 1.12, -.150)], .0044 * K, 6)
    m.box('claw', A, e + .044, e + .056, -.068, .068, -.066, -.050)
    if drop:                                              # 从夹口垂进水里的缆绳
        for t in (-.040, -.020, 0, .020, .040):
            top = np.array(A(e + .050, t, -.06))
            m.tube('rope', [top, (*top[:2], -.05)], .0024 * K, 5)
    # 小车：骑在槽上，每条停的地方不一样
    s_ = j + (e - j) * rng.uniform(.30, .62)
    m.box('gold', A, s_, s_ + .050, -.034, .034, -.020, .012, .9)
    m.box('dark', A, s_ + .012, s_ + .038, -.018, .018, .012, .020)

base, inner = Mesh(), Mesh()

# ---------- 桥 ----------

roots = {name: world_of(v['root']) for name, v in P['arms'].items()}
B = .130                                                  # 桥面半宽

def bridge(points):
    pts = np.array([world_of(q) for q in points])
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    trim, total = .045 * K, seg[-1]
    where = lambda s_: np.array([np.interp(s_, seg, pts[:, i]) for i in (0, 1)])
    def at(s_, t, z):
        """s 沿桥走多远（世界单位），t 离中线多远，朝环心是正；都不用再乘 K 的是 s"""
        c = where(np.clip(s_, 0, total))
        d = where(min(total, s_ + .02)) - where(max(0, s_ - .02))
        d /= np.hypot(*d)
        n = np.array([-d[1], d[0]])
        if np.dot(n, -c) < 0: n = -n
        return (*(c + n * t * K), z * K)
    return at, trim, total - trim, where

def sweep(m, k, at, s0, s1, shape, step=.05, tone=None):
    """一个截面沿桥扫过去。shape：[(t, z)…]，可以是 s 的函数"""
    stops = np.linspace(s0, s1, max(2, int((s1 - s0) / (step * K)) + 1))
    m.loft(k, [[at(q, t, z) for t, z in (shape(q) if callable(shape) else shape)] for q in stops], tone)

def rail(m, at, s0, s1, side, bulge):
    """往外鼓的弧形栏杆：根上贴着桥边，中间鼓出去、抬起来，用一根根细杆连着桥"""
    n = max(6, int((s1 - s0) / (.036 * K)))
    u = np.linspace(0, 1, n + 1)
    lie = lambda f: (B + .020 + bulge * math.sin(pi * f) ** .72, .475 + bulge * 1.05 * math.sin(pi * f) ** .9)
    line = [at(s0 + (s1 - s0) * f, side * lie(f)[0], lie(f)[1]) for f in u]
    m.tube('gold', line, .0082 * K, 8)
    m.tube('pale', [at(s0 + (s1 - s0) * f, side * (B + .020 + (lie(f)[0] - B - .020) * .52), .475 + (lie(f)[1] - .475) * .42) for f in u], .0040 * K, 6)
    for f in u[1:-1]:
        q = s0 + (s1 - s0) * f
        m.tube('pale', [at(q, side * (B + .010), .440), at(q, side * (B + .020 + (lie(f)[0] - B - .020) * .52), .475 + (lie(f)[1] - .475) * .42), at(q, side * lie(f)[0], lie(f)[1])], .0036 * K, 5)

def vault(m, at, s0, s1):
    """朝里一侧桥身下面的一排拱顶，一格一格的肋"""
    arc = lambda rad, up: [(B + .010 + math.cos(e) * rad * 1.05 + .035, .20 + math.sin(e) * rad * 1.55 + up) for e in np.linspace(-.35, pi * .92, 9)] + [(B - .02, .16)]
    sweep(m, 'pale', at, s0, s1, arc(.066, 0))
    for q in np.arange(s0 + .02 * K, s1 - .015 * K, .062 * K): sweep(m, 'slab', at, q, q + .013 * K, arc(.077, .002), .02)
    for q in (s0, s1): sweep(m, 'gold', at, q - .010 * K, q + .010 * K, arc(.086, .004), .02)

def fins(m, at, s0, s1, flip):
    """从桥边斜着扎向水面的一片长条，一根比一根长，像竖琴；底下一根弯梁兜住"""
    n = max(5, int((s1 - s0) / (.034 * K)))
    low = []
    for i in range(n + 1):
        f = i / n
        q = s0 + (s1 - s0) * f
        g = 1 - f if flip else f
        reach = .045 + .205 * g ** 1.25
        z1 = .43 - reach * 1.25
        e = lambda ds, t, z: at(q + ds * K, t, z)
        m.loft('slab', [[e(-.0060, B - .01, .445), e(.0060, B - .01, .445), e(.0060, B - .01, .415), e(-.0060, B - .01, .415)], [e(-.0050, B + reach, z1 + .012), e(.0050, B + reach, z1 + .012), e(.0050, B + reach, z1 - .014), e(-.0050, B + reach, z1 - .014)]])
        low.append(at(q, B + reach * .97, z1 - .012))
    m.tube('gold', low, .0062 * K, 6)
    m.tube('steel', [at(s0 + (s1 - s0) * i / n, B + (.045 + .205 * ((1 - i / n) if flip else i / n) ** 1.25) * .5, .43 - (.045 + .205 * ((1 - i / n) if flip else i / n) ** 1.25) * .62 - .02) for i in range(n + 1)], .0042 * K, 6)

def pier(m, at, q):
    """桥墩：两头是分水的尖，水线附近一圈深的"""
    shape = lambda k, z0, z1, g: m.prism(k, lambda s_, t, z: at(q + s_ * K, t, z), [(-.050 * g, -B * .9), (0, -B - .085 * g), (.050 * g, -B * .9), (.050 * g, B * .9), (0, B + .085 * g), (-.050 * g, B * .9)], z0, z1, .96)
    shape('rock', -.03, .055, 1.30)
    shape('steel', .055, .21, 1.0)

spans = list(P['spans'].items())
ends = []
for index, (key, points) in enumerate(spans):
    at, s0, s1, where = bridge(points)
    hubs = sorted(q for q, near in ((min(np.linspace(s0, s1, 900), key=lambda v: np.hypot(*(where(v) - o))), o) for o in roots.values()) if np.hypot(*(where(q) - near)) < .05)
    sweep(base, 'steel', at, s0, s1, [(-B + .010, .17), (-B - .020, .25), (-B - .020, .33), (B + .020, .33), (B + .020, .25), (B - .010, .17)])
    # 路面一块一块的钢板，中间略拱
    edges = np.linspace(s0, s1, max(2, int((s1 - s0) / (.118 * K)) + 1))
    for p, q in zip(edges[:-1], edges[1:]): sweep(base, 'deck', at, p + .0022 * K, q - .0022 * K, [(-B + .026, .36), (-B + .026, .452), (-.050, .468), (0, .471), (.050, .468), (B - .026, .452), (B - .026, .36)], .05)
    for q in (-1, 1):
        sweep(base, 'pale', at, s0, s1, [(q * (B - .028), .33), (q * (B - .028), .468), (q * (B - .020), .478), (q * (B + .004), .478), (q * (B + .020), .458), (q * (B + .024), .40), (q * (B + .016), .33)])
        sweep(base, 'gold', at, s0, s1, [(q * (B + .012), .345), (q * (B + .012), .375), (q * (B + .034), .372), (q * (B + .034), .348)])
        sweep(base, 'gold', at, s0, s1, [(q * .0815, .44), (q * .0815, .4665), (q * .0865, .4655), (q * .0865, .44)])
    stops = [s0] + hubs + [s1]
    for i, (p, q) in enumerate(zip(stops[:-1], stops[1:])):
        p, q = p + (.25 * K if i else .03 * K), q - (.25 * K if i < len(stops) - 2 else .03 * K)
        if q - p < .12 * K: continue
        rail(base, at, p, q, -1, min(.080, (q - p) / K * .11))
        rail(base, at, p, q, 1, min(.034, (q - p) / K * .06))
        long = q - p
        if long > .8 * K:
            vault(base, at, p + .02 * K, p + long * .30); fins(base, at, p + long * .36, q - .04 * K, False)
        elif long > .3 * K: (vault if i % 2 else lambda m, f, x0, x1: fins(m, f, x0, x1, True))(base, at, p + .02 * K, q - .02 * K)
        for v in np.linspace(p + .10 * K, q - .10 * K, max(1, round(long / (.62 * K)))): pier(base, at, v)
    ends.append((at, s0, s1))

# 桥头两只弯角，照 PV 1:32 环的两端
for (at, s0, s1), first in ((ends[0], True), (ends[-1], False)):
    s_, way = (s0, -1) if first else (s1, 1)
    p, q = (np.asarray(at(e, 0, 0)[:2]) for e in (s_, s_ - way * .05))
    d = (p - q) / np.hypot(*(p - q))
    G = lambda u, t, z, at=at, s_=s_, d=d: (*(np.asarray(at(s_, t, 0)[:2]) + d * u * K), z * K)
    base.prism('rock', G, [(-.10, -.23), (.10, -.23), (.16, 0), (.10, .23), (-.10, .23)], -.03, .10)
    base.prism('steel', G, [(-.03, -.185), (.045, -.185), (.045, .185), (-.03, .185)], .10, .50)
    base.prism('gold', G, [(-.02, -.170), (.050, -.170), (.050, .170), (-.02, .170)], .43, .505)
    horn = [(.045, -.125, .115), (.12, -.105, .120), (.20, -.045, .120), (.27, .045, .100), (.315, .150, .070), (.335, .260, .030), (.336, .330, .006)]
    base.loft('slab', [[G(u - .3 * h, t - .75 * h, .20), G(u - .3 * h, t - .75 * h, .44), G(u - .15 * h, t - .40 * h, .475), G(u + .15 * h, t + .40 * h, .475), G(u + .3 * h, t + .75 * h, .44), G(u + .3 * h, t + .75 * h, .20)] for u, t, h in horn])

# ---------- 起重机座 ----------

octa = lambda x, y, c: [(-x, -y + c), (-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c)]
for name, v in P['arms'].items():
    d = np.array([v['way'][0], -v['way'][1]])
    F = frame(roots[name], d)
    # 沉箱：水线以下露一截，四周护木
    base.prism('rock', F, octa(.345, .290, .11), -.03, .075)
    base.prism('steel', F, octa(.318, .264, .10), .075, .125)
    for x, y in [(sx * .352, t) for sx in (-1, 1) for t in np.linspace(-.14, .14, 5)]: base.box('dark', F, x - .012, x + .012, y - .014, y + .014, -.03, .10)
    for sx in (-1, 1):
        for sy in (-1, 1): base.disc('gold', lambda s_, t, z, x=sx * .270, y=sy * .190: F(s_ + x, t + y, z), .014, .125, .165, .8, 12)
    # 机座：一层一层收上去，层间一道金边
    base.prism('steel', F, octa(.262, .222, .075), .125, .40, .96)
    base.prism('gold', F, octa(.258, .218, .074), .392, .412)
    base.prism('pale', F, octa(.240, .200, .068), .412, .505, .97)
    base.prism('gold', F, octa(.226, .186, .064), .500, .516)
    base.prism('deck', F, octa(.212, .172, .058), .512, .532)
    # 四角的机房，屋顶有散热条
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * .150, sy * .138
            base.box('pale', F, x - .042, x + .042, y - .026, y + .026, .53, .60, .90)
            for q in np.linspace(-.026, .026, 5): base.box('dark', F, x + q - .0025, x + q + .0025, y - .015, y + .015, .60, .606)
    # 转盘和一圈齿
    base.disc('steel', F, .128, .530, .556, 1, 48)
    for e in np.linspace(0, 2 * pi, 44, endpoint=False): base.box('gold', lambda s_, t, z, c=math.cos(e), q=math.sin(e): F(c * s_ - q * t, q * s_ + c * t, z), .120, .134, -.0042, .0042, .534, .562)
    base.disc('gold', F, .112, .556, .580, .96, 48)
    base.disc('slab', F, .100, .580, .612, .95, 48)
    # 两只卷筒，缆绳绕在上面，横在两条臂之间
    for x in (-.030, .030):
        base.tube('rope', [F(x, -.052, .660), F(x, .052, .660)], .026 * K, 18)
        for t in np.linspace(-.048, .048, 13): base.tube('steel', [F(x, t - .0012, .660), F(x, t + .0012, .660)], .0285 * K, 18)
        for t in (-.058, .058): base.tube('gold', [F(x, t - .006, .660), F(x, t + .006, .660)], .037 * K, 20)
    base.box('steel', F, -.066, .066, -.074, -.066, .60, .690)
    base.box('steel', F, -.066, .066, .066, .074, .60, .690)
    # 两道拱：从机座前后起，跨在臂根上面。PV 里抱着臂根的就是它
    for q in (-1, 1):
        rows = []
        for f in np.linspace(0, 1, 17):
            x, up = -.222 + .444 * f, math.sin(pi * f)
            t, z = .092 + .030 * up, .50 + .245 * up ** .8
            thick, wide = .030, .019 + .008 * (1 - up)
            rows.append([F(x, q * (t - wide), z - thick), F(x, q * (t - wide), z - .004), F(x, q * (t - wide + .007), z), F(x, q * (t + wide - .012), z), F(x, q * (t + wide), z - .012), F(x, q * (t + wide), z - thick)])
        base.loft('slab', rows)
        for x in (-.218, .218): base.prism('gold', F, [(x - .024, q * .062), (x + .024, q * .062), (x + .024, q * .124), (x - .024, q * .124)], .505, .565, .9)
    base.box('gold', F, -.014, .014, -.118, .118, .738, .758, .96)
    base.disc('pale', F, .030, .755, .775, .85, 24)
    base.disc('dark', F, .012, .775, .782, 1, 16)
    tail = v['tail'] / 100 / K - .02
    arm(base, roots[name], -d, tail, .640, .34)                       # 朝外的一条扬起来
    long = v['long'] / 100 / K
    arm(inner, roots[name], d, long, .640, -.30 / max(long, 1), True)   # 朝里的一条往水面低下去

A, I = base.done('桥'), inner.done('臂')

# ---------- 拍 ----------

if what in ('base', 'arms', 'both'):
    if what != 'both': (I if what == 'base' else A).hide_render = True
    # 水把青光返上来，托住朝下的面
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    q = bpy.context.object
    m = bpy.data.materials.new('水')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (.010, .085, .105, 1)
    b.inputs['Roughness'].default_value = .16
    q.data.materials.append(m)
    q.visible_camera = False
elif what.startswith('shade'):
    (I if what == 'shade' else A).hide_render = True
    for o in (A, I): o.visible_camera = False
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    q = bpy.context.object
    m = bpy.data.materials.new('白')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (.8, .8, .8, 1)
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    q.data.materials.append(m)
    world.use_nodes = False
    world.color = (.32, .32, .32)                                    # 影子里还有一点天光，挨着墩子的地方更暗
    s.data.color = (1, 1, 1)
    s.data.energy = 2.6
    s.data.angle = .05
    cy.max_bounces = 0
    r.film_transparent = False
elif what.startswith('water'):
    (I if what == 'water' else A).hide_render = True
    # 只看水面以下的部分：镜头从水面开始看，露出来的切口就是插进水里的地方
    m = bpy.data.materials.new('亮')
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e, o = m.node_tree.nodes.new('ShaderNodeEmission'), m.node_tree.nodes.new('ShaderNodeOutputMaterial')
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    for q in (A, I):
        q.data.materials.clear(); q.data.materials.append(m); q.data.polygons.foreach_set('material_index', [0] * len(q.data.polygons))
    cam.data.clip_start = DECK + HIGH - .012
    cy.max_bounces = 0
    cy.samples = 32

bpy.ops.render.render(write_still=True)
print('出图', out, '面', len(A.data.polygons) + len(I.data.polygons))
