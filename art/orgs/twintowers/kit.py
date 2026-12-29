"""崔林特尔梅的石头和造型函数：plaza.py（广场）、plate.py（档案里的版画和徽）共用。只在 Blender 里用。
单位和网页同一套（两塔中心在 x = ±.27 左右），进 Blender 时整体放大 K 倍；贴图坐标用没放大的单位，所以砖缝的大小直接按这套单位写。"""
import math, random
import bpy, numpy as np
from mathutils import Vector
K = 10.
M, IDX = {}, {}
sc = lambda: bpy.context.scene

def rgb(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return (*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1)

# ---------- 材质 ----------
class N:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; g = s.new('ShaderNodeNewGeometry'); s.pos, s.nor, s.isl = g.outputs['Position'], g.outputs['Normal'], g.outputs['Random Per Island']; s.uv = s.new('ShaderNodeUVMap').outputs[0]
    def new(s, k, **kw):
        n = s.t.nodes.new(k)
        for a, v in kw.items(): setattr(n, a, v)
        return n
    def link(s, a, b): s.t.links.new(a, b)
    def put(s, sock, v):
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, str): sock.default_value = rgb(v)
        elif isinstance(v, tuple): sock.default_value = v
        else: s.link(v, sock)
    def noise(s, scale, det=4, rough=.6, src=None, warp=0):
        m = s.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = scale if isinstance(scale, tuple) else (scale,) * 3; s.link(src or s.pos, m.inputs[0]); n = s.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; s.link(m.outputs[0], n.inputs[0]); return n.outputs[0]
    def op(s, op, a, b=0., clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return n.outputs[0]
    def ramp(s, f, *st):
        n = s.new('ShaderNodeValToRGB'); e = n.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = rgb(c) if isinstance(c, str) else (c, c, c, 1)
        s.link(f, n.inputs[0]); return n.outputs[0]
    def mix(s, f, a, b, blend='MIX'): n = s.new('ShaderNodeMix', data_type='RGBA', blend_type=blend); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def ao(s, dist, inside=False, samples=4): n = s.new('ShaderNodeAmbientOcclusion', samples=samples, inside=inside); n.inputs['Distance'].default_value = dist; return n.outputs['AO']
    def brick(s, w, h, gap, seed=.0):
        """砖缝：返回（每块深浅，缝）"""
        m = s.new('ShaderNodeMapping'); m.inputs['Location'].default_value = (seed, seed * .37, 0); s.link(s.uv, m.inputs[0]); b = s.new('ShaderNodeTexBrick', offset=.5, offset_frequency=2, squash=1.); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = w; b.inputs['Row Height'].default_value = h; b.inputs['Mortar Size'].default_value = gap; b.inputs['Mortar Smooth'].default_value = .35; b.inputs['Bias'].default_value = 0
        for i, v in (('Color1', 0.), ('Color2', 1.), ('Mortar', .5)): b.inputs[i].default_value = (v, v, v, 1)
        s.link(m.outputs[0], b.inputs['Vector']); return b.outputs['Color'], b.outputs['Fac']
    def done(s, color, rough=.75, height=None, dist=.02, edge=0., name=None, metal=0.):
        s.put(s.b.inputs['Base Color'], color); s.put(s.b.inputs['Roughness'], rough); s.b.inputs['Metallic'].default_value = metal; nor = None
        if edge: bv = s.new('ShaderNodeBevel', samples=4); bv.inputs['Radius'].default_value = edge * K; nor = bv.outputs[0]
        if height is not None:
            n = s.new('ShaderNodeBump'); n.inputs['Distance'].default_value = dist; s.link(height, n.inputs['Height'])
            if nor: s.link(nor, n.inputs['Normal'])
            nor = n.outputs[0]
        if nor: s.link(nor, s.b.inputs['Normal'])
        k = name or s.m.name; M[k] = s.m; IDX[k] = len(IDX) + 1; return s.m

def stone(name, dark, mid, light, joint=None, stain=.35, grime=.55, grain=9., rough=.78, bump=.012, edge=.0006, stain_color='#2a2320', island=.0, seam=.55, worn=.35, pits=0.):
    """老石头：大片深浅、每块砖不一样、缝往里凹、从上往下的水痕、凹处积灰、棱角磨亮"""
    n = N(name); big = n.noise(1.1, 5, .62); fine = n.noise(grain, 6, .72); f = n.op('ADD', n.op('MULTIPLY', big, .62), n.op('MULTIPLY', fine, .38)); h = n.op('MULTIPLY', fine, .8)
    if joint:
        tone, gap = n.brick(*joint); f = n.op('ADD', f, n.op('MULTIPLY', n.op('SUBTRACT', tone, .5), .17)); h = n.op('SUBTRACT', n.op('ADD', h, n.op('MULTIPLY', tone, .28)), n.op('MULTIPLY', gap, 1.5))
    if island: f = n.op('ADD', f, n.op('MULTIPLY', n.op('SUBTRACT', n.isl, .5), island))
    c = n.ramp(f, (.30, dark), (.50, mid), (.70, light))
    if joint: c = n.mix(n.op('MULTIPLY', gap, seam), c, stain_color)
    if stain:                                                                               # 雨水痕：竖着拉长的噪点，再乘一层大斑
        s_ = n.op('MULTIPLY', n.ramp(n.noise((7., 7., .55), 6, .7, warp=.6), (.44, 0.), (.66, 1.)), n.ramp(n.noise(.8, 4, .6), (.36, .15), (.62, 1.))); c = n.mix(n.op('MULTIPLY', s_, stain), c, stain_color)
    if pits:                                                                                # 风化的小坑：一片片聚在一起的黑点
        c = n.mix(n.op('MULTIPLY', n.op('MULTIPLY', n.ramp(n.noise((26., 26., 17.), 5, .75), (.47, 0.), (.60, 1.)), n.ramp(n.noise((2.4, 2.4, 1.1), 4, .65), (.45, 0.), (.62, 1.))), pits), c, stain_color)
    if grime: c = n.mix(n.ramp(n.ao(.16), (.35, grime), (.92, 0.)), c, stain_color)                      # 凹处的积灰
    if worn: c = n.mix(n.op('MULTIPLY', n.ramp(n.ao(.05, True), (.45, worn), (.80, 0.)), n.ramp(n.noise(5., 5, .7), (.35, .2), (.6, 1.))), c, n.ramp(fine, (.3, light), (.7, '#fff4e0')))     # 磨亮的棱
    return n.done(c, rough, h, bump, edge)

def slate(name, dark, mid, light, rough=.42, island=.5, edge=.0004):
    """黑塔的石瓦：一片片深浅不一，带一点硬石头的亮"""
    n = N(name); fine = n.noise((16., 16., 9.), 6, .7); f = n.op('ADD', n.op('ADD', n.op('MULTIPLY', n.noise(1.4, 5, .6), .45), n.op('MULTIPLY', fine, .33)), n.op('MULTIPLY', n.isl, island * .5)); c = n.ramp(f, (.34, dark), (.55, mid), (.80, light)); c = n.mix(n.ramp(n.ao(.07), (.25, .75), (.85, 0.)), c, '#0b0809')
    r = n.op('ADD', n.op('MULTIPLY', n.isl, .16), n.op('ADD', n.op('MULTIPLY', fine, .22), rough - .19)); return n.done(c, r, fine, .010, edge)

def plain(name, color, emit=0., rough=.8, metal=0., base='#1a1412'):
    n = N(name)
    if emit: n.b.inputs['Emission Color'].default_value = rgb(color); n.b.inputs['Emission Strength'].default_value = emit; color = base
    return n.done(color, rough, metal=metal)

def cloth(name, dark, mid, light):
    n = N(name); w = n.new('ShaderNodeTexWave', wave_type='BANDS', bands_direction='X'); w.inputs['Scale'].default_value = 420; n.link(n.uv, w.inputs[0]); fine = n.noise(26., 5, .7); c = n.ramp(n.op('ADD', n.op('MULTIPLY', n.noise(2.2, 5, .6), .7), n.op('MULTIPLY', fine, .3)), (.32, dark), (.52, mid), (.72, light)); c = n.mix(n.ramp(n.ao(.12), (.2, .7), (.9, 0.)), c, '#230807')
    n.b.inputs['Sheen Weight'].default_value = .35; n.b.inputs['Sheen Roughness'].default_value = .45; n.b.inputs['Sheen Tint'].default_value = rgb('#ff9a78'); return n.done(c, .78, n.op('ADD', fine, n.op('MULTIPLY', w.outputs[1], .3)), .006)

def leaves(name, dark, mid, light):
    n = N(name); c = n.ramp(n.op('ADD', n.op('MULTIPLY', n.isl, .6), n.op('MULTIPLY', n.noise(3., 3), .4)), (.25, dark), (.5, mid), (.85, light)); n.b.inputs['Subsurface Weight'].default_value = 0; return n.done(c, .7)

# ---------- 网格 ----------
def mesh(name, V, F, uv=None, smooth=None, k=K):
    """V 用没放大的单位；没给贴图坐标就按每个面的朝向自己铺：墙面横着量、竖着用高度"""
    me = bpy.data.meshes.new(name); V = np.asarray(V, float).reshape(-1, 3); me.from_pydata((V * k).tolist(), [], F); me.update(); nl, nf = len(me.loops), len(me.polygons)
    if nl:
        vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi); nn = np.empty(nf * 3); me.polygons.foreach_get('normal', nn); nn = nn.reshape(-1, 3); tot = np.empty(nf, int); me.polygons.foreach_get('loop_total', tot); fn = np.repeat(nn, tot, 0); P = V[vi]
        h = np.stack([-fn[:, 1], fn[:, 0]], -1); L = np.linalg.norm(h, axis=1, keepdims=True); flat = np.abs(fn[:, 2]) > .8; h = np.where(L > 1e-6, h / np.maximum(L, 1e-6), 0); U = np.where(flat, P[:, 0], (P[:, :2] * h).sum(1)); W = np.where(flat, P[:, 1], P[:, 2]); q = me.uv_layers.new(name='uv'); q.data.foreach_set('uv', np.stack([U, W], -1).ravel())
    me.materials.append(M[name]); o = bpy.data.objects.new(name, me); sc().collection.objects.link(o); o.pass_index = IDX[name]
    if smooth: me.polygons.foreach_set('use_smooth', [True] * nf); me.set_sharp_from_angle(angle=math.radians(smooth))
    return o

