"""锻冶町那片泥地：推进最后几档停在这里。一整张起伏的泥面，车辙是压下去的沟，水洼是低处积的水，碎石散在上面。
渲染前由 scene.py 叫到 build(api)。水洼、老车辙、土堆的位置从 city_yuji.py 的 KAJI_* 读，和近景那张图对得上；深浅、碎石的随机数是自己的，不动城里别的东西。
单位：城的半径是 1，约 160 米。车辙宽 0.0036 约 60 厘米，两道相距 0.0104 约 1.7 米。"""
import importlib, math, numpy as np


def noise(x, y, f, seed):
    """平滑的格点噪声，约 -1～1"""
    g = np.random.default_rng(seed).uniform(-1, 1, (257, 257)).astype(np.float32); u, v = x * f + 1000.37, y * f + 1000.71; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10); i, j = i % 256, j % 256
    return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
def fbm(x, y, f, seed, o=4, gain=.5): return sum(noise(x, y, f * 2.03 ** i, seed + i) * gain ** i for i in range(o))
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def inside(x, y, pts):
    c = np.zeros(x.shape, bool); n = len(pts)
    for i in range(n): (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]; c ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-12) + x1)
    return c
def away(x, y, pts, closed=False):
    """离一条折线多远、走到第几（弧长）、在哪一侧"""
    best, along, side = np.full(x.shape, 9., np.float32), np.zeros(x.shape, np.float32), np.ones(x.shape, np.float32); L = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1] if closed else pts[1:]):
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); t = np.clip(((x - x0) * dx + (y - y0) * dy) / l ** 2, 0, 1); d = np.hypot(x - x0 - t * dx, y - y0 - t * dy); k = d < best; best = np.where(k, d, best); along = np.where(k, L + t * l, along); side = np.where(k, np.sign((x - x0) * dy - (y - y0) * dx), side); L += l
    return best, along, side
def axis(c, lo, hi, fine, reach, grow=1.045, most=.0028):
    """一排格线：中间 reach 以内最密，往外一格比一格宽"""
    def go(end, s):
        v, q, st = [], 0., fine
        while q < abs(end - c): q += st; v.append(c + s * q); st = st if q < reach else min(most, st * grow)
        return v
    return np.array(go(lo, -1)[::-1] + [c] + go(hi, 1), np.float32)


