"""大殿用的料子帮手和造型函数。从 art/orgs/afterglow/kit.py 抄来的一份（2026-12-29），那边是定稿，两边各改各的，互不影响。
hall.py 用的是里面的节点帮手 N、木纹 grain 和造型函数；这座大殿自己的料子写在 hall.py。"""
import math, random
import bpy
from mathutils import Matrix, Vector
S = bpy.context.scene; col = S.collection; M, IDX = {}, {}

def lin(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def rgb(h): return (*lin(h), 1)

class V:
    """节点里的一个数，可以直接加减乘除"""
    def __init__(s, n, k): s.n, s.k = n, k
    def _(s, op, *b): return s.n.math(op, s, *b)
    __add__ = __radd__ = lambda s, b: s._('ADD', b); __mul__ = __rmul__ = lambda s, b: s._('MULTIPLY', b)
    def __sub__(s, b): return s._('SUBTRACT', b)
    def __rsub__(s, b): return s.n.math('SUBTRACT', b, s)
    def __truediv__(s, b): return s._('DIVIDE', b)
    floor = property(lambda s: s._('FLOOR')); frac = property(lambda s: s._('FRACT')); abs = property(lambda s: s._('ABSOLUTE')); sin = property(lambda s: s._('SINE'))
    def pow(s, b): return s._('POWER', b)
    def least(s, b): return s._('MINIMUM', b)
    def most(s, b): return s._('MAXIMUM', b)
    def step(s, a, b): return s.n.step(s, a, b)

class N:
    """一种料子。pos 是世界坐标（x、y、z），rand 是每件东西自己的随机数"""
    def __init__(s, name):
        s.name = name; s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']
        g = s.new('ShaderNodeNewGeometry'); s.pos = g.outputs['Position']; q = s.new('ShaderNodeSeparateXYZ'); s.link(s.pos, q.inputs[0]); s.x, s.y, s.z = (V(s, o) for o in q.outputs)
        q = s.new('ShaderNodeSeparateXYZ'); s.link(g.outputs['Normal'], q.inputs[0]); s.nx, s.ny, s.nz = (V(s, o) for o in q.outputs)
        s.rand = V(s, s.new('ShaderNodeObjectInfo').outputs['Random'])
        u = s.new('ShaderNodeUVMap', uv_map='uv'); q = s.new('ShaderNodeSeparateXYZ'); s.link(u.outputs[0], q.inputs[0]); s.u, s.v = V(s, q.outputs[0]), V(s, q.outputs[1])
    def new(s, k, **kw):
        n = s.t.nodes.new(k)
        for a, v in kw.items(): setattr(n, a, v)
        return n
    def link(s, a, b): s.t.links.new(a.k if isinstance(a, V) else a, b)
    def put(s, v, sock):
        if isinstance(v, V) or isinstance(v, bpy.types.NodeSocket): s.link(v, sock)
        elif isinstance(v, str): sock.default_value = rgb(v)
        else: sock.default_value = v
    def math(s, op, *a):
        n = s.new('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): s.put(v, n.inputs[i])
        return V(s, n.outputs[0])
    def step(s, f, a, b):
        n = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.put(f, n.inputs[0]); s.put(a, n.inputs[1]); s.put(b, n.inputs[2]); return V(s, n.outputs[0])
    def vec(s, x, y, z=0.):
        n = s.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): s.put(v, n.inputs[i])
        return n.outputs[0]
    def noise(s, p, det=4, rough=.55, warp=0.):
        n = s.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; s.link(p, n.inputs['Vector']); return V(s, n.outputs[0])
    def cells(s, p, out='Distance', feature='F1'):
        n = s.new('ShaderNodeTexVoronoi', feature=feature); n.inputs['Scale'].default_value = 1; s.link(p, n.inputs['Vector']); return V(s, n.outputs[out])
    def white(s, x, y=0.): n = s.new('ShaderNodeTexWhiteNoise', noise_dimensions='3D'); s.link(s.vec(x, y, 3.7), n.inputs['Vector']); return V(s, n.outputs['Value'])
    def ramp(s, f, *st):
        n = s.new('ShaderNodeValToRGB'); e = n.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = rgb(c) if isinstance(c, str) else (c, c, c, 1)
        s.put(f, n.inputs[0]); return n.outputs[0]
    def mix(s, f, a, b, how='MIX'):
        n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=how); s.put(f, n.inputs[0]); s.put(a, n.inputs[6]); s.put(b, n.inputs[7]); return n.outputs[2]
    def shade(s, c, f): return s.mix(1., c, s.ramp(f, (0, 0.), (1, 1.)), 'MULTIPLY')
    def done(s, c, rough=.5, metal=0., h=None, deep=.002, edge=.012, coat=0., glaze=.05, sheen=0., tint='#ffffff', aniso=0., turn=0., spec=.5):
        """h 高低，deep 高低有多深（米），edge 棱角磨圆多少；coat 外面一层清漆，glaze 清漆有多糙；sheen 绒毛"""
        i = s.b.inputs; s.put(c, i['Base Color']); s.put(rough, i['Roughness']); s.put(metal, i['Metallic']); s.put(coat, i['Coat Weight']); s.put(glaze, i['Coat Roughness']); s.put(spec, i['Specular IOR Level']); n = None
        if edge: q = s.new('ShaderNodeBevel', samples=4); q.inputs['Radius'].default_value = edge; n = q.outputs[0]
        if n is not None: s.link(n, i['Coat Normal'])
        if h is not None:
            q = s.new('ShaderNodeBump'); q.inputs['Distance'].default_value = deep; s.put(h, q.inputs['Height'])
            if n is not None: s.link(n, q.inputs['Normal'])
            n = q.outputs[0]
        if n is not None: s.link(n, i['Normal'])
        if sheen: i['Sheen Weight'].default_value = sheen; i['Sheen Roughness'].default_value = .32; i['Sheen Tint'].default_value = rgb(tint)
        if aniso: i['Anisotropic'].default_value = aniso; i['Anisotropic Rotation'].default_value = turn; q = s.new('ShaderNodeTangent', direction_type='UV_MAP', uv_map='uv'); s.link(q.outputs[0], i['Tangent'])
        M[s.name] = s.m; IDX[s.name] = len(IDX) + 1; return s.m

