"""荒原上的东西：源石晶簇（塔尔干主矿脉带上成林）、精炼炉、矿渣堆、矮棚、铁塔、瓶树。位置都是地图坐标；头像、线、公路两边留空。"""
import random, props
# 晶簇 (种子, x, y, 簇的半径, 最长一根, 几根大的, 往哪边倒)。东边那处最大，尖不超过大铁屯桶高的一半
CLUSTERS = [(5, 973, 492.5, 5.6, 17.0, 5, 2.75), (6, 979, 495, 4.6, 13.0, 5, .35), (9, 966, 496, 3.6, 10.0, 4, 3.3), (4, 986.5, 497.5, 3.4, 9.0, 4, .5), (8, 960, 492, 2.6, 7.0, 3, 2.6), (13, 874.5, 451.5, 4.6, 12.0, 5, 2.5), (17, 881, 456, 2.8, 7.4, 4, .5), (14, 868.5, 449, 2.4, 5.6, 3, 2.9), (21, 946, 512, 2.2, 5.6, 3, 2.3), (23, 1000, 503, 2.4, 6.0, 3, .8), (25, 953, 487.5, 1.8, 4.6, 3, 2.9), (27, 938.5, 514.5, 1.5, 3.6, 3, .6), (29, 994, 489, 2.4, 6.0, 4, 2.4), (31, 803, 471, 1.9, 4.2, 3, 2.7), (33, 879, 479, 1.7, 3.8, 3, 1.9), (35, 797, 484, 2.2, 5.0, 3, 2.9), (37, 1006, 512, 2.0, 4.6, 3, 2.2)]
FOREST = [(3, 851.5, 450.5, 5.2, 3.2, 6.6, 10), (11, 976, 499.5, 9.5, 2.2, 5.5, 9)]
ICE = [(51, 957.5, 546, 1.5, 4.6, 2, 2.4), (53, 968.5, 551.5, 1.7, 5.4, 3, .6), (55, 976.5, 546.5, 1.4, 4.2, 2, 2.0), (57, 950.5, 551.5, 1.1, 2.8, 2, .5), (59, 981, 541, 1.5, 4.0, 3, 2.6)]          # 南境的透明结晶
FURNACE = [(966, 505, 1.), (969.5, 506, 1.1), (973.5, 506.4, .9), (978, 505.8, 1.05), (958.5, 500, .8), (990, 503.5, .9), (869, 456.8, .85), (872.5, 458.2, .95), (877, 459.5, .8), (951, 515, .7)]
SLAG = [(824.5, 556, 1.9, 1.4), (822, 559.5, 1.4, .9), (842.5, 566.5, 1.7, 1.2), (921, 569.5, 1.5, 1.1), (963.5, 505.5, 1.9, 1.5), (985.5, 505.5, 1.7, 1.2), (866, 454.5, 1.4, 1.1), (882, 460.8, 1.3, .9), (946, 517.5, 1.3, .8), (838, 523, 1.9, 1.3), (834, 526, 1.4, .8), (900.5, 541.5, 1.3, 1.0), (929, 549.5, 1.9, 1.3), (933, 551.5, 1.4, .9), (809, 499.5, 1.5, 1.0)]
SHEDS = [(941, 552.5, 6, .12), (972, 524, 6, -.10), (853, 549, 5, .2), (846, 572, 5, -.12), (824, 511.5, 5, -.08), (990, 526, 4, .1), (944, 575, 4, .08), (803, 460.5, 3, .1)]
PYLON = [(953, 534), (964.5, 536.5), (976.5, 536), (829, 531), (841, 540.5), (853, 553), (799, 504), (999, 530)]
TREES = 64


def mesh(api, m, MAT, code):
    """props 里 +Y 朝北、坐标写成 (x, -y)；这里换到场景坐标"""
    for k, (v, f) in m.d.items(): me = api.bpy.data.meshes.new(code + k); cx, cy = api.world(0, 0); me.from_pydata([(x + cx, y + cy, z) for x, y, z in v], [], f); me.update(); o = api.bpy.data.objects.new(code + k, me); api.K.link(o); o.pass_index = api.index[code]; me.materials.append(api.K.paint(code + k, MAT[k][0], rough=MAT[k][1], vary=.04, emit=MAT[k][2]))


def build(api):
    if api.only and api.only not in ('jing', 'bing', 'works', 'trees'): return
    H = api.L['hamlets']; gz = lambda x, y: api.ground(x, -y); s = min(1, api.S * 1.1); r = random.Random(7)
    if 'jing' in H:
        m = api.M(); [props.cluster(m, a, x, -y, gz(x, -y), R, big, n, lean, gz) for a, x, y, R, big, n, lean in CLUSTERS]; [props.forest(m, a, x, -y, rx, ry, big, n, gz) for a, x, y, rx, ry, big, n in FOREST]; mesh(api, m, props.JING, 'jing')
    if 'bing' in H: m = api.M(); [props.cluster(m, a, x, -y, gz(x, -y), R, big, n, lean, gz) for a, x, y, R, big, n, lean in ICE]; mesh(api, m, props.BING, 'bing')
    if 'works' in H:
        m = api.M(); [props.furnace(m, r, x, -y, gz(x, -y), q * 1.15) for x, y, q in FURNACE]; [props.slag(m, r, x, -y, gz(x, -y), R, h, 'slag' if i % 3 else 'slag2') for i, (x, y, R, h) in enumerate(SLAG)]; [props.sheds(m, r, x, -y, gz, n, a) for x, y, n, a in SHEDS]; [props.pylon(m, x, -y, gz(x, -y)) for x, y in PYLON]; mesh(api, m, props.WORKS, 'works')
    if 'trees' in H:
        import numpy as np
        W = np.load(api.L['ground']); res, X0, Y0 = (float(W[k]) for k in ('res', 'X0', 'Y0')); at = lambda k, x, y: float(W[k][min(max(int((y - Y0) / res), 0), W[k].shape[0] - 1), min(max(int((x - X0) / res), 0), W[k].shape[1] - 1)]); m = api.M(); fp = api.L['foot']; P = []; bad = [(833, 562, 10), (929, 574, 8)] + [(x, y, R + 1.5) for _, x, y, R, *_ in CLUSTERS] + [(x, y, 2.5) for x, y, *_ in FURNACE + SLAG] + [(x, y, 6) for x, y, *_ in SHEDS] + [(x, y, 6.5) for x, y in api.L['people'].values()] + [(*q['at'], q['r'] * 1.12) for q in {**api.L['cities'], **H}.values() if not q.get('hook')]; groves = [(r.uniform(790, 1005), r.uniform(425, 580)) for _ in range(34)]
        for _ in range(6000):
            gx, gy = r.choice(groves); x, y = r.gauss(gx, 5.5), r.gauss(gy, 3.6)
            if not (fp[0] < x < fp[2] and fp[1] + 25 < y < fp[3]): continue
            if (x > 955 and y > 560) or any(math_h(x - a, y - b) < c for a, b, c in bad) or any(math_h(x - a, y - b) < 1.6 for a, b in P) or at('d', x, y) < 2.5 or at('mt', x, y) > .2 or max(at(k, x, y) for k in ('pool', 'lip', 'pan', 'rift', 'road', 'pale', 'riv')) > .1 or at('rut', x, y) > .35: continue
            P.append((x, y)); props.tree(m, r, x, -y, gz(x, -y), r.uniform(.62, 1.05))
            if len(P) >= TREES: break
        mesh(api, m, props.TREE, 'trees'); print('瓶树', len(P))


def math_h(a, b): return (a * a + b * b) ** .5
