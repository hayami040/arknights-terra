"""散在地上的小东西，一棵一棵贴着地面放：尖柏、果园、采石场切好的方料、墓园的白石碑。都是地上的点缀，不标名字；编号借用小村的，上色时照城的本色来；石料单用 village4 的编号，好把采石场压得比神殿暗"""
import math, random, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from huts import cypress, tree, MAT
MARBLE = {'mar': ('#e4dfcf', .7, 0), 'mar2': ('#cfc6b2', .8, 0), 'crane': ('#5a5248', .8, 0), 'rough': ('#8d8c93', .95, 0)}


def build(api):
    if api.only or api.draft: return
    S = api.S; g = api.ground; r = random.Random(21); m = api.M(); W = lambda x, y: api.world(x, y)
    layer = __import__('numpy').load(api.L['ground']); res, X0, Y0 = (float(layer[k]) for k in ('res', 'X0', 'Y0')); at = lambda k, x, y: float(layer[k][min(max(int((y - Y0) / res), 0), layer[k].shape[0] - 1), min(max(int((x - X0) / res), 0), layer[k].shape[1] - 1)]); FL, GR, RV, WD = (layer[k] for k in ('flower', 'grass', 'riv', 'realm')); layer = dict(flower=FL, grass=GR, riv=RV, realm=WD, hill=layer['mt'])
    P = api.L['people'].values(); cities = [(*q['at'], q['r']) for q in {**api.L['cities'], **api.L['hamlets']}.values()]
    free = lambda x, y, pad=1.: all(math.hypot(x - a, y - b) > c + pad for a, b, c in cities) and at('riv', x, y) < .05 and at('hill', x, y) < .25 and at('realm', x, y) > .35 and all(math.hypot((x - a), (y - b + 2.6) * .9) > 3.4 for a, b in P)
    def cyp(x, y, h=None): h = h or r.uniform(.85, 1.45); X, Y = W(x, y); cypress(m, X, Y, h, h * r.uniform(.15, .19), g(x, y), 'cyp' if r.random() < .75 else 'cyp2')
    for (x0, y0), (x1, y1), n in (((341, 474.5), (351, 471.5), 7), ((366, 452.9), (371, 450.2), 5), ((383, 449.8), (389.5, 452.6), 5), ((363.5, 496.6), (372, 494.6), 6), ((434.5, 502.7), (440, 503.2), 4), ((447.5, 503.4), (452, 502.8), 3)):          # 路边、田边短短的几排尖柏，疏密不匀
        for i in range(n): t = (i + r.uniform(-.38, .38)) / max(n - 1, 1); x, y = x0 + (x1 - x0) * t + r.uniform(-.4, .4), y0 + (y1 - y0) * t + r.uniform(-.4, .4); free(x, y, .3) and r.random() < .85 and cyp(x, y)
    for _ in range(64):          # 田里三五棵一丛，混几棵圆树
        x, y = r.uniform(332, 462), r.uniform(430, 503)
        if free(x, y, 2):
            for _ in range(r.randint(2, 6)):
                a, b = x + r.gauss(0, .8), y + r.gauss(0, .6)
                if free(a, b, 1): cyp(a, b) if r.random() < .6 else tree(m, r, *W(a, b), r.uniform(.28, .46), g(a, b) - .05)
    for i in range(6):          # 苹果园：跟着城走，在城的东北角外，山影刚好擦到（ME-1 工作与时日/END）
        for j in range(4): x, y = 411.6 + i * 1.05 + j * .25 + r.uniform(-.12, .12), 462.0 + j * 1.05 - i * .12 + r.uniform(-.12, .12); at('riv', x, y) < .05 and tree(m, r, *W(x, y), r.uniform(.34, .42), g(x, y) - .05, 'leaf', 5)
    x, y = 361.6, 458.4; X, Y = W(x, y); z = g(x, y); m.box('mar', X, Y, z - .3, .30, .14, 1.35); m.box('mar2', X, Y, z - .3, .62, .5, .42)          # 墓园
    for a, b in ((-.9, -.5), (-.4, -.9), (.5, -.8), (1.0, -.3)): m.box('mar2', X + a, Y + b, g(x + a, y - b) - .2, .24, .12, .55)
    cyp(x - 1.0, y - .7, 1.7); cyp(x + .9, y - .8, 1.9)
    qx, qy = 407.6, 451.4          # 采石场：三级切面、几堆方料、一架木吊
    for a, b, w, d, h in ((0.5, -1.7, 6.6, 1.7, 1.55), (-.3, -.5, 5.2, 1.3, 1.0), (.6, .7, 3.7, 1.1, .50)):          # 三级切面，越往坡里越高；上沿是没切过的毛石
        x0 = -w / 2
        while x0 < w / 2: ww = r.uniform(.5, 1.25); q = r.uniform(-.22, .22); X, Y = W(qx + a + x0 + ww / 2, qy + b + q); e = 1 - (2 * abs(x0 + ww / 2) / w) ** 2 * .55; m.box('mar' if r.random() < .7 else 'mar2', X, Y, g(qx + a, qy + b) - .8, ww * .985, d + q, max(.2, h * e * r.uniform(.78, 1.12)) + .8); x0 += ww
    for _ in range(34): t = r.uniform(-1, 1); x, y = qx + .4 + t * 3.9, qy - 2.7 + abs(t) ** 2 * 2.4 + r.uniform(-.5, .4); s = r.uniform(.35, .85); X, Y = W(x, y); m.prism('rough' if r.random() < .7 else 'mar2', [(X + s * r.uniform(.7, 1.1) * math.cos(k * 1.05), Y + s * .8 * r.uniform(.7, 1.1) * math.sin(k * 1.05)) for k in range(6)], g(x, y) - .4, g(x, y) + (1 - t * t) * 1.0 + s * r.uniform(.5, 1.0), r.uniform(.45, .7))
    for _ in range(26): x, y = qx + r.uniform(-3.6, 3.8), qy + r.uniform(1.6, 3.2); s = r.uniform(.32, .60); X, Y = W(x, y); at('mt' if False else 'hill', x, y) < .9 and m.box('mar' if r.random() < .6 else 'mar2', X, Y, g(x, y) - .1, s * 1.3, s * .8, s * .8 + .1, r.choice((0, .05, -.08, 1.57)))
    X, Y = W(qx + 3.4, qy + .4); z = g(qx + 3.4, qy + .4); m.beam('crane', (X, Y, z), (X, Y + .01, z), .14, 2.3); m.beam('crane', (X, Y, z + 2.2), (X - 1.7, Y - .5, z + 2.5), .12, .12); m.beam('crane', (X - .5, Y - .7, z), (X, Y, z + 1.7), .10, .10)
    M = {**MAT, **MARBLE}
    for k, (v, f) in m.d.items(): me = api.bpy.data.meshes.new('点缀' + k); me.from_pydata(v, [], f); me.update(); o = api.bpy.data.objects.new('点缀' + k, me); api.K.link(o); o.pass_index = api.index['village4' if k in MARBLE else 'village']; me.materials.append(api.K.paint('点缀' + k, M[k][0], rough=M[k][1], vary=.03, emit=0))