def grain(n, along, across, seed, wide=1., soft_=.34):
    """木纹：年轮拉成的长条、中间鼓出来的山形纹、细纤维、短短的管孔。返回 深浅（0～1）、高低"""
    slow = n.noise(n.vec(along * .55, across * 3.2, seed), 3, .5); ring = ((across * (15. / wide) + slow * 7.5 + n.noise(n.vec(along * .18, seed, 1.3), 2) * 5.).frac - .5).abs * 2.
    fibre = n.noise(n.vec(along * 2.2, across * 150. / wide, seed), 4, .7); pore = n.noise(n.vec(along * 9., across * 210. / wide, seed + 4.1), 2, .5).step(.60, .72); cloud = n.noise(n.vec(along * .9, across * 2.4, seed + 9.), 4, .6)
    tone = ring.pow(1.7) * soft_ + fibre * (.68 - soft_) + cloud * .42 - pore * .16; return tone, fibre * .5 + ring * .25 - pore * .8

# ---------- 料子 ----------
def floor():
    """舞台地板：一条条长木板，每条自己的木纹和深浅；上过清漆，走得多的地方磨哑了"""
    n = N('floor'); row = (n.y / .172).floor; shift = n.white(row, .5); long = 2.7 + shift * .9; a = n.x / long + shift * 7.; k = a.floor; own = n.white(row, k + .31); own2 = n.white(row + 41., k); ey = ((n.y / .172).frac - .5).abs; ex = (a.frac - .5).abs
    seam = (.5 - ey).step(.028, .0).most((.5 - ex).step(.0016, .0)); tone, h = grain(n, n.x + own * 37., n.y + own2 * 3., own * 90., 1.0, .20)
    c = n.ramp(tone * .74 + own * .34 - .02, (.18, '#3d2a20'), (.36, '#6b4d3a'), (.54, '#93715a'), (.78, '#b8967a')); c = n.shade(c, 1. - seam * .80); worn = n.noise(n.vec(n.x * .33, n.y * .5, 2.), 4, .62); c = n.shade(c, worn * .5 + .70)
    scuff = n.noise(n.vec(n.x * 3.1, n.y * 5.3, 8.), 5, .75).step(.60, .78); rough = worn * .20 + tone * .12 + scuff * .16 + .10 + own * .05; n.done(c, rough, h=h * .35 - seam * 2.4 + own * .9, deep=.0011, edge=0, spec=.62, coat=.42, glaze=rough * .62)
