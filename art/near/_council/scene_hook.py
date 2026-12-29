"""渲染前往谢拉格里加东西：一棵棵针叶树（按 terrain.py 的 wood 层种）、佩尔罗契家的石头小屋、布朗陶家的木屋、湖边的灯柱。树算地面（物体编号 1），颜色由 paint.py 定；小屋算小地方 shiwu、muwu。"""
import json, math, pathlib, random, numpy as np
import terrain as T


PUSH = json.load(open(pathlib.Path(__file__).resolve().parent / 'push.json')); ZOOM = 1.
def firs(api, px, py, z, ht, rad):
    """六种带枝层的松树轮着用（同一个网格多处摆，不占内存），颜色归 paint.py 管，雪按料子的白认"""
    import fine, city_shengshan as T_; bpy = api.bpy; cx, cy = api.L['camera']['target']; kinds = []; mats = {k: api.K.paint('远树' + k, c, rough=.95, vary=.2) for k, c in (('pine', '#4c534c'), ('snow', '#b6c2d4'), ('deep', '#2c2620'))}
    for i in range(6):
        m = fine.M(); T_.pine(m, random.Random(500 + i), 0, 0, 0, 1., .34); me = bpy.data.meshes.new(f'远树{i}'); V, F, I = [], [], []
        for j, (k, (v, f)) in enumerate(m.d.items()): n = len(V); V += v; F += [tuple(a + n for a in q) for q in f]; I += [j] * len(f); me.materials.append(mats['pine' if k.startswith('pine') else k])
        me.from_pydata(V, [], F); me.polygons.foreach_set('material_index', I); me.update(); q = np.array(V); kinds.append((me, float(q[:, 2].max()), float(np.percentile(np.hypot(q[:, 0], q[:, 1]), 97))))
    g = random.Random(77)
    for a, b, c, h, w in zip(px, py, z, ht, rad): me, top, wide = kinds[g.randrange(6)]; o = bpy.data.objects.new('树', me); o.location = (a - cx, cy - b, c); s = float(w) / wide * 1.02; o.scale = (s, s, float(h) / top); o.rotation_euler = (0, 0, g.uniform(0, 6.28)); o.pass_index = 1; api.K.link(o)
    print('注意：种了', len(px), '棵走近看的树')
def trees(api, W, step, hi, seed=11):
    """在 wood 层上撒树：离得近的密，边上稀；三层尖塔，顶上那层小"""
    S = 1.; r = np.random.default_rng(seed); res, X0, Y0 = (float(W[k]) for k in ('res', 'X0', 'Y0')); wood, H, vic = W['wood'], W['H'], W['vic']; h, w = wood.shape; x0, y0, x1, y1 = api.L['foot']
    gx, gy = np.meshgrid(np.arange(x0 - 3, x1 + 3, step), np.arange(y0 - 6, y1 + 3, step)); px = (gx + r.uniform(-.48, .48, gx.shape) * step).ravel(); py = (gy + r.uniform(-.48, .48, gy.shape) * step).ravel(); u = ((px - X0) / res).astype(int); v = ((py - Y0) / res).astype(int); ok = (u > 2) & (v > 2) & (u < w - 3) & (v < h - 3); px, py, u, v = px[ok], py[ok], u[ok], v[ok]
    d = wood[v, u]; ok = (r.random(len(d)) < np.clip(d * 1.4 - .35, 0, 1)) & (H[v, u] > .02); px, py, u, v, d = px[ok], py[ok], u[ok], v[ok], d[ok]; z = H[v, u]; n = len(px); ht = hi * r.uniform(.62, 1.25, n) * (.62 + .38 * d) * np.where(r.random(n) < .06, 1.35, 1); rad = ht * r.uniform(.20, .27, n)
    if ZOOM > 1.5: return firs(api, px, py, z, ht, rad)
    ring = np.stack([np.cos(np.arange(6) * np.pi / 3), np.sin(np.arange(6) * np.pi / 3)], -1); cx, cy = api.L['camera']['target']; V, F = [], []; base = 0
    for lo, up, wd in ((.06, .58, 1.), (.34, .82, .74), (.62, 1.0, .46)):
        a = r.uniform(0, 6.28, n); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; k = (rad * wd)[:, None] * r.uniform(.8, 1.15, (n, 6)); rx = (ring[None, :, 0] * c - ring[None, :, 1] * s) * k; ry = (ring[None, :, 0] * s + ring[None, :, 1] * c) * k; vz = np.repeat((z + ht * lo)[:, None], 6, 1) - r.uniform(0, .05, (n, 6)) * ht[:, None]
        P = np.concatenate([np.stack([px[:, None] - cx + rx, cy - py[:, None] + ry, vz], -1), np.stack([px - cx, cy - py, z + ht * up], -1)[:, None]], 1); V.append(P.reshape(-1, 3)); i = base + np.arange(n)[:, None, None] * 7; f = np.array([[j, (j + 1) % 6, 6] for j in range(6)])[None]; F.append((i + f).reshape(-1, 3)); base += n * 7
    V = np.concatenate(V).astype(np.float32); F = np.concatenate(F).astype(np.int32); bpy = api.bpy; me = bpy.data.meshes.new('树'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True); o = bpy.data.objects.new('树', me); api.K.link(o); o.pass_index = 1; me.materials.append(api.K.paint('树', '#6a6f68', rough=.95, vary=0)); print('注意：种了', n, '棵树')


