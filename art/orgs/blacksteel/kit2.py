"""黑钢的料子和造型函数，range.py、props.py 用。料子：浇出来的水泥、掉漆露铁的钢、走旧了的地坪、红漆、黄铜、帆布。全是算出来的，没有用官方图的像素。
节点的写法（V、N）和造型函数抄自 art/orgs/afterglow/kit.py，料子是这一家自己的。单位米，颜色写六位色值。"""
import math, random
import bmesh, bpy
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

# ---------- 料子 ----------
def edges(n, r=.03):
    """棱角在哪：磨圆的法线和原来的法线差多少。0 平的，1 棱上"""
    q = n.new('ShaderNodeBevel', samples=6); q.inputs['Radius'].default_value = r; g = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.link(q.outputs[0], d.inputs[0]); n.link(g.outputs['Normal'], d.inputs[1]); return 1. - V(n, d.outputs['Value'])
def P3(n, a, b=None, c=None): return n.vec(n.x * a, n.y * (b or a), n.z * (c or b or a))
def drips(n, fine=1.):
    """从上往下淌的水痕：横着密、竖着长"""
    s = n.x * .8 + n.y; return n.noise(n.vec(s * 2.6 * fine, n.z * .16, 3.), 5, .62) * .6 + n.noise(n.vec(s * 9. * fine, n.z * .35, 7.), 3, .6) * .4

def concrete(name, dark, light, panel=None, hits=0., rough=.78, holes=True):
    """浇出来的水泥。panel=(宽, 高, 从哪算起的横, 竖)：一块块模板的缝和对拉孔；hits 是被打过的坑有多密"""
    n = N(name); side = n.nx.abs.step(.55, .75); u = n.y * side + n.x * (1. - side); v = n.z
    cloud = n.noise(P3(n, .42, .42, .30), 7, .62); mid = n.noise(P3(n, 2.1), 6, .66); fine = n.noise(P3(n, 19.), 5, .72); st = drips(n)
    f = cloud * .55 + mid * .30 + fine * .15; h = fine * .35 + mid * .9
    pits = n.cells(P3(n, 15.)).step(.17, .05) * n.noise(P3(n, 1.6), 3).step(.50, .66); h = h - pits * 1.3; tone = 1. - pits * .5
    if panel:
        w, t, u0, v0 = panel; a, b = (u - u0) / w, (v - v0) / t; own = n.white(a.floor, b.floor + .37); ea = (.5 - (a.frac - .5).abs) * w; eb = (.5 - (b.frac - .5).abs) * t; e = ea.least(eb)
        seam = (e + mid * .02 - .01).step(.030, .012); h = h - seam * 9. + own * .8; tone = tone * (1. - seam * .72) * (own * .26 + .86); f = f + (own - .5) * .10
        stain = ((eb + mid * .25).step(.75, .02)) * .16; tone = tone * (1. - stain)
        if holes:
            hx, hz = ((a.frac * 2.).frac - .5).abs * w * .5, ((b.frac * 2.).frac - .5).abs * t * .5; d = (hx * hx + hz * hz).pow(.5); cup = d.step(.075, .055); h = h - cup * 11.; tone = tone * (1. - cup * .62); rim = d.step(.055, .085) * d.step(.13, .085); tone = tone * (1. + rim * .12)
    tone = tone * (1. - st.step(.52, .74) * .42) * (1. + st.step(.42, .28) * .10); low = (n.z + mid * 1.2).step(1.9, .3); tone = tone * (1. - low * .42)
    edge = (edges(n, .05) * 3. + (mid - .5) * 1.1).step(.42, .70); tone = tone * (1. + edge * .28); h = h - edge * 1.6
    c = n.shade(n.ramp(f, (.36, dark), (.62, light)), 1.) ; r = rough + (fine - .5) * .25 - st.step(.55, .75) * .16
    if hits:
        p = n.vec(u * 1.45, v * 1.45, n.nx); d = n.cells(p); on = n.cells(p, 'Color').step(1. - hits, 1. - hits + .01) if 0 else n.white((u * 1.45).floor, (v * 1.45).floor).step(1. - hits, 1. - hits + .02); d = d + (fine - .5) * .16; hole = d.step(.17, .05) * on; ring = d.step(.42, .16) * on; h = h - hole * 16. - ring * 2.2; tone = tone * (1. - hole * .82) * (1. + (ring - hole) * .38)
    n.done(n.shade(c, tone * .5), r, h=h, deep=.012, edge=.014, spec=.32); return n