def stained(name, *tones, lo=.26, shine=.5, wide=1.6, flat=.45, lying=False):
    """贴面木板：染了色，木纹还看得见，外面一层半亮的清漆。平时木纹竖着走，lying 时横着走（台阶）"""
    n = N(name); seed = n.rand * 80.; across = n.y + n.z if lying else n.x + n.y * .7; tone, h = grain(n, (n.x if lying else n.z) + seed, across + n.rand * 5., seed, wide); f = tone * (1. - flat) + n.rand * flat * 1.1
    st = [(.20 + .56 * i / max(1, len(tones) - 1), t) for i, t in enumerate(tones)]; dirt = n.noise(n.vec(across * 1.6, 3.3, n.z * .55), 4, .6); c = n.shade(n.ramp(f, *st), dirt * .55 + .68); n.done(c, tone * .22 + lo, h=h, deep=.0010, edge=.014, coat=shine, glaze=lo * .55 + tone * .10)
def lacquer():
    """钢琴的黑漆：黑、亮、几乎是镜子，只有一点抛光的橘皮纹和浮尘"""
    n = N('lac'); dust = n.noise(n.vec(n.x * 2.4, n.y * 2.4, n.z * 2.4), 5, .7); peel = n.noise(n.vec(n.x * 26., n.y * 26., n.z * 26.), 2); n.done('#070506', .28, h=peel, deep=.00016, edge=.020, coat=1., glaze=dust.step(.42, .78) * .10 + .025, spec=.7)
def metal(name, dark, light, rough=.3, brush=0., edge=.008, patina='#2a1a10', old=.5):
    """铜、钢：brush 大于 0 是拉丝，顺着 uv 的 v 方向"""
    n = N(name); q = n.noise(n.vec(n.x * 5., n.y * 5., n.z * 5.), 5, .68); fine = n.noise(n.vec(n.u * 420., n.v * 3., n.rand * 9.), 3, .7) if brush else n.noise(n.vec(n.x * 60., n.y * 60., n.z * 60.), 3); c = n.mix(q * .8 + fine * .35 - .08, dark, light); c = n.mix(q.step(.52, .30) * old, c, patina)
    n.done(c, q * .16 + fine * .10 + rough - .12, 1., h=fine, deep=.0005 if brush else .00015, edge=edge, aniso=brush)
def velvet(name, dark, light, tint, warp=90.):
    """绒：正面暗，边上逆着光发亮，毛有顺有逆"""
    n = N(name); nap = n.noise(n.vec(n.x * 5., n.y * 5., n.z * 7.), 5, .62); pile = n.noise(n.vec(n.x * warp * 3, n.y * warp * 3, n.z * warp * 3), 2); n.done(n.ramp(nap * .72 + n.rand * .36, (.22, dark), (.78, light)), .86, h=pile + nap * 5., deep=.0011, edge=.030, sheen=.75, tint=tint, spec=.18)
def leather():
    n = N('leather'); p = n.vec(n.x * 62., n.y * 62., n.z * 62.); c = n.cells(p, 'Distance', 'DISTANCE_TO_EDGE').step(.0, .16); wear = n.noise(n.vec(n.x * 5., n.y * 5., n.z * 5.), 5, .7); n.done(n.ramp(wear, (.30, '#120a0a'), (.55, '#241211'), (.80, '#4a2a22')), wear * .20 + .26, h=c, deep=.0007, edge=.012, coat=.18, glaze=.28)
def cloth(name, dark, light):
    n = N(name); w = (n.x * 520.).sin * (n.z * 520. + n.y * 520.).sin; f = n.noise(n.vec(n.x * 9., n.y * 9., n.z * 9.), 4, .6); n.done(n.ramp(f * .8 + n.rand * .25, (.3, dark), (.75, light)), .82, h=w, deep=.0008, edge=.012, sheen=.35, tint='#ff9a80', spec=.2)
