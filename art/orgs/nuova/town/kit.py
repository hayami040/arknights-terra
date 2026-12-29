"""新沃尔西尼真城的零件和料子。单位约等于米；+X 东，+Y 北，Z 朝上，人行道面 z=0，路面 z=-.16。
G 按料子攒面，最后一种料子出一个网格；料子名后面写 @.1 表示棱磨掉多宽。"""
import bpy, math, random
from mathutils import Vector

class G:
    def __init__(s): s.d = {}
    def add(s, k, V, F): v, f = s.d.setdefault(k, ([], [])); n = len(v); v += [tuple(p) for p in V]; f += [tuple(i + n for i in q) for q in F]
    def box(s, k, x0, y0, z0, x1, y1, z1): s.hull(k, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)
    def cbox(s, k, x, y, z, w, d, h, a=0, taper=1.0):
        c, t = math.cos(a), math.sin(a); s.hull(k, [(x + c * i * w / 2 - t * j * d / 2, y + t * i * w / 2 + c * j * d / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z, z + h, taper)
    def hull(s, k, P, z0, z1, taper=1.0):
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); s.loft(k, [[(x, y, z0) for x, y in P], [(cx + (x - cx) * taper, cy + (y - cy) * taper, z1) for x, y in P]])
    def loft(s, k, R, caps=(True, True)):
        """一圈圈点连成的柱面，每圈点数一样、逆时针"""
        n = len(R[0]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(R) - 1) for j in range(n)]
        if caps[0]: F.append(tuple(reversed(range(n))))
        if caps[1]: F.append(tuple(range((len(R) - 1) * n, len(R) * n)))
        s.add(k, [p for r in R for p in r], F)
    def tube(s, k, P, r, n=10):
        """沿一串点走的圆管；r 是一个数或一串数"""
        P = [Vector(p) for p in P]; r = r if isinstance(r, (list, tuple)) else [r] * len(P); R = []
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = t.cross(Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))).normalized(); v = t.cross(u); R.append([p + (u * math.cos(q) + v * math.sin(q)) * r[i] for q in [2 * math.pi * j / n for j in range(n)]])
        s.loft(k, R)
    def lathe(s, k, x, y, prof, n=16): s.loft(k, [[(x + r * math.cos(2 * math.pi * j / n), y + r * math.sin(2 * math.pi * j / n), z) for j in range(n)] for r, z in prof])
    def quad(s, k, a, b, c, d): s.add(k, [a, b, c, d], [(0, 1, 2, 3)])
    def put(s, mats, name='', at=(0, 0, 0), turn=0, hide=()):
        c, t = math.cos(turn), math.sin(turn); out = []
        for k, (V, F) in s.d.items():
            m, _, bev = k.partition('@'); me = bpy.data.meshes.new(name + k); me.from_pydata([(x * c - y * t + at[0], x * t + y * c + at[1], z + at[2]) for x, y, z in V], [], F); me.update(); me.materials.append(mats[m]); o = bpy.data.objects.new(name + k, me); bpy.context.scene.collection.objects.link(o); out.append(o)
            if bev: b = o.modifiers.new('棱', 'BEVEL'); b.width = float(bev); b.segments = 2; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(38); b.harden_normals = False
        return out

lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))

