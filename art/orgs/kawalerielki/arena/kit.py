"""搭赛馆用的小工具：网格、料子、绕场的曲线。单位米，x 向右、y 朝里、z 朝上。"""
import bpy, math, numpy as np
from mathutils import Vector
S = bpy.context.scene; A, B = 44., 31.                                  # 场地半长、半宽
V3 = lambda *a: np.array(a, float); PI = math.pi

def mesh(name, v, f, m, uv=None, smooth=False, attrs=None, mats=None):
    v, f = np.asarray(v, np.float32), np.asarray(f, np.int32); me = bpy.data.meshes.new(name); k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k))
    if uv is not None: uv = np.asarray(uv, np.float32); me.uv_layers.new(name='uv').data.foreach_set('uv', (uv if len(uv) == f.size and len(uv) != len(v) else uv[f.ravel()]).ravel())
    for n, (kind, a) in (attrs or {}).items(): d = me.attributes.new(n, kind, 'POINT').data; d.foreach_set('color' if kind == 'FLOAT_COLOR' else 'vector' if kind == 'FLOAT_VECTOR' else 'value', np.asarray(a, np.int32 if kind == 'INT' else np.float32).ravel())
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    me.update(calc_edges=True); me.validate(); o = bpy.data.objects.new(name, me); me.materials.append(m); S.collection.objects.link(o); return o
def ring(t, d):
    """离场边 d 米的那一圈上，角度 t 的点；越往外越圆"""
    t, d = np.asarray(t, float), np.asarray(d, float); n = 5.2 - 2.6 * np.clip(d / 34, 0, 1); c, s = np.cos(t), np.sin(t); r = (np.abs(c / (A + d)) ** n + np.abs(s / (B + d)) ** n) ** (-1 / n); return r * c, r * s
def around(d, gap, start=0.):
    """这一圈上每隔 gap 米取一个角度"""
    t = np.linspace(0, 2 * PI, 6001); x, y = ring(t, d); L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; n = max(1, int(round(L[-1] / gap))); return np.interp((np.arange(n) + start) / n * L[-1], L, t), L[-1]
def facing(t, d): a, b = ring(np.asarray(t) - 1e-3, d), ring(np.asarray(t) + 1e-3, d); return np.arctan2(b[1] - a[1], b[0] - a[0]) + PI / 2                 # 朝场内的方向
def sweep(name, prof, m, steps=900, uvs=None, wave=None, smooth=False, t0=0, t1=2 * PI):
    """把一条剖面 [(离场边多远, 多高)] 绕场扫一圈；uvs 是横向多少米一张图"""
    t = np.linspace(t0, t1, steps + 1); P = []
    for d, z in prof: x, y = ring(t, d); P.append(np.c_[x, y, z + (wave(t, d) if wave else 0 * t)])
    v = np.stack(P, 1).reshape(-1, 3); k = len(prof); i, j = np.meshgrid(np.arange(steps), np.arange(k - 1), indexing='ij'); q = (i * k + j).ravel(); f = np.c_[q, q + k, q + k + 1, q + 1]; uv = None
    if uvs: L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[0][:, :2], axis=0).T))]; uv = np.stack([np.c_[-L / uvs, np.full_like(L, j / (k - 1))] for j in range(k)], 1).reshape(-1, 2)
    return mesh(name, v, f, m, uv=uv, smooth=smooth)
BOX = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); BF = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def boxes(name, c, s, m, rot=None):
    c = np.atleast_2d(np.asarray(c, float)); s = np.broadcast_to(np.atleast_2d(np.asarray(s, float)), c.shape); rot = np.broadcast_to(0. if rot is None else np.asarray(rot, float), len(c)); v = BOX[None] * s[:, None]; co, si = np.cos(rot)[:, None], np.sin(rot)[:, None]; v = np.stack([v[..., 0] * co - v[..., 1] * si, v[..., 0] * si + v[..., 1] * co, v[..., 2]], -1) + c[:, None]; return mesh(name, v.reshape(-1, 3), (BF[None] + 8 * np.arange(len(c))[:, None, None]).reshape(-1, 4), m)
def stamp(name, v, f, pos, M, m, smooth=False, uv=None):
    """同一个零件按各自的位置和朝向（3×3，列是 x y z 轴）摆很多个"""
    v, f, pos, M = np.asarray(v, float), np.asarray(f), np.atleast_2d(pos), np.asarray(M).reshape(-1, 3, 3); P = np.einsum('nij,kj->nki', M, v) + pos[:, None]; return mesh(name, P.reshape(-1, 3), (f[None] + len(v) * np.arange(len(pos))[:, None, None]).reshape(-1, f.shape[1]), m, smooth=smooth, uv=None if uv is None else np.tile(uv, (len(pos), 1)))
