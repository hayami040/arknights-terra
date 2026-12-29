"""看台上的人：十来种站姿，头上多半是库兰塔的马耳朵。身子由球、棍、锥拼起来再熔成一体，存进 out/orgs/kawalerielki/arena/people.blend。
面朝 +x。颜色分五块（part）：0 衣服 1 头发 2 皮肤 3 裤子 4 手机屏 5 荧光棒。用法：blender -b -P people.py"""
import bpy, math, pathlib, numpy as np
OUT = pathlib.Path(__file__).resolve().parents[4] / 'out/orgs/kawalerielki/arena'; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
V3 = lambda *a: np.array(a, float)

def capsule(a, b, ra, rb, n=12, m=6):
    a, b = V3(*a), V3(*b); d = b - a; L = np.linalg.norm(d); d = d / L if L > 1e-6 else V3(0, 0, 1); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); P = []
    for q in np.linspace(-math.pi / 2, 0, m): P.append((ra * math.cos(q), ra * math.sin(q)))
    for q in np.linspace(0, math.pi / 2, m): P.append((rb * math.cos(q), L + rb * math.sin(q)))
    v = np.array([a + d * z + max(r, 1e-4) * (u * math.cos(t) + w * math.sin(t)) for r, z in P for t in np.arange(n) / n * 2 * math.pi]); f = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(P) - 1) for j in range(n)]; return v, f
def egg(c, r, tilt=0.): v, f = capsule((0, 0, 0), (0, 0, 1e-9), 1, 1, 16, 9); v = v * V3(*r); co, si = math.cos(tilt), math.sin(tilt); v = np.c_[v[:, 0] * co + v[:, 2] * si, v[:, 1], -v[:, 0] * si + v[:, 2] * co]; return v + V3(*c), f

def build(name, ears='horse', hair='short', arms=('down', 'down'), hood=False, wide=1., coat=False):
    P = []; add = lambda part, vf: P.append((part, vf)); H = 1.52
    add(3, capsule((0, -.09, .05), (0, -.10, .85), .075, .095)); add(3, capsule((0, .09, .05), (0, .10, .85), .075, .095)); add(3, egg((.03, -.09, .04), (.13, .055, .05))); add(3, egg((.03, .09, .04), (.13, .055, .05)))
    add(0, egg((0, 0, .95), (.125, .175 * wide, .16))); add(0, egg((0, 0, 1.18), (.13, .19 * wide, .24))); add(0, capsule((0, -.15 * wide, 1.345), (0, .15 * wide, 1.345), .075, .075))
    if coat: add(0, capsule((-.02, 0, 1.0), (-.03, 0, .62), .16, .20))
    add(2, capsule((0, 0, 1.36), (.01, 0, H - .06), .052, .05)); add(2, egg((.015, 0, H + .02), (.092, .078, .112)))
    if hood: add(0, egg((-.018, 0, H + .03), (.120, .110, .142))); add(0, egg((-.05, 0, H - .13), (.12, .15, .08)))
    else:
        add(1, egg((-.018, 0, H + .055), (.104, .094, .105)))
        if hair == 'bob': add(1, egg((-.035, 0, H - .03), (.088, .100, .115)))
        if hair == 'long': add(1, egg((-.05, 0, H - .06), (.080, .098, .13))); add(1, capsule((-.085, 0, H - .08), (-.11, 0, H - .42), .072, .038))
        if hair == 'tail': add(1, egg((-.12, 0, H + .07), (.05, .042, .05))); add(1, capsule((-.14, 0, H + .05), (-.19, 0, H - .30), .040, .018))
        if hair == 'cap': add(0, egg((-.005, 0, H + .085), (.112, .100, .078))); add(0, egg((.095, 0, H + .055), (.075, .072, .014)))
    for s in (-1, 1):
        if ears == 'horse': add(1, capsule((-.02, s * .052, H + .12), (-.012, s * .072, H + .235), .029, .008))
        if ears == 'dog': add(1, capsule((-.01, s * .070, H + .11), (.0, s * .108, H + .165), .036, .014))
        if ears == 'round': add(1, egg((-.02, s * .072, H + .135), (.018, .036, .036)))
    for s, how in zip((-1, 1), arms):
        sh = (0, s * .20 * wide, 1.345); E, W = dict(down=((-.02, s * .245, 1.08), (.05, s * .235, .83)), up=((.05, s * .27, 1.60), (.04, s * .235, 1.90)), high=((.02, s * .225, 1.64), (.03, s * .16, 1.96)), front=((.10, s * .22, 1.12), (.27, s * .06, 1.30)), phone=((.12, s * .20, 1.18), (.30, s * .055, 1.50)), hip=((-.06, s * .34, 1.10), (.03, s * .19, .93)), wave=((.06, s * .33, 1.50), (.05, s * .40, 1.82)))[how]
        add(0, capsule(sh, E, .066, .052)); add(0, capsule(E, W, .052, .038)); d = V3(*W) - V3(*E); d /= np.linalg.norm(d); add(2, egg(V3(*W) + d * .045, (.040, .036, .048)))
    vs, fs, n = [], [], 0
    for _, (v, f) in P: vs.append(v); fs += [[i + n for i in q] for q in f]; n += len(v)
    me = bpy.data.meshes.new(name); me.from_pydata(np.concatenate(vs).tolist(), [], fs); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    me.remesh_voxel_size = .013; bpy.ops.object.voxel_remesh(); m = o.modifiers.new('s', 'SMOOTH'); m.iterations = 6; m.factor = .5; bpy.ops.object.modifier_apply(modifier='s'); me = o.data
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); best, part = np.full(len(v), 9.), np.zeros(len(v))
    from mathutils.kdtree import KDTree
    for k, (q, _) in P:
        t = KDTree(len(q)); [t.insert(c, i) for i, c in enumerate(q)]; t.balance(); d = np.array([t.find(c)[2] for c in v]); near = d < best; best[near], part[near] = d[near], k
    head = (v[:, 2] > H - .11) & (np.abs(v[:, 1]) < .12) & (np.abs(v[:, 0]) < .16) & np.isin(part, (1, 2)); face = (v[:, 0] > .048) & (v[:, 2] < H + .075); part[head] = np.where(face[head], 2, 1)
    return o, part