def gable(m, wall, x, y, z, w, d, h, a, top='snow', pitch=.62):
    """坡顶小屋：墙埋进地里一截，雪顶出檐，檐口一条暗边"""
    m.box(wall, x, y, z - .5, w, d, h + .5, a); ca, sa = math.cos(a), math.sin(a); P = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); W, D, e, r = w * .60, d * .68, z + h * .92, d * pitch
    for k, dz, q in (('eave', 0, 1), (top, .045, .985)): m.add(k, [P(-W * q, -D * q, e + dz), P(W * q, -D * q, e + dz), P(W * q, D * q, e + dz), P(-W * q, D * q, e + dz), P(-W * q, 0, e + r + dz), P(W * q, 0, e + r + dz)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)])


def put(api, m, mats, code):
    for k, (v, f) in m.d.items(): me = api.bpy.data.meshes.new(code + k); me.from_pydata(v, [], f); me.update(); o = api.bpy.data.objects.new(code + k, me); api.K.link(o); o.pass_index = api.index[code]; me.materials.append(api.K.paint(code + k, mats[k][0], rough=mats[k][1], vary=.03, emit=mats[k][2]))


def huts(api, spots, code, stone, seed):
    """一簇五到八栋，围着一块空场，朝向大体一致；石头屋带粗烟囱和矮石墙，木屋带柴垛"""
    r = random.Random(seed); m = api.M()
    for x, y in spots:
        n = r.randint(5, 8) if stone else r.randint(4, 6); base = r.uniform(-.35, .35); done = []
        for i in range(n * 12):
            if len(done) >= n: break
            t, q = r.uniform(0, 6.28), r.uniform(.45, 1.65); X, Y = x + math.cos(t) * q, y + math.sin(t) * q * .82
            if any(math.hypot(X - p, (Y - s) * 1.1) < .95 for p, s in done): continue
            done.append((X, Y)); k = r.choice((.85, 1, 1, 1.3)); wx, wy = api.world(X, Y); z = min(api.ground(X + a, Y + b) for a, b in ((-.3, 0), (.3, 0), (0, .3), (0, -.3))); a = base + r.choice((0, 0, 1.57)); w, d, h = .78 * k, .52 * k, .30 * r.uniform(.85, 1.2); gable(m, 'wall' if r.random() < .7 else 'wall2', wx, wy, z, w, d, h, a, 'snow', .5 if stone else .8)
            if stone: cx, cy = wx + math.cos(a) * w * .42, wy + math.sin(a) * w * .42; m.box('stone', cx, cy, z, .15, .15, h + .52); m.box('snow', cx, cy, z + h + .52, .16, .16, .03)
            else: m.box('eave', wx + math.sin(a) * d * .8, wy - math.cos(a) * d * .8, z, w * .5, .1, .12, a)
            if r.random() < .5: m.box('glow', wx + math.sin(a) * d * .505, wy - math.cos(a) * d * .505, z + h * .35, .09, .02, .10, a)
        if stone:
            for i in range(9): t = base + i * .42 + .3; m.box('stone', *api.world(x + math.cos(t) * 2.0, y + math.sin(t) * 1.5), api.ground(x + math.cos(t) * 2.0, y + math.sin(t) * 1.5) - .1, .52, .12, .22, -t + 1.57)
    put(api, m, {'wall': ('#6d6a68' if stone else '#6b3a24', .85, 0), 'wall2': ('#7c6f62' if stone else '#4a2c1f', .85, 0), 'stone': ('#77777a', .9, 0), 'eave': ('#2c2623', .9, 0), 'snow': ('#c3ccd8', .9, 0), 'glow': ('#ffc070', .7, 1.3)}, code)


def build(api):
    if api.only: return          # 搭城的人单看一座城时不种树，免得挡
    global ZOOM; far = json.load(open(pathlib.Path(__file__).resolve().parents[1] / PUSH['near'] / 'nation.json'))['camera']['dist']; ZOOM = far / api.L['camera']['dist']; W = np.load(api.L['ground'])
    if 'wood' in W.files: trees(api, W, .42, .98)
    huts(api, T.HUTS, 'shiwu', True, 21); huts(api, T.CABINS + T.FAR, 'muwu', False, 22)