def frame(z, up=(0, 0, 1)):
    """z 轴指向 z 的一组轴"""
    z = np.atleast_2d(np.asarray(z, float)); z = z / np.linalg.norm(z, axis=1, keepdims=True); x = np.cross(np.broadcast_to(V3(*up), z.shape), z); n = np.linalg.norm(x, axis=1, keepdims=True); x = np.where(n < 1e-4, V3(1, 0, 0), x / np.maximum(n, 1e-6)); return np.stack([x, np.cross(z, x), z], -1)
def rods(name, a, b, r, m, n=6):
    a, b = np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)); M = frame(b - a, (.13, .21, .97)); t = np.arange(n) / n * 2 * PI; c = np.stack([np.cos(t), np.sin(t), 0 * t], -1) * r; o = np.einsum('nij,kj->nki', M, c); v = np.concatenate([a[:, None] + o, b[:, None] + o], 1).reshape(-1, 3); j = np.arange(n); F = np.c_[j, (j + 1) % n, (j + 1) % n + n, j + n]; return mesh(name, v, (F[None] + 2 * n * np.arange(len(a))[:, None, None]).reshape(-1, 4), m, smooth=True)
def truss(name, P, up, w, h, m, r=.09, close=False, thin=.55):
    """三角断面的桁架：沿一串点 P 走，两根下弦、一根上弦，中间斜撑"""
    P = np.asarray(P, float); d = np.gradient(P, axis=0) if not close else np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); up = np.broadcast_to(np.asarray(up, float), P.shape); s = np.cross(d, up); s /= np.linalg.norm(s, axis=1, keepdims=True); u = np.cross(s, d); C = [P + s * w / 2 - u * h / 2, P - s * w / 2 - u * h / 2, P + u * h / 2]; nx = (lambda q: np.roll(q, -1, 0)) if close else (lambda q: q[1:]); cu = (lambda q: q) if close else (lambda q: q[:-1])
    rods(name + '弦', np.concatenate([cu(q) for q in C]), np.concatenate([nx(q) for q in C]), r, m); a, b = [], []
    for i, j in ((0, 2), (1, 2), (0, 1)): a += [cu(C[i]), nx(C[j])] if i == 0 and j == 1 else [cu(C[i]), nx(C[i])]; b += [nx(C[j]), nx(C[i])] if i == 0 and j == 1 else [nx(C[j]) * .5 + cu(C[j]) * .5, nx(C[j]) * .5 + cu(C[j]) * .5]
    rods(name + '腹', np.concatenate(a), np.concatenate(b), r * thin, m, 5)
def plate(name, c, w, h, face, m, tilt=0., w2=None, rows=1):
    """一块面朝 face（平面角）的板，上宽 w、下宽 w2，tilt 是上沿往外探（弧度，正的是下沿往里收）"""
    n = V3(math.cos(face), math.sin(face), 0); r = V3(-n[1], n[0], 0); u = n * math.sin(tilt) + V3(0, 0, math.cos(tilt)); c = np.asarray(c, float); w2 = w if w2 is None else w2; return mesh(name, [c - r * w2 / 2 - u * h / 2, c + r * w2 / 2 - u * h / 2, c + r * w / 2 + u * h / 2, c - r * w / 2 + u * h / 2], [[0, 1, 2, 3]], m, uv=[[.5 - .5 * w2 / w, 0], [.5 + .5 * w2 / w, 0], [1, 1], [0, 1]])
def lathe(name, c, prof, m, n=48, smooth=True):
    t = np.arange(n) / n * 2 * PI; v = np.array([[r * math.cos(a), r * math.sin(a), z] for r, z in prof for a in t]) + V3(*c); f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n)]; return mesh(name, v, f, m, smooth=smooth)

