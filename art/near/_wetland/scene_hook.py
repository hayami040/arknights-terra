"""黑森林：一棵一棵种真的针叶树，低太阳下才有一条条长影子。种在哪、多密读 terrain.py 的 forest 层。
树的 pass_index 是 3（不是城，不提亮），颜色归 paint.py；材质的本色分得出针叶、树干、霜。"""
import math, random, numpy as np


def cone(V, F, ring, x, y, z, r, h, n, rnd, droop=.18):
    """一层枝叶：外圈长短交错的尖角，往下垂"""
    b = len(V); a0 = rnd.random() * 6.28
    for i in range(n * 2): a = a0 + i * math.pi / n; q = r * (1.0 if i % 2 == 0 else .52) * rnd.uniform(.82, 1.12); V.append((x + q * math.cos(a), y + q * math.sin(a), z - droop * r * (1 if i % 2 == 0 else .2)))
    V.append((x, y, z + h)); [F.append((b + i, b + (i + 1) % (2 * n), b + 2 * n)) for i in range(2 * n)]


def spruce(rnd, lv=6, n=7, thin=1.):
    """一棵云杉，高 1。返回 (针叶, 霜, 树干) 三份 (点, 面)"""
    A, B, T = ([], []), ([], []), ([], []); lx, ly = rnd.uniform(-.04, .04), rnd.uniform(-.04, .04)
    for i in range(lv):
        t = i / lv; z = .13 + .80 * t; r = (.235 * (1 - t) ** .85 + .02) * thin * rnd.uniform(.9, 1.1); cone(*A, None, lx * z, ly * z, z, r, .26 * (1 - .35 * t), n, rnd)
        if i >= lv - 2: cone(*B, None, lx * z, ly * z, z + .055, r * .62, .235 * (1 - .35 * t), n, rnd, .1)
    for s in range(5): a = s * 1.2566; T[0].append((.028 * math.cos(a), .028 * math.sin(a), -.25))
    T[0].append((lx * .5, ly * .5, .5)); [T[1].append((s, (s + 1) % 5, 5)) for s in range(5)]; return A, B, T


def old(rnd):
    """原初森林的老树：粗直的光杆，几根枯枝，高 1"""
    A, B, T = ([], []), ([], []), ([], []); lx, ly = rnd.uniform(-.16, .16), rnd.uniform(-.12, .12); n = 7; P = [(0, .060), (.12, .042), (.55, .032), (1.0, .012)]
    for z, r in P: [T[0].append((lx * z + r * math.cos(i * 6.2832 / n), ly * z + r * math.sin(i * 6.2832 / n), z - (.25 if z == 0 else 0))) for i in range(n)]
    for k in range(3): [T[1].append((k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n, k * n + n + i)) for i in range(n)]
    for _ in range(7):
        z = rnd.uniform(.38, .95); a = rnd.random() * 6.28; L = rnd.uniform(.10, .26) * (1.15 - z * .6); w = .010; x, y = lx * z, ly * z; c, s = math.cos(a), math.sin(a); e = (x + c * L, y + s * L, z + rnd.uniform(-.02, .10)); b = len(T[0]); T[0].extend([(x - s * w, y + c * w, z), (x + s * w, y - c * w, z), (x, y, z + .025), e]); T[1].extend([(b, b + 1, b + 3), (b + 1, b + 2, b + 3), (b + 2, b, b + 3)])
    return A, B, T


def build(api):
    if api.only or api.draft: return
    G = np.load(api.L['ground'].parents[2] / 'sami/ground.npz'); K_ = np.load(api.L['ground'])          # 推近用：一律照近景整张地形种，每一档种出来的位置才一样；镜头外的不留
    kx, ky, kr, (kh, kw) = float(K_['X0']), float(K_['Y0']), float(K_['res']), K_['H'].shape
    
    if 'forest' not in G.files: return
    f, H = G['forest'], G['H']; res, X0, Y0 = (float(G[k]) for k in ('res', 'X0', 'Y0')); R = np.random.default_rng(12); rnd = random.Random(5); st = .62; h, w = f.shape; bpy, K = api.bpy, api.K
    kinds = [spruce(rnd, rnd.choice((5, 6, 7)), rnd.choice((6, 7, 8)), rnd.uniform(.85, 1.15)) for _ in range(10)] + [old(rnd) for _ in range(6)]; out = [[[], [], 0] for _ in range(3)]; n = 0
    ys, xs = np.nonzero(f > .05); x0, x1, y0, y1 = xs.min() * res + X0, xs.max() * res + X0, ys.min() * res + Y0, ys.max() * res + Y0
    for y in np.arange(y0, y1, st * .86):
        for x in np.arange(x0, x1, st):
            px, py = x + R.normal() * st * .34, y + R.normal() * st * .34; i, j = int((py - Y0) / res), int((px - X0) / res)
            if not (0 <= i < h and 0 <= j < w) or R.random() > f[i, j]: continue
            heart = math.exp(-(math.hypot(px - 467.4, (py - 128.6) * .9) / 5.2) ** 4); k = int(R.integers(10, 16)) if R.random() < .05 + .62 * heart else int(R.integers(0, 10)); rim_ = min(max((py - 134.0) / 3.5, 0), 1)
            if R.random() < .40 * rim_: continue          # 南沿稀一点，影子才分得开
            s = (R.uniform(2.3, 3.2) if k >= 10 else R.uniform(1.15, 2.1) * (1 + .15 * R.random() * (R.random() < .2))) * (.72 + .28 * f[i, j]); a = R.random() * 6.28; wd = s * R.uniform(.88, 1.2); ca, sa = math.cos(a), math.sin(a); n += 1
            for q in range(3):
                V, F = kinds[k][q]
                if not V or (q == 1 and R.random() > .34): continue
                if not (kx < px < kx + kw * kr and ky < py < ky + kh * kr): continue
                V = np.array(V, np.float32); o = np.stack([(V[:, 0] * ca - V[:, 1] * sa) * wd, (V[:, 0] * sa + V[:, 1] * ca) * wd, V[:, 2] * s], -1); wx, wy = api.world(px, py); o += np.array([wx, wy, float(H[i, j])], np.float32); b = out[q]; b[0].append(o); b[1] += [tuple(v + b[2] for v in g) for g in F]; b[2] += len(o)
    for (V, F, _), nm, col in zip(out, ('针叶', '霜', '树干'), ('#26343c', '#dfe6ef', '#4b4640')):
        if not V: continue
        me = bpy.data.meshes.new(nm); me.from_pydata(np.concatenate(V).tolist(), [], F); me.update(); o = bpy.data.objects.new(nm, me); K.link(o); o.pass_index = 3; me.materials.append(K.paint(nm, col, rough=.9, vary=.02))
    print('注意：种了', n, '棵树', sum(len(b[1]) for b in out), '个面')
