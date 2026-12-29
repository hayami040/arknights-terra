"""活动室的料子和造型工具，room.py、props.py 用。
料子：贴图来自 surfaces.py，再加上三维里才有的东西——缝里积的灰、棱边磨出来的浅色、每一件深浅不同。
造型：没有一件是标准方块。棱是磨圆的，面是不平的，木头和石头各有各的不平法。1 个单位 = 设计稿 100 像素。"""
import math, pathlib, random
import bpy, numpy as np
from mathutils import Vector
TEX = pathlib.Path(__file__).resolve().parents[3] / 'out/orgs/autonomy/tex'
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
LAMPS = []                                                                       # (哪一路光, 开关的插口或灯, 多亮)；三路光分三遍渲


# ── 节点写成算式 ─────────────────────────────────
class S:
    """一个节点的输出，能直接加减乘除"""
    def __init__(s, t, k): s.t, s.k = t, k
    def __add__(s, b): return s.t.math('ADD', s, b)
    __radd__ = __add__
    def __mul__(s, b): return s.t.math('MULTIPLY', s, b)
    __rmul__ = __mul__
    def __sub__(s, b): return s.t.math('SUBTRACT', s, b)
    def __rsub__(s, a): return s.t.math('SUBTRACT', a, s)
    def __truediv__(s, b): return s.t.math('DIVIDE', s, b)
    def clip(s): return s.t.math('ADD', s, 0., clamp=True)
    def ramp(s, a, b): n = s.t.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value, n.inputs[2].default_value = a, b; s.t.put(n.inputs[0], s); return S(s.t, n.outputs[0])