# ── 料子 ──
class Mat:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links; s.p = s.n['Principled BSDF']; s.o = s.n['Material Output']
    def new(s, kind, **k):
        q = s.n.new('ShaderNode' + kind)
        for a, b in k.items():
            if a in q.bl_rna.properties and a not in q.inputs: setattr(q, a, b)
            else: s.set(q.inputs[a.replace('_', ' ')], b)
        return q
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == 'RGBA' and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0., clamp=False): q = s.n.new('ShaderNodeMath'); q.operation = op; q.use_clamp = clamp; s.set(q.inputs[0], a); s.set(q.inputs[1], b); return q.outputs[0]
    def mix(s, t, a, b): q = s.n.new('ShaderNodeMix'); q.data_type = 'RGBA'; s.set(q.inputs['Factor'], t); s.set([i for i in q.inputs if i.name == 'A' and i.type == 'RGBA'][0], a); s.set([i for i in q.inputs if i.name == 'B' and i.type == 'RGBA'][0], b); return [o for o in q.outputs if o.type == 'RGBA'][0]
    def ramp(s, x, a, b, lo=0., hi=1.): q = s.n.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; s.set(q.inputs[0], x); [setattr(q.inputs[i], 'default_value', v) for i, v in zip((1, 2, 3, 4), (a, b, lo, hi))]; return q.outputs[0]
    def noise(s, scale, detail=6., at=None, rough=.55): t = s.n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Roughness'].default_value = rough; s.l.new(at or s.obj(), t.inputs['Vector']); return t.outputs[0]
    def obj(s):
        if not hasattr(s, '_c'): s._c = s.n.new('ShaderNodeTexCoord')
        return s._c.outputs['Object']
    def tex(s, path, raw=False, ext='REPEAT', at=None):
        t = s.n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(path), check_existing=True); t.extension = ext
        if raw: t.image.colorspace_settings.name = 'Non-Color'
        if at is not None: s.l.new(at, t.inputs['Vector'])
        return t.outputs[0]
    def put(s, **k):
        for a, v in k.items(): s.set(s.p.inputs[dict(base='Base Color', rough='Roughness', metal='Metallic', normal='Normal', emit='Emission Color', power='Emission Strength', coat='Coat Weight', spec='Specular IOR Level')[a]], v)
        return s
    def bump(s, h, dist=.02, k=1., n=None): b = s.n.new('ShaderNodeBump'); b.inputs['Distance'].default_value = dist; b.inputs['Strength'].default_value = k; s.set(b.inputs['Height'], h); n is not None and s.l.new(n, b.inputs['Normal']); return b.outputs[0]
def solid(name, base, rough=.6, metal=0.): return Mat(name).put(base=base, rough=rough, metal=metal).m
LIT = lambda name: (1., 1.)                                             # 这一遍里各样灯面开多亮（看着、照出去），arena.py 按遍改
BULB = lambda name: 1.
def glow(name, seen, cast=None, colour=(1, 1, 1), image=None, quiet=False):
    """会亮的面：seen 是镜头里看着多亮，cast 是它往外照多亮，两个分开调"""
    cast = seen if cast is None else cast; seen, cast = seen * LIT(name)[0], cast * LIT(name)[1]; q = Mat(name); q.put(base=(.004, .004, .005), rough=.35, emit=q.tex(image) if image else colour); lp = q.n.new('ShaderNodeLightPath'); see = q.math('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']); q.put(power=q.math('ADD', q.math('MULTIPLY', see, seen), q.math('MULTIPLY', q.math('SUBTRACT', 1., see), seen if cast is None else cast))); q.m.cycles.emission_sampling = 'NONE' if quiet else 'AUTO'; return q.m
def concrete(name, tone=.30, tint=(1., 1.01, 1.03), calm=1.):
    """清水混凝土：云状深浅、模板缝、往下淌的水痕"""
    q = Mat(name); c = q.noise(.35, 8); f = q.noise(7., 6); st = q.noise(1., 5, at=(lambda m: (q.l.new(q.obj(), m.inputs[0]), setattr(m.inputs['Scale'], 'default_value', (1.6, 1.6, .10)), m.outputs[0])[2])(q.n.new('ShaderNodeMapping'))); v = q.math('MULTIPLY', q.ramp(c, .25, .75, 1 - .26 * calm, 1 + .16 * calm), q.math('MULTIPLY', q.ramp(f, .2, .8, 1 - .10 * calm, 1 + .08 * calm), q.ramp(st, .42, .70, 1.04, 1 - .28 * calm))); col = q.mix(1., (0, 0, 0), (1, 1, 1)); g = q.n.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs[0].default_value = tuple(tone * t for t in tint); q.l.new(v, g.inputs['Scale']); q.l.new(g.outputs[0], q.p.inputs['Base Color']); q.put(rough=q.ramp(c, .3, .7, .55, .82), normal=q.bump(f, .012, .6)); return q.m
def spot(name, at, to, power, size, col, blend=.3, r=.3):
    power *= BULB(name)
    if power <= 0: return None
    l = bpy.data.lights.new(name, 'SPOT'); l.energy = power; l.spot_size = math.radians(size); l.spot_blend = blend; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new(name, l); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); return o