def painted(name, dark, light, bare='#8b8d8c', rust='#4a2a1c', rough=.46, chip=.5, metal=.0, dirt=.55, rivets=None, rib=None):
    """上了漆的钢：棱上磕掉漆露出亮铁，边上一圈锈，面上有污水痕"""
    n = N(name); q = n.noise(P3(n, 1.1), 6, .62); mid = n.noise(P3(n, 5.), 6, .72); fine = n.noise(P3(n, 34.), 4, .7); st = drips(n, 1.4); e = (edges(n, .045) * 13.).least(1.)
    own = n.rand; wear = e + (mid - .5) * 1.5 + (fine - .5) * .5; bare_ = wear.step(1.12 - chip * .5, 1.24 - chip * .5) * e.step(.10, .40); spot = (mid * .7 + fine * .3).step(.690, .715); bare_ = bare_.most(spot * .8); halo = wear.step(.88 - chip * .5, 1.14 - chip * .5) * e.step(.06, .36) + (mid * .7 + fine * .3).step(.655, .70)
    c = n.ramp(q * .7 + mid * .16 + own * .20 - .03, (.34, dark), (.66, light)); c = n.mix((halo * .85).least(1.), c, rust); c = n.mix(bare_, c, bare); tone = (1. - st.step(.50, .76) * dirt) * (1. - (n.z + mid).step(1.3, .1) * .3); h = fine * .25 + mid * .4 - bare_ * 1.4
    n.done(n.shade(c, tone), rough + (q - .5) * .26 + (fine - .5) * .16 - bare_ * .12, bare_ * .85 + metal, h=h, deep=.005, edge=.012, spec=.5); return n
def armour(name, dark, light, bare, rust, rough=.5, spec=.32):
    """牌子上的漆：棱上成片磕掉、露出擦亮的钢，边上一线锈；面上有划痕、手蹭过的亮斑、往下淌的脏水"""
    n = N(name); p = lambda k: n.vec(n.x * k + n.rand * 9., n.y * k, n.z * k); q = n.noise(p(1.3), 6, .62); mid = n.noise(p(6.5), 7, .74); fine = n.noise(p(42.), 4, .7); e = (edges(n, .06) * 11.).least(1.); st = n.noise(n.vec(n.x * 13., n.y * 9., n.z * .9), 5, .66)
    s1 = n.noise(n.vec((n.x * .85 + n.z * .53) * 1.6, 2., (n.z * .85 - n.x * .53) * 70.), 3, .7).step(.665, .70) * mid.step(.48, .60); s2 = n.noise(n.vec((n.x * .30 - n.z * .95) * 1.9, 5., (n.z * .30 + n.x * .95) * 80.), 3, .7).step(.675, .71) * mid.step(.54, .44)
    w = e * .62 + (mid - .5) * 1.7 + (fine - .5) * .4; off = (w.step(.63, .70) * e.step(.12, .34)).most((mid * .72 + fine * .28).step(.695, .712)); near = (w.step(.42, .66) * e.step(.06, .30)).most((mid * .72 + fine * .28).step(.655, .70)); scr = s1.most(s2) * .75
    c = n.ramp(q * .72 + mid * .28, (.34, dark), (.64, light)); c = n.mix(near * .9, c, rust); c = n.mix(scr * .8, c, n.mix(.5, light, bare)); c = n.mix(off, c, n.ramp(fine * .6 + mid * .4, (.35, '#6b6a66'), (.62, bare))); tone = (1. - st.step(.50, .72) * .46) * (1. - near * (1. - off) * .35)
    n.done(n.shade(c, tone), rough + (q - .5) * .34 + (fine - .5) * .2 - off * .16, off * .9, h=fine * .22 + mid * .25 - off * 1.5 - scr * .5, deep=.006, edge=.012, spec=spec); return n