class N:
    """搭料子的小工具：颜色写 #rrggbb，数和节点可以混着用"""
    def __init__(n, name): n.m = bpy.data.materials.new(name); n.m.use_nodes = True; n.t = n.m.node_tree; n.b = n.t.nodes['Principled BSDF']; g = n.new('ShaderNodeNewGeometry'); n.pos, n.nor = g.outputs['Position'], g.outputs['Normal']; n._uv = None
    def new(n, kind, **k):
        x = n.t.nodes.new(kind)
        for a, v in k.items(): setattr(x, a, v)
        return x
    def set(n, sock, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): n.t.links.new(v, sock)
        elif isinstance(v, str): sock.default_value = (*lin(v), 1)
        elif sock.type == 'RGBA' and isinstance(v, (int, float)): sock.default_value = (v, v, v, 1)
        else: sock.default_value = v
    def op(n, o, a, b=None, c=None):
        x = n.new('ShaderNodeMath', operation=o); [n.set(x.inputs[i], v) for i, v in enumerate((a, b, c))]; return x.outputs[0]
    add = lambda n, *v: v[0] if len(v) == 1 else n.op('ADD', v[0], n.add(*v[1:]))
    mul = lambda n, a, b: n.op('MULTIPLY', a, b)
    sub = lambda n, a, b: n.op('SUBTRACT', a, b)
    def vmul(n, v, k): x = n.new('ShaderNodeVectorMath', operation='MULTIPLY'); n.set(x.inputs[0], v); x.inputs[1].default_value = k if isinstance(k, tuple) else (k, k, k); return x.outputs[0]
    def split(n, v): x = n.new('ShaderNodeSeparateXYZ'); n.set(x.inputs[0], v); return x.outputs[0], x.outputs[1], x.outputs[2]
    def join(n, a, b, c=0.0): x = n.new('ShaderNodeCombineXYZ'); [n.set(x.inputs[i], v) for i, v in enumerate((a, b, c))]; return x.outputs[0]
    def noise(n, size, detail=4, rough=.55, vec=None, k=(1, 1, 1), warp=0): x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1 / size; x.inputs['Detail'].default_value = detail; x.inputs['Roughness'].default_value = rough; x.inputs['Distortion'].default_value = warp; n.set(x.inputs['Vector'], n.vmul(vec or n.pos, k)); return x.outputs[0]
    def ramp(n, f, *stops):
        x = n.new('ShaderNodeValToRGB'); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*lin(c), 1) if isinstance(c, str) else (c, c, c, 1)
        n.set(x.inputs[0], f); return x.outputs[0]
    def mix(n, f, a, b, kind='MIX'): x = n.new('ShaderNodeMix', data_type='RGBA', blend_type=kind); n.set(x.inputs[0], f); n.set(x.inputs[6], a); n.set(x.inputs[7], b); return x.outputs[2]
    def bump(n, h, dist, strength=1): x = n.new('ShaderNodeBump'); x.inputs['Distance'].default_value = dist; x.inputs['Strength'].default_value = strength; n.set(x.inputs['Height'], h); return x.outputs[0]
    def uv(n):
        """按朝向选平面坐标：朝上用 xy，朝南北用 xz，朝东西用 yz"""
        if n._uv: return n._uv
        x, y, z = n.split(n.pos); a, b, c = n.split(n.nor); top = n.op('GREATER_THAN', n.op('ABSOLUTE', c), .7); side = n.op('GREATER_THAN', n.op('ABSOLUTE', a), .7); u = n.add(n.mul(x, n.sub(1, side)), n.mul(y, side)); v = n.add(n.mul(z, n.sub(1, top)), n.mul(y, top)); n._uv = (n.join(u, v), top); return n._uv
    def bricks(n, w, h, gap, vec, shift=.5, smooth=.3):
        x = n.new('ShaderNodeTexBrick', offset=shift); x.inputs['Scale'].default_value = 1; x.inputs['Brick Width'].default_value = w; x.inputs['Row Height'].default_value = h; x.inputs['Mortar Size'].default_value = gap; x.inputs['Mortar Smooth'].default_value = smooth
        x.inputs['Color1'].default_value, x.inputs['Color2'].default_value, x.inputs['Mortar'].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (.5, .5, .5, 1); n.set(x.inputs['Vector'], vec); return x.outputs['Color'], x.outputs['Fac']
    def ao(n, dist): x = n.new('ShaderNodeAmbientOcclusion', samples=6); x.inputs['Distance'].default_value = dist; return x.outputs['AO']
    def done(n, colour, rough, normal=None, metal=0, spec=None):
        n.set(n.b.inputs['Base Color'], colour); n.set(n.b.inputs['Roughness'], rough); n.b.inputs['Metallic'].default_value = metal
        if normal: n.set(n.b.inputs['Normal'], normal)
        if spec is not None: n.b.inputs['Specular IOR Level'].default_value = spec
        return n.m

