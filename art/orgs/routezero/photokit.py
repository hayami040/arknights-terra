"""旅途照片的三维工具：真材质（锈、积灰、磨边、缝里的脏）、岩石、草、瓶树、起伏的地、渲好的天。photos.py 用。
长度单位随景；坐标 +X 右、+Y 往远处、+Z 上。材质都按世界坐标取纹理，所以同一种材质到处能用，不会重复。"""
import math, pathlib, random, sys
import bpy, bmesh, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import kit as K
lin = K.lin
rad = math.radians


# ── 节点写成算式 ─────────────────────────────────
class S:
    """一个节点的输出，能直接加减乘除"""
    def __init__(s, t, sock): s.t, s.k = t, sock
    def _m(s, op, b=None, c=None, clamp=False): return s.t.math(op, s, b, c, clamp)
    def __add__(s, b): return s._m('ADD', b)
    __radd__ = __add__
    def __mul__(s, b): return s._m('MULTIPLY', b)
    __rmul__ = __mul__
    def __sub__(s, b): return s._m('SUBTRACT', b)
    def __rsub__(s, a): return s.t.math('SUBTRACT', a, s)
    def __truediv__(s, b): return s._m('DIVIDE', b)
    def __pow__(s, b): return s._m('POWER', b)
    def abs(s): return s._m('ABSOLUTE')
    def clip(s): return s._m('ADD', 0., None, True)
    def ramp(s, a, b):
        n = s.t.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs['From Min'].default_value, n.inputs['From Max'].default_value = a, b; s.t.set(n.inputs[0], s); return S(s.t, n.outputs[0])