def finish(o, part, extra=()):
    """贴上手机、荧光棒这些小方块，写进颜色块，再另存一份给远处用的简版"""
    me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = [list(p.vertices) for p in me.polygons]
    for k, c, s in extra: q = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * V3(*s) + V3(*c); n = len(v); v = np.r_[v, q]; f += [[i + n for i in w] for w in ([0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3])]; part = np.r_[part, np.full(8, k)]
    a = bpy.data.meshes.new(o.name + 'a'); a.from_pydata(v.tolist(), [], f); a.attributes.new('part', 'FLOAT', 'POINT').data.foreach_set('value', part.astype(np.float32)); a.polygons.foreach_set('use_smooth', np.ones(len(a.polygons), bool)); name = o.name; bpy.data.objects.remove(o); near = bpy.data.objects.new('near_' + name, a); S.collection.objects.link(near)
    far = near.copy(); far.data = a.copy(); far.name = 'far_' + name; S.collection.objects.link(far); bpy.context.view_layer.objects.active = far; d = far.modifiers.new('d', 'DECIMATE'); d.ratio = .035; bpy.ops.object.modifier_apply(modifier='d'); print(name, len(a.vertices), len(far.data.vertices))
PHONE = [(6, (.345, 0, 1.56), (.012, .155, .082)), (4, (.337, 0, 1.56), (.004, .146, .074))]; STICK = [(5, (.05, .245, 2.12), (.026, .026, .30))]
K = [dict(arms=('down', 'down')), dict(hair='tail', arms=('front', 'front')), dict(arms=('up', 'down'), hair='short'), dict(arms=('high', 'high'), hair='bob'), dict(arms=('phone', 'phone'), hair='long'), dict(arms=('down', 'up'), hair='tail'), dict(hood=True, arms=('down', 'down'), coat=True), dict(ears='dog', arms=('wave', 'down'), hair='bob'), dict(ears='none', hair='cap', arms=('hip', 'hip'), wide=1.12), dict(ears='round', arms=('front', 'front'), wide=1.1), dict(ears='horse', hair='long', arms=('down', 'down'), coat=True), dict(ears='horse', hair='cap', arms=('phone', 'phone'))]
EX = {4: PHONE, 11: PHONE, 5: STICK}
for i, k in enumerate(K): finish(*build(f'p{i:02d}', **k), EX.get(i, ()))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'people.blend'), compress=True); print('Saved', len(K))