def stone(name, tones, block=(2.6, 1.05), joint=.045, streak=.5, dirt=.6, seed=0., rough=.78):
    """石灰石：一块块色差、层理、雨水往下淌的脏、角落里积的灰"""
    n = N(name); uv, top = n.uv(); uv = n.vmul(uv, 1); sh = n.new('ShaderNodeVectorMath', operation='ADD'); n.set(sh.inputs[0], uv); sh.inputs[1].default_value = (seed * 3.7, seed * 1.3, 0); tone, gap = n.bricks(*block, max(joint, .001), sh.outputs[0]); gap = gap if joint else 0.0
    mid, fine, grit = n.noise(3.2, 6, .62), n.noise(.55, 6, .7), n.noise(.16, 3, .8); bed = n.noise(.7, 5, .65, None, (.12, .12, 1.6)); t = n.add(n.mul(tone, .22 if joint else .10), n.mul(mid, .46 if joint else .54), n.mul(bed, .30 if joint else .34)); c = n.ramp(t, (.30, tones[0]), (.50, tones[1]), (.70, tones[2]))
    c = n.mix(.5, c, n.ramp(fine, (.28, .66), (.72, 1.05)), 'MULTIPLY'); drip = n.ramp(n.noise(.9, 5, .62, None, (1, 1, .07)), (.44, 1.0), (.66, .50)); c = n.mix(n.mul(n.sub(1, top), streak), c, drip, 'MULTIPLY')
    a = n.ao(2.2); c = n.mix(dirt, c, n.ramp(a, (.15, '#4b4038'), (.75, '#ffffff')), 'MULTIPLY'); c = n.mix(n.mul(gap, .50), c, '#6b5f53')
    return n.done(c, n.add(rough - .1, n.mul(fine, .2)), n.bump(n.add(n.mul(gap, -.9), n.mul(fine, .35), n.mul(grit, .22), n.mul(tone, .15)), .09))

def paving(name, tones, slab=(2.4, 1.5), wet=.5, joint=.05, shift=.5):
    """人行道和台阶前的石板：大块、色差明显，几摊没干的水"""
    n = N(name); x, y, _ = n.split(n.pos); v = n.join(x, y); tone, gap = n.bricks(*slab, joint, v, shift); big, mid, fine = n.noise(13, 4), n.noise(2.2, 6, .65), n.noise(.35, 5, .75)
    c = n.ramp(n.add(n.mul(tone, .36), n.mul(mid, .64)), (.22, tones[0]), (.5, tones[1]), (.80, tones[2])); c = n.mix(.5, c, n.ramp(fine, (.28, .68), (.74, 1.06)), 'MULTIPLY'); c = n.mix(.45, c, n.ramp(big, (.32, .70), (.68, 1.08)), 'MULTIPLY')
    damp = n.ramp(n.add(n.noise(7.5, 4, .55, None, (1, 1.6, 1)), n.mul(n.sub(tone, .5), .10)), (.52, 0.0), (.62, wet)); c = n.mix(n.mul(damp, .55), c, '#2c2825'); c = n.mix(n.mul(gap, .58), c, '#3a342f'); a = n.ao(1.4); c = n.mix(.55, c, n.ramp(a, (.2, .45), (.8, 1.0)), 'MULTIPLY')
    return n.done(c, n.sub(.72, n.mul(damp, 1.05)), n.bump(n.add(n.mul(gap, -1), n.mul(fine, .3), n.mul(tone, .3)), .05))