def flooring():
    """地坪：抛过光的深水泥，一块块切缝；湿的、拖过的、蹭过的；黄框和车辙直接画在地上，跟着地一起旧"""
    n = N('floor'); q = n.noise(n.vec(n.x * .16, n.y * .11, 1.), 6, .60); mid = n.noise(n.vec(n.x * 1.1, n.y * 1.1, 2.), 7, .68); fine = n.noise(n.vec(n.x * 16., n.y * 16., 3.), 5, .74); a, b = n.x / 2.6, n.y / 2.6; own = n.white(a.floor, b.floor); e = (.5 - (a.frac - .5).abs).least(.5 - (b.frac - .5).abs) * 2.6
    seam = (e + (fine - .5) * .02).step(.030, .012); chip = (e + mid * .22 - .10).step(.05, .02) * mid.step(.55, .62); wet = (q * .8 + mid * .34 + own * .05).step(.565, .615); scr = n.noise(n.vec((n.x * .94 + n.y * .34) * 1.2, (n.y * .94 - n.x * .34) * 46., 5.), 4, .78).step(.62, .74) * mid.step(.42, .60); crack = n.cells(n.vec(n.x * .34 + mid * .5, n.y * .30 + mid * .5, 4.), 'Distance', 'DISTANCE_TO_EDGE').step(.012, .003) * q.step(.48, .55)
    f = q * .4 + mid * .42 + fine * .18; c = n.ramp(f + own * .10 - .05, (.34, '#201f1b'), (.52, '#403d36'), (.70, '#686357')); tone = (1. - seam * .8) * (1. - chip * .4) * (1. - wet * .44) * (1. - crack * .7) * (1. + scr * .35); return n, dict(q=q, mid=mid, fine=fine, seam=seam, wet=wet, scr=scr, c=c, tone=tone, chip=chip, crack=crack, own=own)
def finish_floor(n, k, frames=()):
    """frames：黄框 (x0, y0, x1, y1, 线宽)"""
    c, tone = k['c'], k['tone']; mask = V(n, n.new('ShaderNodeValue').outputs[0]); mask.k.default_value = 0.
    for x0, y0, x1, y1, w in frames:
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2; dx, dy = (n.x - cx).abs - hx, (n.y - cy).abs - hy; d = dx.most(dy).abs; mask = mask.most(d.step(w / 2 + .012, w / 2 - .012))
    gone = (k['mid'] * .62 + k['fine'] * .38 + k['scr'] * .20 + k['seam']).step(.60, .67); paint = mask * (1. - gone * .92); c = n.mix(paint, c, n.ramp(k['mid'], (.35, '#a9781c'), (.65, '#e0ae3c'))); r = (.40 + (k['fine'] - .5) * .24 + (k['mid'] - .5) * .3) * (1. - k['wet']) + k['wet'] * .055 + paint * .10; h = (k['fine'] * .30 + k['mid'] * .35) * (1. - k['wet'] * .95) - k['seam'] * 5. - k['chip'] * 2.5 - k['crack'] * 1.5 + paint * .5
    n.done(n.shade(c, tone), r, h=h, deep=.006, edge=0, spec=.55, coat=k['wet'] * .8, glaze=.03)
def stripe(name, colour, gone=.55):
    """刷在地上的线，磨掉的地方看得见底下"""
    n = N(name); mid = n.noise(n.vec(n.x * 3.1, n.y * 3.1, 9.), 6, .74); fine = n.noise(n.vec(n.x * 22., n.y * 22., 8.), 4, .7); a = (mid * .65 + fine * .35).step(gone + .03, gone - .03); n.done(n.shade(colour if isinstance(colour, bpy.types.NodeSocket) else n.mix(0., colour, colour), mid * .7 + .5), .5, h=fine, deep=.001, edge=0); n.put(a, n.b.inputs['Alpha']); return n
