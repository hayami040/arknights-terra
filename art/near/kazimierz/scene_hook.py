"""针叶林：一棵棵小尖树种在 terrain.py 的 wood 层上。编号写成地面（1），颜色由 paint.py 按 wood 层压成深绿黑。茨沃涅克脚下那几丛是光秃的直树干（Avg_bg_bg_coldforest.png）"""
import math, random, numpy as np


def build(api):
    if api.only or api.draft: return
    bpy, L = api.bpy, api.L; W = np.load(L['ground'])
    if 'wood' not in W.files: return
    wood, res, X0, Y0 = W['wood'], float(W['res']), float(W['X0']), float(W['Y0']); r = random.Random(17); V, F = [], []; step = .62; fx0, fy0, fx1, fy1 = L['foot']; dz = L['cities']['dzwonek']['at']; n = 0
    at = lambda x, y: float(wood[min(max(int((y - Y0) / res), 0), wood.shape[0] - 1), min(max(int((x - X0) / res), 0), wood.shape[1] - 1)])
    def cone(x, y, z0, z1, rad, k=5):
        a = r.random() * 6.28; b = len(V); V.extend((x + rad * math.cos(a + i * 6.2832 / k), y + rad * math.sin(a + i * 6.2832 / k), z0) for i in range(k)); V.append((x, y, z1)); F.extend((b + i, b + (i + 1) % k, b + k) for i in range(k))
    y = max(fy0, 200)
    while y < min(fy1, 318):
        x = max(fx0, 490)
        while x < min(fx1, 640):
            px, py = x + r.uniform(-.30, .30), y + r.uniform(-.30, .30); q = at(px, py); x += step
            if q < .25 or r.random() > q * .92: continue
            X, Y = api.world(px, py); z = api.ground(px, py); h = r.uniform(1.0, 2.0) * (.75 + .4 * q); n += 1
            if math.hypot(px - dz[0], py - dz[1]) < 13: cone(X, Y, z - .1, z + h * 1.1, .07, 4); continue
            w = h * r.uniform(.21, .27); cone(X, Y, z - .1, z + h * .62, w); cone(X, Y, z + h * .34, z + h, w * .66)
        y += step
    me = bpy.data.meshes.new('林'); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new('林', me); api.K.link(o); o.pass_index = 1; me.materials.append(api.K.paint('林', '#8b9080', rough=.95, vary=.05)); print('种树', n, '棵')