class T:
    """一份材质的节点树"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.nt.nodes.clear(); s.out = s.new('ShaderNodeOutputMaterial'); s.b = s.new('ShaderNodeBsdfPrincipled'); s.nt.links.new(s.b.outputs[0], s.out.inputs[0]); g = s.new('ShaderNodeNewGeometry'); s.g = g
        s.P, s.N, s.isle = S(s, g.outputs['Position']), S(s, g.outputs['Normal']), S(s, g.outputs['Random Per Island']); q = s.new('ShaderNodeSeparateXYZ'); s.set(q.inputs[0], s.P); s.x, s.y, s.z = (S(s, o) for o in q.outputs); q = s.new('ShaderNodeSeparateXYZ'); s.set(q.inputs[0], s.N); s.nz = S(s, q.outputs[2])
    def new(s, kind): return s.nt.nodes.new(kind)
    def set(s, sock, v):
        if isinstance(v, S): s.nt.links.new(v.k, sock)
        elif isinstance(v, str): sock.default_value = (*lin(v), 1)
        else: sock.default_value = v
    def math(s, op, a, b=None, c=None, clamp=False):
        n = s.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is not None: s.set(n.inputs[i], v)
        return S(s, n.outputs[0])
    def vec(s, scale=(1, 1, 1), move=(0, 0, 0), of=None):
        n = s.new('ShaderNodeMapping'); s.set(n.inputs[0], of or s.P); n.inputs['Scale'].default_value = scale; n.inputs['Location'].default_value = move; return S(s, n.outputs[0])
    def noise(s, size, detail=6, rough=.58, scale=(1, 1, 1), seed=0., warp=0., of=None):
        """-1～1 上下的随机花纹，size 是大约多长一个起伏"""
        n = s.new('ShaderNodeTexNoise'); s.set(n.inputs['Vector'], s.vec(scale, (seed * 13.1, seed * 7.7, seed * 3.3), of)); n.inputs['Scale'].default_value = 1 / size; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; return (S(s, n.outputs[0]) - .5) * 3.4
    def cells(s, size, scale=(1, 1, 1), seed=0., kind='DISTANCE_TO_EDGE'):
        n = s.new('ShaderNodeTexVoronoi'); n.feature = kind; s.set(n.inputs['Vector'], s.vec(scale, (seed * 5.1, seed * 2.7, seed * 9.3))); n.inputs['Scale'].default_value = 1 / size; return S(s, n.outputs[0])
    def mix(s, a, b, f, how='MIX'):
        n = s.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = how; n.clamp_factor = True; s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return S(s, n.outputs[2])
    def scale(s, colour, f):
        n = s.new('ShaderNodeVectorMath'); n.operation = 'SCALE'
        if isinstance(colour, str): n.inputs[0].default_value = lin(colour)
        else: s.set(n.inputs[0], colour)
        s.set(n.inputs['Scale'], f); return S(s, n.outputs[0])
    def hollow(s, reach=.3):
        """缝里、角落里有多暗：0 敞着，1 最深"""
        n = s.new('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value = reach; n.samples = 6; return 1 - S(s, n.outputs['AO'])
    def edge(s, r=.02):
        """棱边：磨得到的地方。返回 (棱边程度, 磨圆了的法线)"""
        n = s.new('ShaderNodeBevel'); n.inputs['Radius'].default_value = r; n.samples = 5; d = s.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; s.nt.links.new(n.outputs[0], d.inputs[0]); s.nt.links.new(s.g.outputs['True Normal'], d.inputs[1]); return (1 - S(s, d.outputs['Value'])).ramp(.02, .22), S(s, n.outputs[0])
    def bump(s, height, dist, strength=1., normal=None):
        n = s.new('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist; s.set(n.inputs['Height'], height)
        if normal: s.set(n.inputs['Normal'], normal)
        return S(s, n.outputs[0])
    def finish(s, colour, rough=.8, normal=None, metal=0., spec=.4, **more):
        s.set(s.b.inputs['Base Color'], colour); s.set(s.b.inputs['Roughness'], rough); s.set(s.b.inputs['Metallic'], metal); s.b.inputs['Specular IOR Level'].default_value = spec
        if normal: s.set(s.b.inputs['Normal'], normal)
        for k, v in more.items(): s.set(s.b.inputs[k.replace('_', ' ')], v)
        return s.m


# ── 材质 ─────────────────────────────────
RUST = ('#3a1d14', '#7d3a1f', '#b8622f')


def steel(name, colour, rough=.6, rust=.5, unit=1., dust=.45, soil='#c9a683', glow=0, plates=None, vary=.20, ribs=0):
    """刷过漆又锈了的钢：每块板深浅不同，往下淌的锈，边上磨亮，缝里积黑，朝上的面落灰。unit 是景里一块钢板大约多高"""
    t = T(name); u = unit; e, bent = t.edge(.018 * u); blotch = t.noise(1.5 * u, 8, .62, seed=1.3, warp=.4); drip = t.noise(.34 * u, 6, .6, (1, 1, .07), 2.1); fine = t.noise(.10 * u, 6, .65, seed=4); dirt = t.hollow(.5 * u)
    base = t.scale(colour, 1 + (t.isle - .5) * vary * 2 + blotch * .10 + fine * .05); base = t.mix(base, t.scale(colour, .52), (drip * .5 + blotch * .4).ramp(.05, 1.0) * .55)
    amount = (blotch * .62 + drip * .42 + fine * .16 + (t.isle - .5) * .7 + dirt * .55 + e * .30 + (rust - .5) * 1.7).ramp(.10, .62); tone = (fine * .55 + blotch * .35 + .5).clip(); ox = t.mix(t.mix(RUST[0], RUST[1], tone.ramp(.1, .55)), RUST[2], tone.ramp(.55, 1.05) * .75); c = t.mix(base, ox, amount * min(1, .45 + rust))
    soot = (t.noise(.8 * u, 6, .6, (1, 1, .10), 11) * .7 + blotch * .3).ramp(.05, 1.1); c = t.mix(c, t.scale(c, .42), soot * .60); bare = e * (fine * .6 + .5).ramp(.25, .8); c = t.mix(c, '#a39a90', bare * .55); c = t.mix(c, '#17120f', (dirt.ramp(.18, .85) * .80)); height = fine * .35 - amount * .35 + blotch * .25
    if plates:                                                                        # 大板面上再分小板：缝、铆钉
        w, h = plates; col = t.new('ShaderNodeTexBrick'); col.offset_frequency = 2; col.squash = 1.6; col.squash_frequency = 3; ang = t.math('ARCTAN2', t.y, t.x); v = t.new('ShaderNodeCombineXYZ'); t.set(v.inputs[0], (t.x + t.y * .6)); t.set(v.inputs[1], t.z); t.nt.links.new(v.outputs[0], col.inputs['Vector'])
        for k, q in (('Scale', 1.), ('Mortar Size', .012 * u), ('Mortar Smooth', .3), ('Brick Width', w), ('Row Height', h)): col.inputs[k].default_value = q
        col.inputs['Color1'].default_value = (.35, .35, .35, 1); col.inputs['Color2'].default_value = (.65, .65, .65, 1); seam = S(t, col.outputs['Fac']); c = t.mix(c, t.scale(c, .28), seam * .85); c = t.scale(c, .82 + S(t, col.outputs['Color']) * .36); height = height - seam * 2.2
    if ribs: height = height + t.math('SINE', (t.x + t.y * .7) * (math.tau / ribs)) * 1.6
    lay = (t.nz.ramp(.55, .95) * (fine * .3 + blotch * .25 + .75).clip()); c = t.mix(c, soil, lay * dust); n = t.bump(height, .035 * u, .55, bent)
    more = {}
    if glow: more = dict(Emission_Color=colour, Emission_Strength=glow)
    return t.finish(c, (rough + amount * .28 + lay * .3 - bare * .2).clip(), n, metal=(.25 - amount * .3 + bare * .4).clip(), spec=.45, **more)


def plaster(name, colour, unit=1., stain='#b79b7e', dirty=.5):
    """抹灰墙：不平、有补丁，檐下和墙脚有水渍"""
    t = T(name); u = unit; _, bent = t.edge(.02 * u); big, fine, drip = t.noise(1.8 * u, 6, .55, seed=3), t.noise(.12 * u, 7, .62, seed=5), t.noise(.30 * u, 5, .6, (1, 1, .06), 8); dirt = t.hollow(.45 * u); c = t.scale(colour, 1 + big * .07 + fine * .05 + (t.isle - .5) * .10); c = t.mix(c, stain, ((drip * .5 + big * .4).ramp(.10, .95) * .42 + dirt.ramp(.15, .8) * .55) * dirty); chip = (t.noise(.5 * u, 8, .7, seed=9)).ramp(.86, .98); c = t.mix(c, '#a5825f', chip * .7 * dirty); return t.finish(c, .92, t.bump(fine * .5 + big * .8 - chip * 1.2, .03 * u, .6, bent), spec=.2)


def rock(name, dark, light, unit=1., strata=.5, dust='#d2ac82', dusty=.5, cracks=1.):
    """石头：层理、裂缝、风化的浅色面，朝上的面落沙"""
    t = T(name); u = unit; big, mid, fine = t.noise(1.2 * u, 8, .6, seed=1, warp=.6), t.noise(.28 * u, 8, .62, seed=2), t.noise(.05 * u, 5, .6, seed=3); layer = t.noise(.22 * u, 5, .55, (.10, .10, 1), 6, 1.2); crack = 1 - t.cells(.55 * u, (1, 1, .6), 2).ramp(.0, .05); dirt = t.hollow(.35 * u); c = t.mix(dark, light, (big * .30 + mid * .26 + layer * strata * .55 + fine * .12 + (t.isle - .5) * .5 + .46).clip()); c = t.mix(c, t.scale(dark, .35), (crack * mid.ramp(-.2, .6) * .7 * cracks + dirt.ramp(.2, .9) * .7).clip()); lay = t.nz.ramp(.45, .95) * (mid * .4 + .7).clip(); c = t.mix(c, dust, lay * dusty); return t.finish(c, .95, t.bump(big * .4 + mid * .55 + fine * .16 + layer * strata * .9 - crack * .5 * cracks, .10 * u, .8), spec=.25)


def soil(name, dark, mid_, light, unit=1., extra=None):
    """干土地：大块的深浅、细砂、小石子的影子。extra(t, 颜色, 高低) 可以在上面再加路、车辙"""
    t = T(name); u = unit; big, mid, fine, grit = t.noise(9 * u, 7, .55, (1, .6, 1), 1, .5), t.noise(1.3 * u, 7, .6, seed=2), t.noise(.16 * u, 6, .65, seed=3), t.cells(.055 * u, seed=4, kind='F1'); c = t.mix(dark, mid_, (big * .42 + mid * .30 + .55).clip()); c = t.mix(c, light, (big * .25 - mid * .35 + fine * .28 + .28).clip() * .8); stone = 1 - grit.ramp(.16, .34); c = t.mix(c, t.scale(dark, .6), stone * fine.ramp(.0, .7) * .55); h = mid * .6 + fine * .30 + stone * .30
    if extra: c, h = extra(t, c, h)
    return t.finish(c, .97, t.bump(h, .05 * u, .75), spec=.15)


def timber(name, colour, unit=1., dirty=.5):
    t = T(name); u = unit; e, bent = t.edge(.02 * u); grain = t.noise(.05 * u, 6, .6, (1, 1, .12), 1); wide = t.noise(.7 * u, 5, .6, seed=2); dirt = t.hollow(.3 * u); c = t.scale(colour, 1 + grain * .20 + wide * .16 + (t.isle - .5) * .5); c = t.mix(c, '#b9a58c', (e * .5 + (grain + wide).ramp(.6, 1.5) * .4).clip()); c = t.mix(c, '#1c130d', dirt.ramp(.15, .8) * .8 * (.5 + dirty)); return t.finish(c, .85, t.bump(grain, .02 * u, .8, bent), spec=.25)


def leaf(name, colour, other):
    t = T(name); big = t.noise(1.4, 4, .5, seed=2); c = t.mix(colour, other, (t.isle * .8 + big * .3).clip()); c = t.scale(c, .75 + t.isle * .5); t.b.inputs['Subsurface Weight'].default_value = 0; m = t.finish(c, .62, spec=.35); tr = t.new('ShaderNodeBsdfTranslucent'); t.set(tr.inputs[0], t.scale(c, 1.5)); mx = t.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .32; t.nt.links.new(t.b.outputs[0], mx.inputs[1]); t.nt.links.new(tr.outputs[0], mx.inputs[2]); t.nt.links.new(mx.outputs[0], t.out.inputs[0]); return m


def bark(name, colour, dark):
    """瓶树皮：光的，带竖褶和一圈圈的皱"""
    t = T(name); long = t.noise(.22, 7, .6, (1, 1, .14), 1, .4); wide = t.noise(1.1, 6, .6, seed=2); ring = t.noise(.10, 4, .5, (.12, .12, 1), 3); fine = t.noise(.05, 5, .6, seed=4); c = t.mix(dark, colour, (long * .34 + wide * .34 + fine * .10 + .62).clip()); c = t.mix(c, '#d9b08a', (wide * .5 - long * .3).ramp(.35, 1.0) * .45); c = t.mix(c, '#2a1c14', t.hollow(.4).ramp(.2, .85) * .75); return t.finish(c, .8, t.bump(long * .9 + ring * .35 + fine * .2, .06, .9), spec=.3)


# ── 造型 ─────────────────────────────────
def fbm(x, y, seed, n=5, gain=.5):
    out, amp = np.zeros(np.broadcast(x, y).shape), 1.; table = np.random.default_rng(seed).random((256, 256)) * 2 - 1
    for k in range(n):
        u, v = x * 2 ** k + 17.3 * k, y * 2 ** k + 9.1 * k; i, j = np.floor(u), np.floor(v); fu, fv = u - i, v - j; fu, fv = fu ** 3 * (fu * (fu * 6 - 15) + 10), fv ** 3 * (fv * (fv * 6 - 15) + 10); i, j = i.astype(int) & 255, j.astype(int) & 255; a, b = (i + 1) & 255, (j + 1) & 255
        out += amp * ((table[j, i] * (1 - fu) + table[j, a] * fu) * (1 - fv) + (table[b, i] * (1 - fu) + table[b, a] * fu) * fv); amp *= gain
    return out / 1.6


def obj(name, v, f, mat, smooth=None, index=11):
    me = bpy.data.meshes.new(name)
    if isinstance(f, np.ndarray):
        n, k = f.shape; me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(n * k); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32)); me.update(calc_edges=True); me.validate()
    else: me.from_pydata([tuple(p) for p in v], [], f); me.update()
    if smooth is not None:
        me.shade_smooth()
        if smooth < 180: me.set_sharp_from_angle(angle=rad(smooth))
    o = bpy.data.objects.new(name, me); K.link(o); o.pass_index = index
    if mat: me.materials.append(mat)
    return o


def ground(mat, height, eye, near=.8, far=900, fan=36, nx=520, ny=620, index=1):
    """从镜头脚下铺开的扇形地面：近处的格子细，远处的粗。height(x, y) 给高低"""
    d = near * (far / near) ** np.linspace(0, 1, ny); a = np.radians(np.linspace(-fan, fan, nx)); D, A = np.meshgrid(d, a, indexing='ij'); X, Y = eye[0] + D * np.tan(A), eye[1] + D; Z = height(X, Y); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); return obj('地', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i, i + 1, i + nx + 1, i + nx], 1), mat, 180, index)


def stones(kind, n=9, seed=1, flat=.72, sub=4):
    """n 块不同的石头，只当模子：随机的平面一刀刀切出棱，再加细碎的坑洼"""
    out, r = [], np.random.default_rng(seed)
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new('石'); bm.to_mesh(me); bm.free(); v = np.array([p.co[:] for p in me.vertices]); v *= r.uniform([.8, .8, flat * .7], [1.25, 1.1, flat * 1.1])
        for _ in range(16): d = r.normal(size=3); d /= np.linalg.norm(d); h = r.uniform(.50, .84); over = v @ d - h * (.7 + .3 * abs(d[2])); v -= np.where(over > 0, over, 0)[:, None] * d * .96
        rough = fbm(v[:, 0] * 2.6 + v[:, 2] * 1.7, v[:, 1] * 2.6 - v[:, 2] * 1.3, seed * 31 + k, 5); v *= (1 + rough * .085)[:, None]; me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.shade_smooth(); me.set_sharp_from_angle(angle=rad(28)); me.materials.append(kind if not isinstance(kind, (list, tuple)) else kind[k % len(kind)]); out.append(me)
    return out


def strew(meshes, spots, index=11):
    """把模子按 (x, y, z, 大小, 转角[, 歪]) 撒出去，都共用同一份网格"""
    for i, (x, y, z, s, a, *lean) in enumerate(spots):
        o = bpy.data.objects.new('撒', meshes[i % len(meshes)]); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.scale = (s, s, s) if np.isscalar(s) else s; o.rotation_euler = (lean[0] if lean else 0, lean[1] if len(lean) > 1 else 0, a); o.pass_index = index


def grass(mats, n=8, seed=1, blades=46, spread=.32, high=1., wide=.012, bend=.55):
    """n 丛草的模子，高约 1：每片叶子弯下来，根部密"""
    out, r = [], np.random.default_rng(seed)
    for k in range(n):
        V, F = [], []
        for _ in range(blades):
            a, q = r.uniform(0, 6.283), spread * r.random() ** .7; x, y = q * math.cos(a), q * math.sin(a); a += r.normal(0, .5); h = high * r.uniform(.45, 1.) * (1 - q * .5); b = bend * r.uniform(.3, 1.4); w = wide * r.uniform(.6, 1.4); s = r.uniform(0, 3.14); base = len(V)
            for j in range(5): f = j / 4; px, py, pz = x + math.cos(a) * b * h * f ** 2, y + math.sin(a) * b * h * f ** 2, h * (f - .28 * b * f ** 2); e = w * (1 - f * .9); V += [(px - e * math.cos(s), py - e * math.sin(s), pz), (px + e * math.cos(s), py + e * math.sin(s), pz)]
            F += [(base + 2 * j, base + 2 * j + 1, base + 2 * j + 3, base + 2 * j + 2) for j in range(4)]
        me = bpy.data.meshes.new('草'); me.from_pydata(V, [], F); me.update(); me.shade_smooth(); me.materials.append(mats[k % len(mats)]); out.append(me)
    return out


def bush(mats, n=5, seed=3, leaves=900, size=.030, twig=None, flat=.6):
    """n 丛灌木的模子，半径约 1：一把细枝，外面一层碎叶"""
    out, r = [], np.random.default_rng(seed)
    for k in range(n):
        clumps = r.normal(size=(9, 3)) * (.42, .42, .25) + (0, 0, .42); c = clumps[r.integers(0, 9, leaves)] + r.normal(size=(leaves, 3)) * .19; c[:, 2] = np.abs(c[:, 2]) * flat / .6; V, F = cards(c, r, size); me = bpy.data.meshes.new('丛'); me.from_pydata(V, [], F); me.update(); me.materials.append(mats[k % len(mats)])
        out.append(me)
    return out


def cards(c, r, size, droop=0.):
    """一堆小叶片：每片一个折了一下的菱形"""
    n = len(c); a = r.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(size=(n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; s = size * r.uniform(.6, 1.5, n)[:, None]; up = np.cross(a, b); p = np.stack([c - a * s, c + b * s * .42 + up * s * .12, c + a * s, c - b * s * .42 + up * s * .12], 1).reshape(-1, 3); i = np.arange(n)[:, None] * 4; return p.tolist(), [tuple(q) for q in np.hstack([i, i + 1, i + 2, i + 3]).tolist()]


def limb(pts, radii, n=12, seed=1, rough=.10, squash=None):
    """一段树干或枝：沿着点接起来的管子，表面不匀"""
    P = [Vector(p) for p in pts]; V = []; r = random.Random(seed); phase = [r.uniform(0, 6.28) for _ in range(5)]; u = Vector((1, 0, 0))
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
        for j in range(n): a = j * math.tau / n; k = 1 + rough * (math.sin(3 * a + phase[0] + i * .21) * .5 + math.sin(5 * a + phase[1] - i * .33) * .35 + math.sin(9 * a + phase[2] + i * .5) * .2); V.append(tuple(p + (u * math.cos(a) + w * math.sin(a)) * radii[i] * k))
    return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]


def merge(parts):
    V, F = [], []
    for v, f in parts: b = len(V); V += list(v); F += [tuple(i + b for i in q) for q in f]
    return V, F


def curve(ps, n):
    """过这些点的顺滑折线"""
    P = np.array(ps, float); q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(P)):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def boab(x, y, h, skin, leaves, seed=1, fat=.17, spread=.42, full=1., z=0., tall=.62, leafsize=.016, twigs=5):
    """瓶树：瓶子一样的干，肩上收口，粗枝平着伸开，再分两回，顶上一片片平的树冠"""
    r = random.Random(seed); q = np.random.default_rng(seed); T_ = h * fat; prof = [(-.03, 1.38), (.0, 1.22), (.03, 1.06), (.10, 1.02), (.20, 1.08), (.30, 1.05), (.40, .93), (.48, .74), (.55, .55), (.60, .46), (tall, .42)]; pts = curve([(x + h * .012 * math.sin(f * 5 + seed), y, z + f * h) for f, _ in prof], 5); radii = np.interp(np.linspace(0, len(prof) - 1, len(pts)), range(len(prof)), [w * T_ for _, w in prof]); wood = [limb(pts, radii, 40, seed, .075)]; tips = []
    def branch(p, a, up, L, w, level):
        end = (p[0] + L * math.cos(a) * math.cos(up), p[1] + L * math.sin(a) * math.cos(up), p[2] + L * math.sin(up)); mid = tuple((p[i] + end[i]) / 2 + (r.uniform(-.10, .10) * L if i < 2 else -L * .07) for i in range(3)); c = curve([p, mid, end], 6); wood.append(limb(c, np.linspace(w, w * .52, len(c)), 14 if level < 2 else 8, r.randrange(999), .12))
        if level >= 2: tips.append(end); return
        for i in range(twigs if level == 0 else 4): branch(end if i else tuple(c[8 if level == 0 else 7]), a + r.uniform(-.95, .95), up * .45 + r.uniform(-.05, .30), L * r.uniform(.42, .66), w * r.uniform(.40, .55), level + 1)
    top = (pts[-1][0], pts[-1][1], z + h * tall * .985); m = 7
    for i in range(m): branch(top, i * math.tau / m + r.uniform(-.3, .3), r.uniform(.40, .85), h * spread * r.uniform(.36, .56), T_ * r.uniform(.19, .30), 0)
    obj('干', *merge(wood), skin, 60); C = []
    for e in tips:
        if q.random() > full: continue
        n = int(90 * min(4.5, (.017 / leafsize) ** 1.7)); s = h * .036; c = q.normal(size=(n, 3)) * (s * 1.25, s * 1.25, s * .34) + np.array(e) + (0, 0, s * .4); C.append(c)
    if C: V, F = cards(np.vstack(C), q, h * leafsize); o = obj('叶', V, F, leaves)


def wire(a, b, sag, r, mat, n=16):
    p = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, n)]; return obj('线', *limb(p, [r] * n, 5, 1, 0), mat, 180)


def ridge(mat, y, wide, high, seed, base=-2, rough=.62, n=1100, deep=26, x0=0, index=12, shape=None):
    """远山：真的有沟壑的一道山，受光才像山"""
    x = np.linspace(-wide, wide, n); d = np.linspace(0, 1, deep * 4); X, D = np.meshgrid(x, d, indexing='ij'); crest = np.clip(fbm(X / wide * 3.1 + seed, X * 0, seed, 6, rough) * .8 + .62, .08, 2) * high
    if shape: crest = shape(X, crest)
    gully = 1 - np.abs(fbm(X / wide * 17 + seed + D * .8, D * 2.2, seed + 1, 5, .55)) * 1.5; Z = base + crest * (1 - np.abs(D * 2 - 1) ** 1.15) * (.62 + .38 * gully); Y = y + (D - .5) * high * 3.6 + fbm(X / wide * 6, D * 3, seed + 2, 4) * high * .5; m = deep * 4; i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); return obj('山', np.stack([X + x0, Y, Z], -1).reshape(-1, 3), np.stack([i, i + m, i + m + 1, i + 1], 1), mat, 180, index)


# ── 天、光、镜头、出图 ─────────────────────────────────
def heaven(name, sun, energy=4.2, colour=(1, .87, .70), fill=1., soft=.012, sky=None, mirror=False):
    """渲好的云当背景、反光；漫射光用整片天的平均色，免得噪点。sun 是方位、仰角"""
    s = bpy.context.scene; az, el = map(rad, sun); d = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); lamp = bpy.data.lights.new('太阳', 'SUN'); lamp.energy = energy; lamp.color = colour; lamp.angle = soft; o = bpy.data.objects.new('太阳', lamp); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); K.link(o)
    w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new; out = N('ShaderNodeOutputWorld'); g = N('ShaderNodeTexCoord'); q = N('ShaderNodeSeparateXYZ'); L(g.outputs['Generated'], q.inputs[0])
    def m(op, a, b=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, bpy.types.NodeSocket): L(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n.outputs[0]
    lon = m('ARCTAN2', q.outputs[0], q.outputs[1]); lat = m('ARCSINE', q.outputs[2]); u = m('ADD', m('MULTIPLY', lon, 180 / math.pi / 120), .5); u = m('PINGPONG', m('ADD', u, 4), 1.); v = m('DIVIDE', m('ADD', m('MULTIPLY', lat, 180 / math.pi), 3), 65.); c = N('ShaderNodeCombineXYZ'); L(u, c.inputs[0]); L(v, c.inputs[1])
    im = N('ShaderNodeTexImage'); im.image = bpy.data.images.load(str(HERE / f'out/sky/{sky or name}.hdr')); im.extension = 'EXTEND'; im.interpolation = 'Cubic'; L(c.outputs[0], im.inputs[0]); a, b = N('ShaderNodeBackground'), N('ShaderNodeBackground'); L(im.outputs[0], a.inputs[0]); L(im.outputs[0], b.inputs[0]); b.inputs[1].default_value = fill; path = N('ShaderNodeLightPath'); mx = N('ShaderNodeMixShader'); L(path.outputs['Is Diffuse Ray'], mx.inputs[0]); L(a.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0]); w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512


def shoot(target, cam, W=2400, samples=96):
    s = bpy.context.scene; c = bpy.data.cameras.new('镜头'); eye = bpy.data.objects.new('镜头', c); K.link(eye); eye.location = cam['eye']; eye.rotation_euler = (Vector(cam['eye']) - Vector(cam['aim'])).to_track_quat('Z', 'Y').to_euler(); c.angle = rad(cam['fov']); c.clip_start = .05; c.clip_end = 20000; s.camera = eye
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, round(W * 2 / 3), 100; cy = s.cycles; cy.samples = samples; cy.adaptive_min_samples = 16; cy.adaptive_threshold = .03; cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.sample_clamp_indirect = 4; cy.denoising_prefilter = 'ACCURATE'; cy.denoising_quality = 'HIGH'
    layer = bpy.context.view_layer; layer.use_pass_z = layer.use_pass_normal = layer.use_pass_position = layer.use_pass_object_index = True
    if hasattr(r.image_settings, 'media_type'): r.image_settings.media_type = 'MULTI_LAYER_IMAGE'
    r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; target = pathlib.Path(target).resolve(); target.parent.mkdir(parents=True, exist_ok=True); raw = target.with_suffix('.exr'); r.filepath = str(raw); bpy.ops.render.render(write_still=True)
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(str(raw)); D = {}; k = 0
    while f.seek_subimage(k, 0):
        sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float'); groups = {}
        for i, n in enumerate(sp.channelnames): groups.setdefault(n.rsplit('.', 1)[0], []).append((n.rsplit('.', 1)[1], i))
        for n, ch in groups.items(): at = {x: i for x, i in ch}; key = next((q for q in ('RGBA', 'RGB', 'XYZ', 'Z', 'X', 'V') if all(z in at for z in q)), None); D[n.split('.')[-1]] = a[..., [at[z] for z in (key or ''.join(at))]].squeeze().astype(np.float32)
        k += 1
    f.close(); raw.unlink(); D.pop('Noisy Image', None); D['eye'] = np.array(cam['eye'], np.float32); D['proj'] = np.array(eye.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y) @ eye.matrix_world.inverted(), np.float32); np.savez(target, **D); print('出图', target.name)


# ── 搭东西：先按材质攒面，再一次放进场景 ─────────────────────────────────
sys.path.insert(0, str(HERE.parents[1] / 'near/common'))
from citykit import M, poly                                                             # noqa: E402


def place(m, mats, x=0, y=0, z=0, turn=0, size=1., index=11, smooth=32, shift=(0, 0, 0)):
    c, s = math.cos(turn), math.sin(turn)
    for k, (v, f) in m.d.items(): obj(k, [(((X + shift[0]) * c - (Y + shift[1]) * s) * size + x, ((X + shift[0]) * s + (Y + shift[1]) * c) * size + y, (Z + shift[2]) * size + z) for X, Y, Z in v], f, mats[k], smooth, index)


def bar(m, k, p, q, w, h=None):
    d = Vector(q) - Vector(p); u = d.cross(Vector((0, 0, 1))); u = (u if u.length > 1e-4 else Vector((1, 0, 0))).normalized() * w / 2; v = d.cross(u).normalized() * (h or w) / 2; p, q = Vector(p), Vector(q)
    m.add(k, [tuple(e + i * u + j * v) for e in (p, q) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])


def angle_iron(m, k, p, q, w, t=None):
    """角钢：两片薄板拼成的 L，桁架用它才不像方木条"""
    t = t or w * .16; d = (Vector(q) - Vector(p)).normalized(); u = d.cross(Vector((0, 0, 1))); u = (u if u.length > 1e-3 else Vector((1, 0, 0))).normalized(); v = d.cross(u); a = Vector(p); b = Vector(q); bar(m, k, a, b, w, t); o = u * (w / 2 - t / 2) + v * (w / 2); m.add(k, [tuple(e + o + i * u * t / 2 + j * v * w / 2) for e in (a, b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])


def tower(m, k, x, y, h, b, t, n=8, w=.06, z=0, plate=None):
    """桁架塔：角钢的腿、横撑、交叉的斜撑，节点上有一块节点板"""
    at = lambda i, j, f: (x + i * (b + (t - b) * f), y + j * (b + (t - b) * f), z + h * f); C = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for i, j in C: angle_iron(m, k, at(i, j, 0), at(i, j, 1), w * 1.25)
    for s in range(n):
        f0, f1 = (s / n) ** .92, ((s + 1) / n) ** .92
        for a, c in zip(C, C[1:] + C[:1]): bar(m, k, at(*a, f0), at(*c, f1), w * .55, w * .18); bar(m, k, at(*c, f0), at(*a, f1), w * .55, w * .18); bar(m, k, at(*a, f1), at(*c, f1), w * .75, w * .2)
        for a in C: p = at(*a, f1); m.box(plate or k, p[0], p[1], p[2] - w * 1.1, w * 1.9, w * 1.9, w * 2.2)


def pipe(m, k, pts, r, n=14, flange=None, step=6):
    P = curve(pts, step) if len(pts) > 2 else [np.array(p, float) for p in pts]; v, f = limb(P, [r] * len(P), n, 1, 0); m.add(k, v, f)
    for a, b in ((P[0], P[1]), (P[-1], P[-2])) if flange else (): d = (b - a) / np.linalg.norm(b - a); v, f = limb([a, a + d * r * .5], [r * 1.35] * 2, n, 1, 0); m.add(flange, v, f + [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))])


def disc(m, k, c, axis, r0, r1, t, n=28):
    """一圈平环（轮圈、法兰），axis 是轴的方向"""
    d = Vector(axis).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); c = Vector(c); V = [tuple(c + d * e + (u * math.cos(i * math.tau / n) + w * math.sin(i * math.tau / n)) * R) for i in range(n) for R, e in ((r0, -t / 2), (r1, -t / 2), (r1, t / 2), (r0, t / 2))]; m.add(k, V, [(4 * i + q, 4 * i + (q + 1) % 4, 4 * ((i + 1) % n) + (q + 1) % 4, 4 * ((i + 1) % n) + q) for i in range(n) for q in range(4)])


def fan(m, x, y, h, R, seed=1, n=12, face=0.):
    """荒原上的风车：桁架塔、一圈叶片（有骨架、每片带弯）、尾舵、梯子"""
    r = random.Random(seed); tower(m, 'pole', x, y, h, h * .085, h * .016, 8, h * .013); c = Vector((x, y - .16 * R, h + .02)); d = Vector((math.sin(face), -math.cos(face), .0)); u = Vector((math.cos(face), math.sin(face), 0)); w = Vector((0, 0, 1)); a0 = r.random()
    P = lambda a, q, e=0.: tuple(c + (u * math.cos(a) + w * math.sin(a)) * q * R + d * e * R); disc(m, 'pole2', c, d, .10 * R, .16 * R, .10 * R); disc(m, 'pole2', c, d, .46 * R, .49 * R, .03 * R, 40); disc(m, 'pole2', c, d, .86 * R, .885 * R, .03 * R, 40)
    for i in range(n):
        a = a0 + i * math.tau / n; g = math.tau / n * .72
        if r.random() < .06: continue                                                    # 缺一两片
        k = 'blade2' if r.random() < .6 else 'blade'; m.add(k, [P(a, .26, .02), P(a, 1.0, .03), P(a + g * .5, 1.02, -.02), P(a + g, .98, -.10), P(a + g, .28, -.05), P(a + g * .5, .27, -.03)], [(0, 1, 2, 5), (5, 2, 3, 4)]); bar(m, 'pole2', tuple(c), P(a + g * .5, .95, -.03), .018 * R)
    t = c - d * R * 1.15; bar(m, 'pole2', tuple(c), tuple(t), .035 * R); m.add('blade', [tuple(t + w * R * .05), tuple(t - d * R * .62 + w * R * .36), tuple(t - d * R * .62 - w * R * .30), tuple(t - w * R * .05)], [(0, 1, 2, 3)])
    for i in range(int(h / .16)): z = .1 + i * .16; e = h * .085 * (1 - z / h) + h * .016; bar(m, 'pole2', (x - .05, y - e - .02, z), (x + .05, y - e - .02, z), .012)


def corrugated(m, k, o, u, v, w, h, pitch=.12, deep=.02, tears=0, r=None):
    """波纹铁皮：从 o 点起，沿 u 宽 w、沿 v 高 h；波沿着 u 起伏。tears 是边上缺几个口"""
    o, u, v = Vector(o), Vector(u).normalized(), Vector(v).normalized(); d = u.cross(v); n = max(4, int(w / pitch * 6)); V = []; r = r or random.Random(1); cut = [(r.uniform(.1, .9), r.uniform(.04, .16), r.uniform(.08, .4)) for _ in range(tears)]
    for i in range(n + 1): f = i / n; top = h - sum(h * q * max(0, 1 - abs(f - c) / w_) for c, w_, q in cut); e = d * math.sin(f * w / pitch * math.tau) * deep; V += [tuple(o + u * f * w + e), tuple(o + u * f * w + v * top * .5 + e), tuple(o + u * f * w + v * top + e)]
    m.add(k, V, [(3 * i + j, 3 * i + 3 + j, 3 * i + 4 + j, 3 * i + 1 + j) for i in range(n) for j in (0, 1)])


def crate(m, k, x, y, z, w, d, h, a=0., frame='pole2'):
    """货箱：波纹侧板、角柱、门闩"""
    c, s = math.cos(a), math.sin(a); W = lambda X, Y, Z: (x + X * c - Y * s, y + X * s + Y * c, z + Z); q = lambda X, Y: (X * c - Y * s, X * s + Y * c, 0)
    m.box(k, x, y, z + .02 * h, w * .97, d * .97, h * .96, a)
    for (ox, oy), u, L in (((-w / 2, -d / 2), (1, 0), w), ((w / 2, -d / 2), (0, 1), d), ((w / 2, d / 2), (-1, 0), w), ((-w / 2, d / 2), (0, -1), d)): corrugated(m, k, W(ox, oy, h * .04), q(*u), (0, 0, 1), L, h * .92, h * .10, h * .018)
    e = h * .055
    for i in (-1, 1):
        for j in (-1, 1): bar(m, frame, W(i * w / 2, j * d / 2, 0), W(i * w / 2, j * d / 2, h), e)
        for Z in (e / 2, h - e / 2): bar(m, frame, W(-w / 2, i * d / 2, Z), W(w / 2, i * d / 2, Z), e); bar(m, frame, W(i * w / 2, -d / 2, Z), W(i * w / 2, d / 2, Z), e)


def drum(m, k, x, y, z, r, h, tilt=None):
    """油桶：两道凸箍、凹进去的盖"""
    p = [(r * .92, .0), (r, .01), (r, .32), (r * 1.05, .335), (r, .35), (r, .65), (r * 1.05, .665), (r, .68), (r, .985), (r * 1.03, 1.), (r * .95, 1.), (r * .93, .975), (.001, .975)]; n = 26; V = []
    for R, f in p:
        for i in range(n):
            a = i * math.tau / n; X, Y, Z = R * math.cos(a), R * math.sin(a), f * h
            if tilt is not None: X, Y, Z = X * math.cos(tilt) - (Z - 0) * math.sin(tilt), Z * math.cos(tilt) + X * math.sin(tilt), Y + r
            V.append((x + X, y + Y, z + Z))
    m.add(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(p) - 1) for i in range(n)])


def city_mats(MAT, unit, soil='#c9a683', rust=.45, special=None):
    """近景搭好的城，每种颜色换成真的钢：偏红偏黄的锈得多，灰蓝的锈得少"""
    out = {}
    for k, (hexa, rough, glow) in MAT.items():
        if special and k in special: out[k] = special[k]; continue
        r, g, b = (int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)); warm = min(1, max(0, (r - b) * 2.2)); out[k] = steel('钢' + k, hexa, rough, rust * (.75 + .55 * warm), unit, soil=soil, glow=min(glow, 1.2), vary=.17)
    return out


def trims(unit=1., soil='#c9a683'):
    q = lambda k, c, rust, rough=.65: steel(k, c, rough, rust, unit, soil=soil)
    return {'pole': q('架', '#6b4a3a', .72), 'pole2': q('铁', '#45484c', .42), 'blade': q('叶1', '#b06a45', .60), 'blade2': q('叶2', '#c9b495', .42), 'sheet': q('板1', '#41556a', .46), 'sheet2': q('板2', '#b07a4c', .62), 'sheet3': q('板3', '#66727c', .50), 'pipe': q('管1', '#5b6064', .50), 'pipe2': q('管2', '#c09040', .48), 'red': q('红铁', '#8f4430', .66), 'white': q('白铁', '#d9d2c4', .34), 'black': q('黑铁', '#26272a', .30)}