class Bag:
    """按材质攒零件，最后一次性出网格"""
    def __init__(s, T=None): s.d = {}; s.T = T or (lambda x, y, z: (x, y, z))
    def add(s, k, V, F, T=None):
        T = T or s.T; A, Q = s.d.setdefault(k, ([], [])); n = len(A); A += [T(*v) for v in V]; Q += [tuple(i + n for i in f) for f in F]
    def box(s, k, x0, x1, y0, y1, z0, z1, T=None, top=None):
        """top=(x 收多少, y 收多少)：上面收小，成斜顶"""
        a, b = top or (0, 0); s.add(k, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0 + a, y0 + b, z1), (x1 - a, y0 + b, z1), (x1 - a, y1 - b, z1), (x0 + a, y1 - b, z1)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], T)
    def loft(s, k, rings, cap=(False, True), T=None, closed=True):
        n = len(rings[0]); m = n if closed else n - 1; F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(m)]
        if cap[0]: F.append(tuple(range(n - 1, -1, -1)))
        if cap[1]: F.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        s.add(k, [p for r in rings for p in r], F, T)
    def lathe(s, k, x, y, prof, n=10, a=0., T=None, cap=(False, True)): s.loft(k, [[(x + r * math.cos(a + i * 2 * math.pi / n), y + r * math.sin(a + i * 2 * math.pi / n), z) for i in range(n)] for r, z in prof], cap, T)
    def tube(s, k, path, rad, n=8, flat=1., T=None, up=(0, 0, 1)):
        """沿一条路走的管子，两头收尖。rad 可以是数或一串数；flat 把截面压扁"""
        P = np.asarray(path, float); m = len(P); R = np.broadcast_to(np.asarray(rad, float), (m,)); t = np.gradient(P, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); u = np.cross(t, np.asarray(up, float)); bad = np.linalg.norm(u, axis=1) < 1e-3; u[bad] = np.cross(t[bad], (1., .2, 0)); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(t, u); A = np.arange(n) * 2 * np.pi / n
        s.loft(k, [[tuple(P[j] + R[j] * (np.cos(a) * u[j] + np.sin(a) * v[j] * flat)) for a in A] for j in range(m)], (True, True), T)
    def shard(s, k, p, q, side, w, t, at=.3, root=.5, T=None):
        """扁的石刃：p 根，q 尖，side 宽的方向，w 最宽，t 最厚，中间一道棱"""
        p, q, side = (np.asarray(e, float) for e in (p, q, side)); d = q - p; side = side - d * (side @ d) / (d @ d); side /= np.linalg.norm(side); nn = np.cross(d, side); nn /= np.linalg.norm(nn); c = p + d * at; V = [p - side * w * root / 2, p + nn * t * .5, p + side * w * root / 2, p - nn * t * .5, c - side * w / 2, c + nn * t / 2, c + side * w / 2, c - nn * t / 2, q]
        s.add(k, [tuple(e) for e in V], [(3, 2, 1, 0), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8)], T)
    def out(s, smooth=()): return {k: mesh(k, V, F, smooth=smooth.get(k) if isinstance(smooth, dict) else (40 if k in smooth else None)) for k, (V, F) in s.d.items() if F}

def spline(pts, n):
    """过这些点的一条顺的曲线，均匀取 n 个"""
    P = np.asarray(pts, float); Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); out = []
    for i in range(len(P) - 1):
        a, b, c, d = Q[i:i + 4]
        for t in np.linspace(0, 1, 24, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out + [P[-1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, L[-1], n), L, out[:, i]) for i in range(3)], -1)

def carve(bag, name, voxel, amount=.02, size=.10, smooth_steps=2, T=None):
    """把一堆互相穿插的管子、叶子融成一整块石雕：先按小方格重新连面，再磨一下、揉出刀痕"""
    V, F = bag.d[name]; o = mesh(name, V, F, smooth=60); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel * K; r.use_smooth_shade = True
    if smooth_steps: q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = smooth_steps
    for i, (a, s_) in enumerate(((amount, size), (amount * .45, size * .35))):
        tx = bpy.data.textures.new(f'{name}{i}', 'CLOUDS'); tx.noise_scale = s_; tx.noise_depth = 3; d = o.modifiers.new(f'd{i}', 'DISPLACE'); d.texture = tx; d.strength = a; d.mid_level = .5; d.texture_coords = 'GLOBAL'
    return o