def glow(name, colour, power):
    n = N(name); n.b.inputs['Base Color'].default_value = (0, 0, 0, 1); n.b.inputs['Emission Color'].default_value = rgb(colour); n.b.inputs['Emission Strength'].default_value = power; M[name] = n.m; IDX[name] = len(IDX) + 1; return n
def flat(name, colour, rough=.7, metal=0.):
    n = N(name); q = n.noise(P3(n, 7.), 4, .7); n.done(n.shade(n.mix(0., colour, colour), q * .5 + .70), rough + (q - .5) * .2, metal, h=q, deep=.002, edge=.010); return n
def brass(name='brass'):
    n = N(name); q = n.noise(P3(n, 40.), 4, .7); n.done(n.ramp(q * .8 + n.rand * .4 - .1, (.25, '#6b431c'), (.55, '#b98a3a'), (.85, '#e2bd6a')), .22 + q * .16, 1., h=q, deep=.0004, edge=0); return n
def canvas_(name, dark, light, k=170.):
    n = N(name); q = n.noise(P3(n, 3.4), 5, .66); w = (n.x * k + n.y * k * .4).sin * .5 + (n.z * k + n.y * k * .5).sin * .5; n.done(n.ramp(q * .8 + n.rand * .3 - .05, (.3, dark), (.72, light)), .9, h=w * .4 + q * 2., deep=.008, edge=.02, sheen=.2, spec=.15); return n

# ---------- 形 ----------
def fix(me):
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
def add(m, verts, faces, bev=0, smooth=False, seg=2, uv=None):
    me = bpy.data.meshes.new(m); me.from_pydata([tuple(p) for p in verts], [], faces); me.validate(); fix(me); me.update(); me.materials.append(M[m]); lay = me.uv_layers.new(name='uv')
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
def run(m, P, y0, y1, bev=0):
    """xz 平面上的截面 P，顺着 y 拉长"""
    n = len(P); a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if a < 0 else P[::-1]
    return add(m, [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bev)
def across(m, P, x0, x1, bev=0):
    """yz 平面上的截面 P，顺着 x 拉长"""
    n = len(P); a = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if a > 0 else P[::-1]
    return add(m, [(x0, y, z) for y, z in P] + [(x1, y, z) for y, z in P], [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], bev)
def ibeam(cx, zt, w, h, t=.07, f=.10):
    """工字钢的截面：中心 cx，上沿 zt"""
    a, b, z = w / 2, t / 2, zt - h; return [(cx - a, zt), (cx + a, zt), (cx + a, zt - f), (cx + b, zt - f), (cx + b, z + f), (cx + a, z + f), (cx + a, z), (cx - a, z), (cx - a, z + f), (cx - b, z + f), (cx - b, zt - f), (cx - a, zt - f)]
def many(m, items, bev=0):
    """一堆小方块合成一件：(x0,x1,y0,y1,z0,z1)"""
    vs, fs = [], []
    for x0, x1, y0, y1, z0, z1 in items:
        k = len(vs); vs += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; fs += [tuple(k + i for i in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    return add(m, vs, fs, bev)
def studs(m, pts, axis, r=.035, h=.03):
    """一排螺栓头：pts 是位置，axis 是朝哪边鼓 (x 或 -x 或 -y)"""
    a = Vector(axis); q = a.to_track_quat('Z', 'Y'); vs, fs = [], []
    for p in pts:
        k = len(vs); vs += [Vector(p) + q @ Vector((s * r * math.cos(t), s * r * math.sin(t), z)) for s, z in ((1, 0), (1, h * .7), (.72, h)) for t in [math.pi * i / 3 for i in range(6)]]; fs += [(k + j * 6 + i, k + j * 6 + (i + 1) % 6, k + j * 6 + 6 + (i + 1) % 6, k + j * 6 + 6 + i) for j in (0, 1) for i in range(6)] + [tuple(k + 12 + i for i in range(6))]
    return add(m, vs, fs)