def asphalt(name, wet=0.0):
    """柏油：骨料颗粒、车轮压亮的两道、补丁色差、裂缝、油渍和湿的地方"""
    n = N(name); x, y, _ = n.split(n.pos); ax, ay = n.op('ABSOLUTE', x), n.op('ABSOLUTE', y); grit, fine, mid, big = n.noise(.10, 2, .9), n.noise(.4, 5, .75), n.noise(2.4, 6, .68), n.noise(16, 4)
    c = n.ramp(n.add(n.mul(grit, .34), n.mul(fine, .26), n.mul(mid, .40)), (.33, '#24221f'), (.50, '#3d3a36'), (.68, '#5e5952'))
    def track(d, along):                                                        # 车轮常走的地方磨得亮，车道正中滴油发黑
        w = n.add(d, n.mul(n.sub(n.noise(9, 3, .5, None, along), .5), .8)); near = lambda at, r: n.ramp(n.op('ABSOLUTE', n.sub(w, at)), (0, 1.0), (r, 0.0)); return n.add(near(3.7, .55), near(5.9, .55)), near(4.8, .7)
    ew, ns = n.op('LESS_THAN', ay, 9.0), n.op('LESS_THAN', ax, 9.0); wa, oa = track(ay, (1, .3, 1)); wb, ob = track(ax, (.3, 1, 1)); wear, oil = n.op('MINIMUM', n.add(n.mul(wa, ew), n.mul(wb, ns)), 1), n.op('MINIMUM', n.add(n.mul(oa, ew), n.mul(ob, ns)), 1)
    c = n.mix(n.mul(wear, .22), c, '#827b71'); c = n.mix(n.mul(oil, n.mul(mid, .30)), c, '#1f1d1a'); c = n.mix(.6, c, n.ramp(big, (.30, .62), (.70, 1.15)), 'MULTIPLY')
    w = n.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); w.inputs['Scale'].default_value = 1 / 8.5; q = n.new('ShaderNodeVectorMath', operation='ADD'); nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = .5; nn.inputs['Detail'].default_value = 6; n.set(nn.inputs['Vector'], n.pos); n.set(q.inputs[0], n.pos); n.set(q.inputs[1], n.vmul(nn.outputs[1], 3.2)); n.set(w.inputs['Vector'], q.outputs[0])
    crack = n.mul(n.ramp(w.outputs[0], (.003, 1.0), (.010, 0.0)), n.ramp(n.noise(11, 3), (.56, 0.0), (.64, 1.0))); c = n.mix(n.mul(crack, .55), c, '#141210'); damp = n.ramp(n.noise(8, 4, .55, None, (1, 1.4, 1)), (.48, 0.0), (.70, 1.0)); c = n.mix(n.mul(damp, .42), c, '#1f1e1d')
    return n.done(c, n.sub(n.sub(.80 - wet, n.mul(wear, .12)), n.mul(damp, .52 - wet * .55)), n.bump(n.add(n.mul(grit, .8), n.mul(fine, .5), n.mul(crack, -1.6)), .035))

def paint(name, colour, keep=.42, image=None, box=None):
    """路面上的漆：磨掉的地方露出柏油；image 给一张蒙版（白的地方有漆），box 是它盖住的范围 x0,y0,x1,y1"""
    n = N(name); wear = n.add(n.mul(n.noise(1.5, 7, .75), .62), n.mul(n.noise(.12, 2, .9), .38)); a = n.ramp(wear, (keep - .05, 0.0), (keep + .04, 1.0)); c = n.mix(.55, colour, n.ramp(n.noise(.5, 5, .8), (.3, .55), (.7, 1.05)), 'MULTIPLY'); c = n.mix(.35, c, n.ramp(n.noise(5, 4), (.35, .55), (.65, 1.0)), 'MULTIPLY')
    if image:
        x, y, _ = n.split(n.pos); i = n.new('ShaderNodeTexImage', interpolation='Cubic', extension='CLIP'); i.image = bpy.data.images.load(image); i.image.colorspace_settings.name = 'Non-Color'; n.set(i.inputs[0], n.join(n.op('DIVIDE', n.sub(x, box[0]), box[2] - box[0]), n.op('DIVIDE', n.sub(y, box[1]), box[3] - box[1]))); a = n.mul(a, i.outputs[0])
    n.set(n.b.inputs['Alpha'], a); return n.done(c, .58)

def plain(name, c, rough=.5, metal=0, vary=.15, size=1.2, emit=0, dirt=0):
    n = N(name); q = n.mix(vary * 2, c, n.ramp(n.noise(size, 5, .65), (.3, .55), (.7, 1.1)), 'MULTIPLY')
    if dirt: q = n.mix(dirt, q, n.ramp(n.ao(1.2), (.2, .35), (.8, 1.0)), 'MULTIPLY')
    if emit: n.b.inputs['Emission Color'].default_value = (*lin(c), 1); n.b.inputs['Emission Strength'].default_value = emit
    return n.done(q, rough, None, metal)