def build(api):
    bpy, K, C = api.bpy, api.K, importlib.import_module('city_yuji'); q = api.L['cities']['yuji']; X0, Y0 = -.707, -.493; Z = C.Z + .004; P = C.KAJI
    gx, gy = axis(X0, min(p[0] for p in P) - .012, max(p[0] for p in P) + .012, .00042, .085), axis(Y0, min(p[1] for p in P) - .012, max(p[1] for p in P) + .012, .00042, .085); x, y = np.meshgrid(gx, gy); rim, _, _ = away(x, y, P, True); ins = inside(x, y, P); edge = smooth(0, .010, np.where(ins, rim, 0)); out = np.where(ins, 0, rim)          # out：出了泥地多远。泥面往外多铺一圈、往下沉，插到路底下，边上才没有锯齿
    # 高低：大的起伏、踩实的坨、碎土
    h = fbm(x, y, 16, 1, 3) * .00055 + fbm(x, y, 70, 5, 3) * .00030 + np.abs(fbm(x, y, 260, 9, 3)) * .00017; tone = fbm(x, y, 26, 20, 4)
    for cx, cy, r in C.KAJI_HEAPS: d = np.hypot(x - cx, (y - cy) * 1.12) / r * (1 + .16 * fbm(x, y, 60, 31, 3)); m = np.clip(1.08 - d, 0, 1); h = h + r * .62 * m ** 1.12 * (1 + .10 * fbm(x, y, 150, 35, 3)); tone = tone + .35 * smooth(0, .3, m)
    # 水洼：先压出浅坑
    pit = np.zeros_like(h)
    for pts in C.KAJI_PUDDLES: cx, cy = np.mean(pts, 0); w, d_ = np.ptp([p[0] for p in pts]) / 2, np.ptp([p[1] for p in pts]) / 2; e = np.hypot((x - cx) / w, (y - cy) / d_) * (1 + .20 * fbm(x, y, 34, 41, 3) + .05 * fbm(x, y, 150, 45, 2)); pit = np.maximum(pit, 1 - smooth(.55, 1.25, e))
    h = h * (1 - .55 * pit) - .0021 * pit
    # 车辙：两边挤起一道土，沟底留着胎纹；有的地方深，有的地方快看不见
    rut = np.zeros_like(h); tracks = [(list(t), .8) for t in C.KAJI_TRACKS]
    for px, py, ang, k in ((-.028, .0, 1.02, 1), (.020, .012, 1.10, .85), (.0, -.03, .22, .95)): tracks.append(([(X0 + px + u * math.cos(ang) - 2.1 * u * u * math.sin(ang), Y0 + py + u * math.sin(ang) + 2.1 * u * u * math.cos(ang)) for u in np.linspace(-.125, .125, 41)], k))
    for i, (pts, k) in enumerate(tracks):
        d, s, side = away(x, y, pts); d = d * side + .0009 * noise(s, s * 0, 22, 60 + i); deep = k * (.62 + .45 * noise(s, s * 0 + i, 30, 70 + i)); total = float(s.max()); deep = deep * smooth(0, .03, s) * (1 - smooth(total - .03, total, s)); near = np.abs(d) < .016
        for e in (-.0052, .0052):
            a = np.abs(d - e) / .0019; bed = np.exp(-a ** 4) * near; lip = np.exp(-((a - 1.42) / .34) ** 2) * near * (.6 + .6 * noise(x, y, 240, 80 + i)); tread = np.sin((s + (d - e) * .8 * np.sign(d - e)) * 2 * math.pi / .00165) * bed * smooth(-.3, .5, noise(x, y, 60, 90 + i) + .2)
            h = h * (1 - .7 * bed * np.clip(deep, 0, 1)) + deep * (-.00085 * bed + .00042 * lip + .00013 * tread); rut = np.maximum(rut, bed * deep)
    # 积水：低于水面的地方填平
    level = -.00098 + .00010 * noise(x, y, 9, 50); wet = smooth(0, .00005, level - h) * edge; damp = 1 - smooth(0, .0011, h - level); h = np.maximum(h, level); h = h * edge - .007 * smooth(0, .0045, out); near_ = out < .009
    lin = lambda c: np.array(K.lin(c), np.float32); base, dark, light, water = lin('#6f6558'), lin('#544a3f'), lin('#7d7364'), lin('#5c5f60'); up = smooth(.2, 1.3, tone)[..., None]; dn = smooth(.1, 1.2, -tone)[..., None]; col = base + (light - base) * up * .75 + (dark - base) * dn * .55; col = col + (dark - col) * np.clip(damp * .62 + rut * .30, 0, .8)[..., None]; col = col * (1 + .07 * fbm(x, y, 420, 55, 2))[..., None]; col = col + (water - col) * wet[..., None]; rough = .86 - .42 * np.clip(damp, 0, 1) ** 2; rough = rough + (.045 - rough) * wet
    # 变成网格
    n, m = x.shape; r = q['r']; a = math.radians(q.get('rot', 0)); ax, ay = q['at']; cx, cy = api.world(ax, ay); z0 = api.base(q); hz = q.get('hz', 1); T = lambda X, Y, H: np.stack([(X * math.cos(a) - Y * math.sin(a)) * r + cx, (X * math.sin(a) + Y * math.cos(a)) * r + cy, H * r * hz + z0], -1).astype(np.float32)
    i = np.arange(n * m).reshape(n, m); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[near_[:-1, :-1] & near_[1:, 1:] & near_[:-1, 1:] & near_[1:, :-1]].astype(np.int32); me = bpy.data.meshes.new('泥地'); me.vertices.add(n * m); me.vertices.foreach_set('co', T(x, y, Z + h).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    at = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([col, rough[..., None]], -1).astype(np.float32).ravel()); wa = me.attributes.new('wet', 'FLOAT', 'POINT'); wa.data.foreach_set('value', wet.astype(np.float32).ravel())
    mt, nt, b, _ = K._nodes('泥地'); new, ln = nt.nodes.new, nt.links.new; v = new('ShaderNodeVertexColor'); v.layer_name = 'C'; ln(v.outputs[0], b.inputs['Base Color']); ln(v.outputs[1], b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .5
    tc, n1, n2, ad, bp, dry, aw = new('ShaderNodeNewGeometry'), new('ShaderNodeTexNoise'), new('ShaderNodeTexNoise'), new('ShaderNodeMath'), new('ShaderNodeBump'), new('ShaderNodeMath'), new('ShaderNodeAttribute'); [ln(tc.outputs['Position'], k_.inputs['Vector']) for k_ in (n1, n2)]; n1.inputs['Scale'].default_value = 260 / r * 2.2; n2.inputs['Scale'].default_value = 1500 / r; [setattr(k_.inputs['Detail'], 'default_value', 5) for k_ in (n1, n2)]; ad.operation = 'ADD'; ln(n1.outputs[0], ad.inputs[0]); ln(n2.outputs[0], ad.inputs[1]); aw.attribute_name = 'wet'; dry.operation = 'SUBTRACT'; dry.inputs[0].default_value = 1; ln(aw.outputs['Fac'], dry.inputs[1]); ln(ad.outputs[0], bp.inputs['Height']); ln(dry.outputs[0], bp.inputs['Strength']); bp.inputs['Distance'].default_value = .00022 * r; ln(bp.outputs[0], b.inputs['Normal'])
    o = bpy.data.objects.new('泥地', me); K.link(o); o.pass_index = api.index['yuji']; me.materials.append(mt)
    # 碎石和土块：大小不一，半埋着，水里和沟底少一些
    g = np.random.default_rng(77); N = 2600; rad = .15 * g.random(N) ** .62; th = g.uniform(0, 6.283, N); sx, sy = X0 + rad * np.cos(th), Y0 + rad * np.sin(th); size = .00022 + .0011 * g.random(N) ** 4.5; ico = [(0, 0, 1)] + [(.894 * math.cos(t), .894 * math.sin(t), .447) for t in np.arange(5) * 1.2566] + [(.894 * math.cos(t), .894 * math.sin(t), -.447) for t in np.arange(5) * 1.2566 + .628]; I = np.array(ico, np.float32); F0 = [(0, 1 + i_, 1 + (i_ + 1) % 5) for i_ in range(5)] + [(1 + i_, 6 + i_, 1 + (i_ + 1) % 5) for i_ in range(5)] + [(6 + i_, 6 + (i_ + 1) % 5, 1 + (i_ + 1) % 5) for i_ in range(5)]
    gi, gj = np.clip(np.searchsorted(gx, sx), 0, m - 1), np.clip(np.searchsorted(gy, sy), 0, n - 1); keep = (edge[gj, gi] > .9) & (wet[gj, gi] < .1) & ((rut[gj, gi] < .3) | (g.random(N) < .25)); V, F, kinds = [], [], []
    for k_ in np.flatnonzero(keep): t = g.uniform(0, 6.283); p = I * g.uniform(.72, 1.25, I.shape) * [1, g.uniform(.6, 1), g.uniform(.45, .8)] * size[k_]; c_, s_ = math.cos(t), math.sin(t); V.append(T(sx[k_] + p[:, 0] * c_ - p[:, 1] * s_, sy[k_] + p[:, 0] * s_ + p[:, 1] * c_, Z + h[gj[k_], gi[k_]] + p[:, 2] + size[k_] * .12)); F += [tuple(j_ + 11 * len(kinds) for j_ in tri) for tri in F0]; kinds.append(int(g.integers(0, 3)))
    me = bpy.data.meshes.new('碎石'); me.from_pydata([tuple(p) for p in np.concatenate(V)], [], F); [me.materials.append(K.paint('碎石' + c_, c_, rough=.85, vary=.05)) for c_ in ('#7d7364', '#655b4e', '#857c6e')]; me.polygons.foreach_set('material_index', np.repeat(kinds, len(F0)).astype(np.int32)); me.update(); o = bpy.data.objects.new('碎石', me); K.link(o); o.pass_index = api.index['yuji']; print('注意：泥地', n, '×', m, '格，碎石', len(kinds), '颗，积水占', f'{float(wet[ins].mean()):.1%}')