def violin():
    """琴面的清漆：云杉的细直纹，中间透金，边上烟熏一样发暗；uv 的 u 是离边多远，v 是哪一面"""
    n = N('cello'); a = n.x + n.z * .15; tone, h = grain(n, n.z, a, 4., .55); fl = (n.z * 34. + n.noise(n.vec(a * 9., n.z * 3., 1.), 3) * 9.).sin * .5 + .5; body = tone * .5 + fl * .12 + n.u.step(0., .55) * .42
    c = n.ramp(body, (.16, '#1f0a05'), (.38, '#5a210c'), (.62, '#9a4a1a'), (.86, '#cf8036')); line = (n.u - .085).abs.step(.016, .006); c = n.shade(c, 1. - line * .85); n.done(c, .34, h=h, deep=.0004, edge=.006, coat=.95, glaze=n.noise(n.vec(n.x * 8., n.z * 8., 2.), 4).step(.4, .8) * .14 + .05)
def slotted(name, dark, light):
    """高处的吸音板：斜着一道道细槽，槽里是黑的"""
    n = N(name); s_ = ((n.x * .62 + n.z) * 9.5).frac; g = s_.step(.30, .36) * s_.step(.98, .92); q = n.noise(n.vec(n.x * .8, n.y, n.z * .8), 5, .6); c = n.shade(n.ramp(q * .8 + n.rand * .3, (.3, dark), (.8, light)), g * .86 + .14); n.done(c, .48, h=g, deep=.012, edge=.010, coat=.2, glaze=.35)
def spruce():
    n = N('spruce'); tone, h = grain(n, n.x, n.y, 2., .5); n.done(n.ramp(tone, (.2, '#6e4a26'), (.7, '#b98a4e')), .36, h=h, deep=.0004, edge=0, coat=.5, glaze=.14)
def plain(name, c, rough=.5, metallic=0., coat=0., glaze=.08, edge=.008, vary=.35, deep=.0003):
    n = N(name); q = n.noise(n.vec(n.x * 14., n.y * 14., n.z * 14.), 4, .65); n.done(n.shade(n.mix(0., c, c), q * vary + 1. - vary * .6), q * .16 + rough - .08, metallic, h=q, deep=deep, edge=edge, coat=coat, glaze=glaze)

# ---------- 形 ----------
def add(m, verts, faces, bev=0, smooth=False, seg=2, uv=None):
    me = bpy.data.meshes.new(m); me.from_pydata([tuple(p) for p in verts], [], faces); me.validate(); me.update(); me.materials.append(M[m]); lay = me.uv_layers.new(name='uv')
    if uv is not None:
        for lp in me.loops: lay.data[lp.index].uv = uv[lp.vertex_index]
    o = bpy.data.objects.new(m, me); col.objects.link(o); o.pass_index = IDX[m]
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o
def soft(o, angle=35):
    """圆的地方抹圆、折角留着"""
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(angle)); return o
def prism(m, P, z0, z1, bev=0): n = len(P); a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if a > 0 else P[::-1]; return add(m, [(*p, z0) for p in P] + [(*p, z1) for p in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bev)
def box(m, x0, x1, y0, y1, z0, z1, bev=0): return prism(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, bev)
def rod(m, a, b, r, n=12, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; q = d.to_track_quat('Z', 'Y'); r2 = r if r2 is None else r2; T = [2 * math.pi * i / n for i in range(n)]; P = [a + q @ Vector((k * math.cos(t), k * math.sin(t), h)) for k, h in ((r, 0), (r2, d.length)) for t in T]
    return soft(add(m, P, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))], uv=[(i / n, h) for h in (0, 1) for i in range(n)]))
def turned(m, c, prof, n=28):
    """车出来的：prof 是一串（半径，高度）"""
    k = len(prof); P = [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n), c[2] + h) for r, h in prof for i in range(n)]; return soft(add(m, P, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range((k - 1) * n, k * n))]), 40)
def tube(m, pts, r, n=8, loop=False):
    """沿一串点弯过去的管子"""
    c = bpy.data.curves.new(m, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = n // 4 + 1; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = loop; s.use_smooth = True
    for q, p in zip(s.points, pts): q.co = (*p, 1)
    c.materials.append(M[m]); o = bpy.data.objects.new(m, c); col.objects.link(o); o.pass_index = IDX[m]; return o
def place(objs, loc, rot=0, tilt=None):
    T = Matrix.Translation(loc) @ Matrix.Rotation(rot, 4, 'Z') @ (tilt or Matrix())
    for o in objs: o.matrix_world = T @ o.matrix_world