class T:
    """一份料子的节点树"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.nt.nodes.clear(); s.out = s.new('ShaderNodeOutputMaterial'); s.b = s.new('ShaderNodeBsdfPrincipled'); s.nt.links.new(s.b.outputs[0], s.out.inputs[0]); s.g = s.new('ShaderNodeNewGeometry'); s.P = S(s, s.g.outputs['Position']); s.x, s.y, s.z = s.split(s.P); s.nz = s.split(S(s, s.g.outputs['Normal']))[2]; s.each = S(s, s.new('ShaderNodeObjectInfo').outputs['Random']); s.isle = S(s, s.g.outputs['Random Per Island'])
    def new(s, kind): return s.nt.nodes.new(kind)
    def split(s, v): n = s.new('ShaderNodeSeparateXYZ'); s.put(n.inputs[0], v); return [S(s, o) for o in n.outputs]
    def put(s, i, v):
        if isinstance(v, S): s.nt.links.new(v.k, i)
        elif isinstance(v, str): i.default_value = (*lin(v), 1)
        else: i.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: s.put(n.inputs[i], v)
        return S(s, n.outputs[0])
    def shifted(s, scale=(1, 1, 1), seed=0.):
        """世界坐标，每件东西再错开一截，免得两件长一样"""
        q = s.new('ShaderNodeCombineXYZ'); [s.put(i, s.each * k + seed * j) for i, k, j in zip(q.inputs, (37., 53., 29.), (13.1, 7.7, 3.3))]; a = s.new('ShaderNodeVectorMath'); s.put(a.inputs[0], s.P); s.put(a.inputs[1], S(s, q.outputs[0])); n = s.new('ShaderNodeMapping'); s.put(n.inputs[0], S(s, a.outputs[0])); n.inputs['Scale'].default_value = scale; return S(s, n.outputs[0])
    def noise(s, size, detail=6, rough=.58, scale=(1, 1, 1), seed=0., warp=0.): n = s.new('ShaderNodeTexNoise'); s.put(n.inputs['Vector'], s.shifted(scale, seed)); n.inputs['Scale'].default_value = 1 / size; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; return (S(s, n.outputs[0]) - .5) * 3.4
    def cells(s, size, scale=(1, 1, 1), seed=0., kind='DISTANCE_TO_EDGE'): n = s.new('ShaderNodeTexVoronoi'); n.feature = kind; s.put(n.inputs['Vector'], s.shifted(scale, seed)); n.inputs['Scale'].default_value = 1 / size; return S(s, n.outputs[0])
    def mix(s, a, b, f, how='MIX'): n = s.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = how; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return S(s, n.outputs[2])
    def scale(s, c, f): n = s.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; s.put(n.inputs[0], lin(c) if isinstance(c, str) else c); s.put(n.inputs['Scale'], f); return S(s, n.outputs[0])
    def hollow(s, reach=.12): n = s.new('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value = reach; n.samples = 8; return 1 - S(s, n.outputs['AO'])
    def edge(s, r=.016):
        """棱边，磨得到的地方"""
        n = s.new('ShaderNodeBevel'); n.inputs['Radius'].default_value = r; n.samples = 6; d = s.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; s.nt.links.new(n.outputs[0], d.inputs[0]); s.nt.links.new(s.g.outputs['Normal'], d.inputs[1]); return (1 - S(s, d.outputs['Value'])).ramp(.015, .16)
    def picture(s, name, uv, data=False, extend='REPEAT'):
        n = s.new('ShaderNodeTexImage'); im = bpy.data.images.load(str(TEX / f'{name}.png'), check_existing=True)
        if data: im.colorspace_settings.name = 'Non-Color'
        n.image = im; n.extension = extend; n.interpolation = 'Cubic' if data else 'Linear'; s.put(n.inputs[0], uv); return S(s, n.outputs[0])
    def uv(s): return S(s, s.new('ShaderNodeTexCoord').outputs['UV'])
    def bump(s, h, dist, strength=1., normal=None):
        n = s.new('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist; s.put(n.inputs['Height'], h)
        if normal: s.put(n.inputs['Normal'], normal)
        return S(s, n.outputs[0])
    def done(s, colour, rough=.8, normal=None, metal=0., spec=.35, **more):
        s.put(s.b.inputs['Base Color'], colour); s.put(s.b.inputs['Roughness'], rough); s.put(s.b.inputs['Metallic'], metal); s.b.inputs['Specular IOR Level'].default_value = spec
        if normal: s.put(s.b.inputs['Normal'], normal)
        for k, v in more.items(): s.put(s.b.inputs[k.replace('_', ' ')], v)
        return s.m
    def shine(s, colour, e, which): s.put(s.b.inputs['Emission Color'], colour); q = s.b.inputs['Emission Strength']; q.default_value = e; LAMPS.append((which, q, e))


# ── 料子 ─────────────────────────────────
KEEP = {}
def once(f):
    def g(name, *a, **k):
        if name not in KEEP: KEEP[name] = f(name, *a, **k)
        return KEEP[name]
    return g
@once
def wood(name, dark, mid, light, rough=.62, worn=.5, dirt=.6, vary=.30, bump=1., wax=0., paint=None):
    """木头。明暗来自年轮那张图，再分三档上色；棱边磨浅，缝里积黑。paint 是外面刷的漆，用久了掉一块块"""
    t = T(name); r, g, b = t.split(t.picture('木_色', t.uv(), True, 'MIRROR')); q = t.new('ShaderNodeValToRGB'); e = q.color_ramp.elements; e[0].position, e[1].position = .20, .86; e[0].color, e[1].color = (*lin(dark), 1), (*lin(light), 1); k = e.new(.52); k.color = (*lin(mid), 1); t.put(q.inputs[0], r); c = S(t, q.outputs[0]); blot = t.noise(.55, 5, .6, seed=2); fine = t.noise(.05, 5, .62, seed=3); ed = t.edge(.018); deep = t.hollow(.14)
    c = t.scale(c, 1 + (t.each - .5) * vary * 2 + blot * .09); c = t.mix(c, t.scale(dark, .30), g * .72); c = t.mix(c, t.scale(dark, .55), b * .55); c = t.mix(c, light, (ed * (fine * .35 + .55).clip() * worn).clip()); c = t.mix(c, '#120b07', (deep.ramp(.22, .92) * dirt).clip()); h = t.picture('木_高', t.uv(), True, 'MIRROR'); ro = (rough + g * .2 + fine * .04 - blot * .05 - ed * .06).clip(); n = t.bump(h, .030, .85 * bump)
    if paint: chip = (ed * 1.1 + (t.noise(.16, 7, .68, (1, 1, 1), 7) * .55 + t.noise(.5, 4, .5, seed=8) * .35) - .42 + (r - .5) * .5).ramp(.10, .20); coat = t.mix(t.scale(paint, 1 + blot * .10 + fine * .06), t.scale(paint, .62), (deep.ramp(.2, .9) * .8 + (.42 - r).clip() * .9).clip()); c = t.mix(coat, c, chip); n = t.bump(h * .55 - chip * .32, .030, .8)
    return t.done(c, ro, n, spec=.35, Coat_Weight=wax, Coat_Roughness=.32)
@once
def bark(name, dark, light, ends=True):
    """带皮的圆木：竖着一道道裂开的皮。顶上的断面另用 ends()"""
    t = T(name); long = t.noise(.10, 7, .62, (1, 1, .20), 1, .5); wide = t.noise(.45, 5, .6, seed=2); fine = t.noise(.03, 5, .6, seed=4); c = t.mix(dark, light, (long * .42 + wide * .18 + fine * .12 + .45).clip()); c = t.mix(c, t.scale(dark, .35), ((0 - long).ramp(.25, 1.) * .75 + t.hollow(.10).ramp(.2, .9) * .5).clip()); c = t.mix(c, '#8f8a6a', (wide.ramp(.6, 1.4) * fine.ramp(0, .8) * .30)); return t.done(c, .88, t.bump(long * .8 + fine * .2, .040, .9), spec=.2)
@once
def ends(name, dark, light, bk):
    t = T(name); r, g, b = t.split(t.picture('断面_色', t.uv(), True, 'EXTEND')); c = t.mix(dark, light, ((r - .35) * 1.9).clip()); c = t.mix(c, '#1a100a', g * .85); c = t.mix(c, bk, b); return t.done(c, .8, t.bump(t.picture('断面_高', t.uv(), True, 'EXTEND'), .02, .8), spec=.25)
@once
def rock(name, dark, light, unit=.3, crack=.6, soot=0., rough=.88, spec=.3):
    """石头：深浅的斑、细坑、几道裂纹，朝上的面落灰"""
    t = T(name); u = unit; big, mid, fine = t.noise(1.3 * u, 7, .6, seed=1, warp=.5), t.noise(.30 * u, 7, .62, seed=2), t.noise(.06 * u, 5, .62, seed=3); cr = (1 - t.cells(1.1 * u, (1, 1, .7), 2).ramp(0, .035)) * mid.ramp(-.1, .7) * crack; ed = t.edge(.02); deep = t.hollow(.12); c = t.mix(dark, light, (big * .26 + mid * .22 + fine * .16 + (t.each - .5) * .6 + .48).clip()); c = t.mix(c, t.scale(dark, .3), (cr * .8 + deep.ramp(.2, .9) * .75).clip()); c = t.mix(c, t.scale(light, 1.22), (ed * (mid * .4 + .5).clip() * .55).clip()); c = t.mix(c, '#b5a794', t.nz.ramp(.6, .98) * (mid * .35 + .45).clip() * .30)
    if soot: c = t.mix(c, '#15100d', ((big * .25 + mid * .2 + .75) * soot).clip())
    return t.done(c, (rough - ed * .08 + fine * .03).clip(), t.bump(big * .25 + mid * .5 + fine * .22 - cr * .6, .10 * u, .8), spec=spec)
@once
def cloth(name, tint, dark, image=None, rough=.94, sheen=.35, repeat=1.):
    """粗布或织毯：看得见一根根线；褶子朝外的地方磨得浅一点"""
    t = T(name); m = t.new('ShaderNodeMapping'); t.put(m.inputs[0], t.uv()); m.inputs['Scale'].default_value = (repeat,) * 3; uv = S(t, m.outputs[0]); fine, wide = t.noise(.05, 4, .6, seed=1), t.noise(.4, 4, .55, seed=2); c = t.picture(image + '_色', uv) if image else t.mix(dark, tint, ((t.split(t.picture('粗布_色', uv, True))[0] - .40) * 2.3).clip()); c = t.scale(c, 1 + wide * .10 + fine * .04 + (t.each - .5) * .10); c = t.mix(c, t.scale(dark, .4), t.hollow(.10).ramp(.25, .95) * .6); return t.done(c, rough, t.bump(t.picture((image or '粗布') + '_高', uv, True), .012, .75), spec=.12, Sheen_Weight=sheen, Sheen_Roughness=.5, Sheen_Tint=tint)
@once
def metal(name, base, worn, rust, rough=.42, eaten=.35, metal=.9):
    """旧铁、旧铜：暗面发乌，棱上磨亮，咬着锈"""
    t = T(name); big, fine = t.noise(.35, 7, .62, seed=1), t.noise(.035, 5, .62, seed=2); ed = t.edge(.010); deep = t.hollow(.07); ox = (big * .5 + fine * .22 + deep * .5 + (eaten - .5) * 1.5).ramp(.05, .55); c = t.mix(t.scale(base, 1 + big * .10), t.mix(rust, t.scale(rust, .45), (fine * .4 + .5).clip()), ox); c = t.mix(c, worn, (ed * (fine * .4 + .6).clip() * .85).clip()); c = t.mix(c, '#0c0806', deep.ramp(.3, .95) * .7); return t.done(c, (rough + ox * .35 + fine * .05 - ed * .12).clip(), t.bump(fine * .35 + big * .2 - ox * .2, .008, .6), (metal - ox * .7).clip(), .5)
@once
def plain(name, c, rough=.6, spec=.35, vary=.05, **more): t = T(name); f = t.noise(.10, 5, .6, seed=1); g = t.scale(c, 1 + f * vary + (t.each - .5) * vary * 2); return t.done(t.mix(g, t.scale(c, .3), t.hollow(.05).ramp(.3, 1.) * .5), rough, t.bump(f, .006, .5), spec=spec, **more)
@once
def glow(name, c, e, which): t = T(name); t.shine(c, e, which); return t.done('#050302', .9)


# ── 造型 ─────────────────────────────────
_tab = np.random.default_rng(77).random((64, 64, 64)).astype(np.float32) * 2 - 1
def noise3(p, size, seed=0, o=4, gain=.5):
    """点上的随机起伏，约 -1～1"""
    p = np.asarray(p, float) / size + seed * np.array([7.13, 3.71, 11.9]); out = np.zeros(len(p)); a = 1.
    for _ in range(o):
        i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): v = v + _tab[(i[:, 0] + dx) & 63, (i[:, 1] + dy) & 63, (i[:, 2] + dz) & 63] * np.where(dx, f[:, 0], 1 - f[:, 0]) * np.where(dy, f[:, 1], 1 - f[:, 1]) * np.where(dz, f[:, 2], 1 - f[:, 2])
        out += a * v; a *= gain; p = p * 2.03 + 5.1
    return out / 1.1
def mesh(name, v, f, mat=None, smooth=180, at=(0, 0, 0), rot=(0, 0, 0), uv=None):
    me = bpy.data.meshes.new(name); v = np.asarray(v, np.float32)
    if isinstance(f, np.ndarray): n, k = f.shape; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(n * k); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32)); me.update(calc_edges=True)
    else: me.from_pydata(v.tolist(), [], [tuple(int(i) for i in q) for q in f]); me.update()
    if uv is not None: l = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', l); me.uv_layers.new(name='面').data.foreach_set('uv', np.asarray(uv, np.float32)[l].ravel())
    if smooth: me.shade_smooth()
    if smooth and smooth < 180: me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = at; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    return o
def grain(o, axis, R, zoom=1., row=None):
    """把木板贴图贴到一块木料上：纹理顺着 axis，每块取贴图里不同的一条、不同的一段"""
    me = o.data; n = len(me.loops); vi = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nor = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get('normal', nor); nor = np.abs(nor.reshape(-1, 3)); tot = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', tot); nl = np.repeat(nor, tot, 0); p = co[vi]; a, b = [i for i in range(3) if i != axis]
    wide = np.ptp(co, axis=0); k = 240 * zoom; across = np.where(nl[:, a] > nl[:, b], p[:, b], p[:, a]); fit = min(1., 236 / max(k * max(wide[a], wide[b]), 1)); row = R.randrange(14) if row is None else row; flip = R.choice((-1, 1)); shift = R.uniform(300, 2700); room = R.uniform(-1, 1) * (120 - k * fit * max(wide[a], wide[b]) / 2) if k * fit * max(wide[a], wide[b]) < 236 else 0
    u = (p[:, axis] * k * flip + shift + (nl[:, axis] > .8) * across * 2) / 3072; mid = (co.min(0) + co.max(0)) / 2; ac = across - np.where(nl[:, a] > nl[:, b], mid[b], mid[a]); v = 1 - (row + .5 + np.clip(ac * k * fit + room, -122, 122) / 256) / 14; (me.uv_layers.get('面') or me.uv_layers.new(name='面')).data.foreach_set('uv', np.c_[u, v].astype(np.float32).ravel()); return o
def block(w, d, h, r=.02, step=.10, amp=.006, seed=1, rough=.25, sag=0., chip=0.):
    """磨圆了棱、面上不平的一块料，中心在底面正中。返回 (点, 面)"""
    half = np.array([w, d, h]) / 2; r = min(r, half.min() * .9); lines = []
    for a in half: n = max(1, int((a - r) * 2 / step)); lines.append(np.r_[-a, -a + r * .30, -a + r * .7, np.linspace(-a + r, a - r, n + 1), a - r * .7, a - r * .30, a])
    V, F, at = [], [], 0
    for ax in range(3):
        b, c = (ax + 1) % 3, (ax + 2) % 3; B, C_ = np.meshgrid(lines[b], lines[c], indexing='ij'); nb, nc = B.shape; i = np.arange(nb * nc).reshape(nb, nc)
        for s in (-1, 1): p = np.zeros((nb * nc, 3)); p[:, ax] = s * half[ax]; p[:, b], p[:, c] = B.ravel(), C_.ravel(); V.append(p); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F.append((q if s > 0 else q[:, ::-1]) + at); at += len(p)
    V, F = np.vstack(V), np.vstack(F); key = np.round(V * 1e5).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V, F = V[first], inv.ravel()[F]
    core = np.clip(V, -(half - r), half - r); dl = V - core; L = np.linalg.norm(dl, axis=1); m = L > 1e-9; V[m] = core[m] + dl[m] / L[m, None] * r; nrm = np.zeros_like(V); nrm[m] = dl[m] / L[m, None]
    V += nrm * (noise3(V, rough, seed, 4) * amp)[:, None]
    if chip: k = ((np.abs(V) > half - r * 1.6).sum(1) >= 2) * np.clip(noise3(V, .16, seed + 9, 3) - .25, 0, 1); V -= nrm * (k * chip)[:, None]          # 磕掉的棱
    if sag: V[:, 2] -= sag * (1 - (V[:, 0] / half[0]) ** 2)
    V[:, 2] += half[2]; return V, F
def beam(x, y, z, w, d, h, mat, R, axis=0, r=.02, amp=.006, rot=(0, 0, 0), zoom=1., step=.12, sag=0., chip=.012, rough=.30, row=None):
    """一根木料。x、y 是中心，z 是底"""
    v, f = block(w, d, h, r, step, amp, R.randrange(9999), rough, sag, chip); return grain(mesh('木', v, f, mat, 40, (x, y, z), rot), axis, R, zoom, row)
def stone(x, y, z, w, d, h, mat, R, r=.05, amp=.016, rot=(0, 0, 0), chip=.03, step=.05): v, f = block(w, d, h, r, step, amp, R.randrange(9999), .16, 0, chip); return mesh('石', v, f, mat, 46, (x, y, z), rot)
def smoothed(pts, n=6, closed=False):
    P = np.array(pts, float); m = len(P); q = np.vstack([P[-1:], P, P[:2]]) if closed else np.vstack([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]); out = []
    for i in range(1, m + (1 if closed else 0)):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [P[-1]])
def spin(prof, mat, at=(0, 0, 0), n=64, amp=0., size=.2, seed=1, rot=(0, 0, 0), smooth=50, ribs=None, capuv=False, scale=(1, 1, 1)):
    """绕竖轴转一圈。amp 是不匀的程度；ribs(角, 高) 另加的起伏"""
    prof = np.array(prof, float); a = np.arange(n) * math.tau / n; r, z = prof[:, 0][:, None], np.repeat(prof[:, 1][:, None], n, 1); v = np.stack([r * np.cos(a), r * np.sin(a), z], -1).reshape(-1, 3)
    if amp: v[:, :2] *= (1 + noise3(v, size, seed) * amp / np.maximum(np.linalg.norm(v[:, :2], axis=1), .02))[:, None]
    if ribs: q = np.linalg.norm(v[:, :2], axis=1); v[:, :2] *= (1 + ribs(np.arctan2(v[:, 1], v[:, 0]), v[:, 2]) / np.maximum(q, .02))[:, None]
    i = np.arange(len(prof) - 1)[:, None] * n + np.arange(n); j = np.arange(len(prof) - 1)[:, None] * n + (np.arange(n) + 1) % n; f = np.stack([i, j, j + n, i + n], -1).reshape(-1, 4); v = v * scale; ang = np.tile(np.arange(n) / n, len(prof)); return mesh('旋', v, f, mat, smooth, at, rot, uv=np.c_[v[:, 0] * .5 / prof[:, 0].max() + .5, v[:, 1] * .5 / prof[:, 0].max() + .5] if capuv else np.c_[ang, v[:, 2]])
def disc(r, mat, at, rot=(0, 0, 0), n=48, amp=.0, seed=1):
    a = np.arange(n) * math.tau / n; k = 1 + noise3(np.c_[np.cos(a), np.sin(a), a * 0] * r, .2, seed) * amp / r; v = np.vstack([[0, 0, 0], np.c_[r * k * np.cos(a), r * k * np.sin(a), a * 0]]); return mesh('断面', v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], mat, 0, at, rot, uv=np.vstack([[.5, .5], np.c_[.5 + .49 * np.cos(a), .5 + .49 * np.sin(a)]]))
def tube(pts, rad, mat, n=8, twist=0., strands=0, smooth=180, at=(0, 0, 0), rot=(0, 0, 0)):
    """沿线的管子；strands 是几股绳拧在一起"""
    P = np.array(pts, float); m = len(P); rad = np.broadcast_to(np.asarray(rad, float), (m,)); u = np.array([0, 1., 0]); V = []; run = 0.
    for i in range(m):
        d = P[min(i + 1, m - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-12; u = u - d * (u @ d); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.cross(d, (1., 0, 0)); w = np.cross(d, u); a = np.arange(n) * math.tau / n; run += np.linalg.norm(P[i] - P[i - 1]) if i else 0; k = rad[i] * (1 + (.22 * np.cos(strands * a + run * twist) if strands else 0)); V.append(P[i] + np.outer(np.cos(a) * k, u) + np.outer(np.sin(a) * k, w))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; return mesh('管', np.vstack(V), f, mat, smooth, at, rot)
def sheet(fn, nu, nv, mat, thick=.012, uvs=(1, 1), at=(0, 0, 0), rot=(0, 0, 0)):
    """一张布：fn(u, v) 给每一点的位置，u、v 都是 0～1"""
    v_, u_ = np.meshgrid(np.linspace(0, 1, nv + 1), np.linspace(0, 1, nu + 1), indexing='ij'); p = np.stack(np.broadcast_arrays(*fn(u_, v_)), -1).reshape(-1, 3); i = np.arange(nv)[:, None] * (nu + 1) + np.arange(nu); o = mesh('布', p, np.stack([i, i + 1, i + nu + 2, i + nu + 1], -1).reshape(-1, 4), mat, 180, at, rot, uv=np.c_[u_.ravel() * uvs[0], v_.ravel() * uvs[1]])
    if thick: q = o.modifiers.new('厚', 'SOLIDIFY'); q.thickness = thick; q.offset = 0
    return o
def slab(pts, y, d, mat, bevel=.015, seg=3, at=(0, 0, 0), rot=(0, 0, 0)):
    """正面看是一块 (x, z) 的形状，往镜头厚 d"""
    n = len(pts); a = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = list(pts) if a > 0 else list(pts)[::-1]; v = [(px, y - d, pz) for px, pz in pts] + [(px, y, pz) for px, pz in pts]; o = mesh('板', v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat, 35, at, rot)
    if bevel: q = o.modifiers.new('倒角', 'BEVEL'); q.width = bevel; q.segments = seg; q.limit_method = 'ANGLE'
    return o
def lamp(which, kind, at, e, col, size=.2, to=None, size_y=None, falloff=None, only=None, block_=None, spread=None):
    l = bpy.data.lights.new('光', kind); l.color = col if not isinstance(col, str) else lin(col)
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size = size; l.size_y = size_y or size
    else: l.shadow_soft_size = size
    if spread and kind == 'AREA': l.spread = spread
    o = bpy.data.objects.new('光', l); o.location = at; bpy.context.scene.collection.objects.link(o)
    if to is not None: o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if falloff:                                                                  # 按一次方衰减：照得更远，像画里的火光
        l.use_nodes = True; nt = l.node_tree; em = next(n for n in nt.nodes if n.type == 'EMISSION'); q = nt.nodes.new('ShaderNodeLightFalloff'); q.inputs['Strength'].default_value = 1; q.inputs['Smooth'].default_value = .4; nt.links.new(q.outputs[falloff], em.inputs['Strength'])
    if only: o.light_linking.receiver_collection = only
    LAMPS.append((which, l, e)); return o


def room_lights(shape, fx, cx, top, lantern=None, spot=None, only=None, blocker=None, weak=None):
    """照到墙上的几盏灯，屋子和钉在墙上的纸片共用同一套，明暗才对得上。spot 是纸片在墙上的位置：给了就把灯换算到纸片那张台子上"""
    tall = shape == 'tall'; put = (lambda p: p) if spot is None else (lambda p: (p[0] - spot[0], p[2] - spot[1], -p[1]))
    for e, soft in ((370 if tall else 330, True), (44, False)):
        o = lamp('火', 'POINT', put((fx - .10, -2.75, 1.42)), e, '#ff9f58', .75, falloff='Linear', only=only)       # 火光铺到屋里：从炉口前面照出来，影子都往上、往外
        if soft and blocker: o.light_linking.blocker_collection = blocker
    lamp('底', 'AREA', put((cx - (1.6 if tall else 3.4), -9.5, top * (.86 if tall else .80))), 980 if tall else 600, '#c6cbd8', 9, put((cx - (.2 if tall else .8), 0, top * (.56 if tall else .42))), 4.5)           # 很弱的一层冷底光，暗处才看得清是什么
    if lantern: lamp('灯', 'POINT', put(lantern), 74, '#ffbe74', .14)
    w = bpy.data.worlds.new('天'); bpy.context.scene.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*lin('#7f889c'), 1); LAMPS.append(('底', bg.inputs[1], .34))
