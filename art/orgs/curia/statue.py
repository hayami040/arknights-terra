"""搭天使像：头和衣服（form.py 塑好的浮雕）、手（hands/ 算好的）、铳、十片羽板、光环。照《众生行记》0:19.6 那一格。
<Blender> -b --factory-startup --python art/orgs/curia/statue.py -- 存成.blend form.npz hands.npz
1 个画面像素（1920×824 那一格）= 2 毫米；画面 y 164 是头顶，高 1.86 米。朝 -y。"""
import bpy, math, sys
import numpy as np

OUT, FORM, HANDS = sys.argv[sys.argv.index('--') + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
S, D, PX = bpy.context.scene, bpy.data, .002
# 机位在 .55 米高、9 米外：离镜头近的东西在画面里会偏高偏大，按深度 d（米，往后为正）折算回去
CZ = .55
X = lambda x, d=0: (x - 960) * PX * (9 + d) / 9
Z = lambda y, d=0: CZ + (1.86 - (y - 164) * PX - CZ) * (9 + d) / 9


def link(name, mesh):
    o = D.objects.new(name, mesh)
    S.collection.objects.link(o)
    return o


# ---------- 头和衣服：浮雕变成网格 ----------
F = np.load(FORM)
z, r = F['z'], float(F['r'])
h, w = z.shape
u = float(F['x0']) + (np.arange(w) + .5) / r
v = float(F['y0']) + (np.arange(h) + .5) / r
ok = z > -500
d = np.where(ok, -z * PX, 0)
co = np.stack([X(u[None], d), d, Z(v[:, None], d)], -1).reshape(-1, 3).astype(np.float32)
i = np.arange(h * w).reshape(h, w)
q = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]
f = np.stack([i[:-1, :-1][q], i[1:, :-1][q], i[1:, 1:][q], i[:-1, 1:][q]], 1)
used = np.zeros(h * w, bool); used[f.ravel()] = True
new = np.cumsum(used) - 1
co, f = co[used], new[f].astype(np.int32)
me = D.meshes.new('cloth')
me.vertices.add(len(co)); me.vertices.foreach_set('co', co.ravel())
me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel())
me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32))
me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
me.update(calc_edges=True); me.validate()
link('cloth', me)
print('浮雕', len(co), '个点', flush=True)

# ---------- 手：真人手的模型摆成托铳的姿势，见 hands/ ----------
GY = -.335
GZ = Z(402, GY)
F = np.load(HANDS)
me = D.meshes.new('hands'); me.from_pydata(F['V'].tolist(), [], F['F'].tolist()); me.update()
me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
link('hands', me)

# ---------- 铳：一节节放样，截面是圆角的，上沿接光、下沿落黑 ----------
gun = []
g = lambda x: X(x, GY)


def loft(rows, deep=.016, power=2.6, n=40):
    """rows：每一站的 (画面 x, 上沿 y, 下沿 y)"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    c, q = np.cos(a), np.sin(a)
    c, q = np.sign(c) * np.abs(c) ** (2 / power), np.sign(q) * np.abs(q) ** (2 / power)
    co, fa = [], []
    for x, top, low in rows:
        z0, h = (Z(top, GY) + Z(low, GY)) / 2, abs(Z(top, GY) - Z(low, GY)) / 2
        co += [(g(x), GY + deep * k, z0 + h * e) for k, e in zip(c, q)]
    m = len(rows)
    for i in range(m - 1):
        fa += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    fa += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    me = D.meshes.new('g'); me.from_pydata(co, [], fa); me.update()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    gun.append(link('g', me))


loft([(736, 397, 408), (738, 396, 409.5), (760, 396, 409), (800, 396.5, 408), (836, 397, 406.5), (858, 397, 405), (872, 396.6, 405.4), (884, 396.5, 407)], .015)          # 枪托
loft([(882, 396, 407.4), (884, 395.6, 408), (930, 395.6, 408), (1001, 396, 408), (1003, 396.6, 407)], .017, 3.4)                                                          # 机匣
loft([(1000, 397, 403.4), (1214, 397, 403.4), (1216, 397.6, 402.8)], .0075, 2)                                                                                           # 上面的长管
loft([(1000, 402.6, 408.4), (1168, 402.6, 408.4), (1170, 403.2, 407.8)], .0065, 2)                                                                                       # 下面的短管
loft([(1095, 395.6, 409.4), (1096, 395, 410), (1103, 395, 410), (1104, 395.6, 409.4)], .013, 4); loft([(1132, 395.6, 409.4), (1133, 395, 410), (1140, 395, 410), (1141, 395.6, 409.4)], .013, 4)
loft([(961.6, 377, 397), (962.4, 376, 397), (970.6, 376, 397), (971.4, 377, 397)], .009, 4)                                                                               # 拉机柄
loft([(1004, 394.6, 397.6), (1052, 394.6, 397.6)], .004, 4); loft([(888, 393.6, 396.4), (957, 393.6, 396.4)], .005, 4)
bpy.ops.object.select_all(action='DESELECT')
for o in gun:
    o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.join(); bpy.context.object.name = 'gun'

# ---------- 十片羽板：照那一格量的四个角，号码也照它 ----------
L = {11: [(666, 296), (688, 282), (792, 283), (712, 301)], 9: [(603, 366), (636, 333), (834, 294), (662, 368)], 7: [(711, 386), (737, 352), (790, 334), (745, 379)], 5: [(717, 480), (737, 412), (836, 333), (750, 467)], 3: [(765, 614), (759, 530), (803, 440), (805, 574)]}
def worn(c, seed):
    """板边利落，只有一两处磕掉的小缺口。角不动"""
    r = np.random.default_rng(seed); out = []; mid = np.mean(c, 0)
    for a, b in zip(map(np.array, c), map(np.array, c[1:] + c[:1])):
        n = max(3, int(np.hypot(*(b - a)) / 1.6)); t = np.arange(n) / n; e = (b - a) / np.hypot(*(b - a)); q = np.array([-e[1], e[0]])
        if q @ (mid - a) < 0: q = -q
        deep = np.abs(r.normal(0, .035, n)); L = np.hypot(*(b - a))
        for _ in range(int(r.random() < .42)):
            at, wide, d = r.uniform(.15, .85) * L, r.uniform(1.6, 3.4), r.uniform(.7, 1.5); deep += d * np.clip(1 - np.abs(t * L - at) / wide, 0, 1) ** .7 * r.uniform(.7, 1, n)
        deep[0] = 0; out += [tuple(a + (b - a) * u + q * k) for u, k in zip(t, deep)]
    return out


for i, (n, c) in enumerate(L.items()):
    for k in (0, 1):
        y0 = .16 + .015 * i
        pts = [(X(1920 - x if k else x, y0), y0, Z(y, y0)) for x, y in worn(c, n * 2 + k)]
        me = D.meshes.new('p'); me.from_pydata(pts[::-1] if k else pts, [], [tuple(range(len(pts)))])
        o = link(f'plate{n + k}', me)
        m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .014
        m = o.modifiers.new('b', 'BEVEL'); m.width = .0016; m.segments = 2
bpy.ops.mesh.primitive_torus_add(major_radius=.108, minor_radius=.0042, major_segments=160, minor_segments=20, location=(0, .02, Z(142)))
bpy.context.object.name = 'halo'; bpy.ops.object.shade_smooth()
bpy.ops.wm.save_as_mainfile(filepath=OUT)
