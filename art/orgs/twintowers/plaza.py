"""双塔广场的底图：Blender 里搭景，太阳、逆光、天光、灯火分四遍渲，交给 plaza_paint.py 合成傍晚、暮色两张。
对照书 5_020（references/near/dadi-xunlv/pages/5_020.jpg）、references/near/leithanien/Avg_bg_44_g8_towersquare.png。只对照，不取像素。
用法：art/orgs/twintowers/plaza.sh wide|tall|plinth [缩放] [采样] [只渲一块 x0,y0,x1,y1（设计稿像素）]      产物 out/orgs/twintowers/plaza_<哪张>.npz
显卡被别的会话占满时，前面加 DEVICE=cpu 用处理器渲（石座 plinth 6 48 空闲时一分多钟）。
坐标和网页同一套（site/orgs/twintowers/stage.js）：镜头在原点上方 .235，往 +y 看；进 Blender 整体放大 10 倍。塔在 towers.py，石头和造型函数在 kit.py。"""
import json, math, os, pathlib, random, sys, time
import bpy, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); A = sys.argv[sys.argv.index('--') + 1:]
which, zoom, samples = A[0], float(A[1]) if len(A) > 1 else .5, int(A[2]) if len(A) > 2 else 48; CROP = [float(v) for v in A[3].split(',')] if len(A) > 3 else None
CAM = json.loads((ROOT / 'site/orgs/twintowers/camera.json').read_text())[which]
(W, H), (PL, PT, PR, PB), F, SKY, EYE = CAM['base'], CAM['pad'], CAM['f'], CAM['sky'], CAM['h']
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; T0 = time.time()
from kit import *; import kit, towers

def paving(name):
    """石板：正中一条宽路铺小砖，两边是大板；接缝下凹，每块深浅不一"""
    n = N(name); xyz = n.new('ShaderNodeSeparateXYZ'); n.link(n.pos, xyz.inputs[0])
    def brick(w, h, gap, off):
        m = n.new('ShaderNodeMapping'); m.inputs['Location'].default_value = (off, .13, 0); n.link(n.pos, m.inputs[0]); b = n.new('ShaderNodeTexBrick', offset=.5, offset_frequency=2); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = w; b.inputs['Row Height'].default_value = h; b.inputs['Mortar Size'].default_value = gap; b.inputs['Mortar Smooth'].default_value = .5; b.inputs['Bias'].default_value = 0
        for i, v in (('Color1', .15), ('Color2', .95), ('Mortar', .5)): b.inputs[i].default_value = (v, v, v, 1)
        n.link(m.outputs[0], b.inputs['Vector']); return b
    small, large = brick(.30, .15, .0045, .21), brick(.74, .50, .008, .4); inside = n.op('LESS_THAN', n.op('ABSOLUTE', xyz.outputs[0]), 2.62)
    pick = lambda a, b: n.mix(inside, b, a); tone, seam = pick(small.outputs['Color'], large.outputs['Color']), pick(small.outputs['Fac'], large.outputs['Fac'])
    f = n.op('ADD', n.op('ADD', n.op('MULTIPLY', tone, .20), n.op('MULTIPLY', n.noise(.8, 6, .65), .52)), n.op('MULTIPLY', n.noise(9., 5, .7), .30)); k = n.ramp(f, (.30, '#6b574c'), (.50, '#99806f'), (.72, '#bda389')); k = n.mix(1., k, n.ramp(seam, (0, 1.), (1, .52)), 'MULTIPLY')
    wet = n.op('ADD', n.ramp(n.noise(.35, 4), (.40, .24), (.62, .60)), n.op('MULTIPLY', tone, .10)); return n.done(k, wet, n.op('SUBTRACT', n.op('MULTIPLY', n.noise(9., 5, .7), .35), seam), .035)
paving('pave'); stone('wallh', '#8d7c6b', '#c4b19a', '#e6d6bd', None, stain=.40, stain_color='#3b2e27')

def plinths():
    """一座石座，顶面开一道槽，槽里立着六边形的牌，牌镜头看不见、只留影子。渲三遍：没有槽的整座，网页把它中间拉长；有槽的，网页取槽那一小块盖上去；没有牌的，只要石座自己落在地上的影子。
    尺寸是设计稿像素：正面高 24，顶面从 -1.6 深到 30；槽从 13 到 23.5，左右各 21；牌从 16 到 21，尖角落在石座上沿往下 2 像素，和 stage.js 的 body() 一致"""
    stone('body', '#8a7868', '#b7a38e', '#d6c5ae', None, stain=.22, grain=22., stain_color='#4a3a30', pits=.25, edge=0., worn=.5); stone('lid', '#a08d7a', '#cdbba4', '#ead9c0', None, stain=.16, grain=22., stain_color='#4a3a30', pits=.25, edge=0., worn=.6, grime=.7); plain('plate', '#5b5668', rough=.6)
    d = F * EYE / (60 - SKY); s = d / F; at = lambda P: [(x * s, d + y * s, z * s) for x, y, z in P]; w = CAM['wide'] / 2; floor = mesh('pave', [(-6, -.5, 0), (6, -.5, 0), (6, 3.2, 0), (-6, 3.2, 0)], [(0, 1, 2, 3)]); floor.is_shadow_catcher = True
    def round_(o, r): m = o.modifiers.new('b', 'BEVEL'); m.width = r * s * K; m.segments = 3; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o
    ring = lambda x0, x1, y0, y1, z: [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]; side = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; top = [(4, 5, 6, 7)]
    hollow = lambda x0, x1, y0, y1, z0, z1, name, r: round_(mesh(name, at(ring(x0, x1, y0, y1, z0) + ring(x0, x1, y0, y1, z1)), side), r)
    hollow(-w, w, 0, 28.4, 0, 20.4, 'body', .5); round_(mesh('body', at(ring(-w - 1.5, w + 1.5, -1.5, 29.9, 0) + ring(-w - 1.5, w + 1.5, -1.5, 29.9, 2.6)), side + top), .7)
    outer = ring(-w - 1.6, w + 1.6, -1.6, 30, 19.6) + ring(-w - 1.6, w + 1.6, -1.6, 30, 24); solid = round_(mesh('lid', at(outer), side + top), .8)
    cut = round_(mesh('lid', at(outer + ring(-21, 21, 13, 23.5, 24) + ring(-21, 21, 13, 23.5, 11)), side + [(4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 13, 12), (9, 10, 14, 13), (10, 11, 15, 14), (11, 8, 12, 15), (12, 13, 14, 15)]), .55)
    k = (d + 16 * s) / F; tip = EYE - (60 - 24 + 2 - SKY) * k; R = 40; hexa = [(R * math.sin(math.radians(a)) * k, R * (1 - math.cos(math.radians(a))) * k + tip) for a in range(0, 360, 60)]
    def board(P): n = len(P); o = mesh('plate', [(x, d + 16 * s, z) for x, z in P] + [(x, d + 21 * s, z) for x, z in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); o.visible_camera = False; return o
    low = 27 * s; c_ = (low - tip) * math.sqrt(3)                              # 没有槽的那遍，牌的尖角在顶面上方 3 像素处截平：插进石头里的话，那一条是黑的，石座拉宽时会从槽两头露出来
    return solid, cut, board(hexa), board([(c_, low), *hexa[1:], (-c_, low)])

HT, L_, D_ = .262, .0600, .032                                                            # 围墙多高、一间多宽、多厚
def path():
    """围墙的走向：先沿着环走，出了画面右边就往外伸直，横屏再宽也看不到墙头"""
    P = [(.83 * math.sin(t), 1.10 + .73 * math.cos(t)) for t in np.radians(np.linspace(23.4, 97, 260))]; x, y = P[-1]; a = math.atan2(P[-1][1] - P[-2][1], P[-1][0] - P[-2][0])
    for i in range(400): a += (math.radians(-38) - a) * .012 if i < 400 else 0; x += .002 * math.cos(a); y += .002 * math.sin(a); P.append((x, y))
    P = np.array(P); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = int(l[-1] / L_); return np.stack([np.interp(np.arange(n + 1) * L_, l, P[:, i]) for i in (0, 1)], -1)
def frames():
    for s in (-1, 1):
        P = path()
        for i in range(len(P) - 1):
            a, b = P[i] * (s, 1), P[i + 1] * (s, 1)
            if s < 0: a, b = b, a
            u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); yield s, i, i == len(P) - 2, (lambda a, u, v: lambda x, y, z: (a[0] + u[0] * x + v[0] * y, a[1] + u[1] * x + v[1] * y, z))(a, u, v), float(np.linalg.norm(b - a))

def wall():
    J = (.0165, .0072, .0005); stone('wall', '#7d6c5e', '#b09c87', '#d3c1a9', J, stain=.55, stain_color='#30251f', seam=.62); stone('walld', '#4c3e37', '#6b5a4f', '#8a7767', J, stain=.3); stone('recess', '#4a2f28', '#6e463a', '#8d6350', None, stain=.2); stone('cap', '#4e3a32', '#7a5c4c', '#a58269', None, stain=.3, worn=.5); stone('red', '#5a231c', '#8a3a2d', '#ad5a45', None, stain=.3, worn=.3)
    B = Bag()
    def arch(T, w, v0, v1, zs, u1, top, k='wall', n=12):
        """一层墙板，中间挖一个圆拱：两边的墩、拱上的三角、洞壁"""
        c = u1 / 2; B.box(k, 0, c - w, v0, v1, 0, top, T); B.box(k, c + w, u1, v0, v1, 0, top, T); A_ = [(c - w * math.cos(math.pi * i / n), zs + w * 1.12 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for (a, p), (b, q) in zip(A_, A_[1:]): B.add(k, [(a, v0, p), (b, v0, q), (b, v0, top), (a, v0, top), (a, v1, p), (b, v1, q)], [(0, 1, 2, 3), (4, 5, 1, 0)], T)
        return A_
    def pier(T, big):
        """壁柱：两级退进，穿过檐口，顶上小坡顶和针；前面另立一根矮墩，红坡顶，一道飞扶壁撑过来"""
        w = .0068; B.box('wall', -w - .002, w + .002, -.019, 0, 0, .016, T); B.box('wallh', -w - .0026, w + .0026, -.0196, 0, .016, .019, T); B.box('wall', -w, w, -.0165, 0, .019, .196, T); B.box('wallh', -w - .0014, w + .0014, -.018, 0, .150, .1535, T); B.add('wallh', [(-w - .001, -.0175, .196), (w + .001, -.0175, .196), (w + .001, -.011, .207), (-w - .001, -.011, .207), (-w - .001, 0, .196), (w + .001, 0, .196), (w + .001, 0, .207), (-w - .001, 0, .207)], [(0, 1, 2, 3), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7), (0, 4, 5, 1)], T)
        B.box('wall', -w + .0006, w - .0006, -.0115, 0, .207, .268, T); B.box('wallh', -w - .001, w + .001, -.0135, .012, .2665, .2705, T); z = .2705; g = 1.55 if big else 1.
        for q in (-1, 1): B.add('cap', [(-w - .0006, -.013, z), (w + .0006, -.013, z), (w + .0006, .0115, z), (-w - .0006, .0115, z), (0, -.0065, z + .013 * g), (0, .005, z + .013 * g)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)], T); break
        B.lathe('cap', 0, -.0008, [(.0040, z + .004), (.0036, z + .012 * g), (.0052, z + .0135 * g), (.0050, z + .015 * g), (.0024, z + .017 * g), (.0013, z + .026 * g), (.0002, z + .040 * g)], 8, .39, T)
        v = -.049; w = .0050; B.box('wall', -w - .0022, w + .0022, v - .0085, v + .0085, 0, .012, T); B.box('wallh', -w - .0026, w + .0026, v - .009, v + .009, .012, .0145, T); B.box('wall', -w, w, v - .0065, v + .0065, .0145, .150, T); B.box('wallh', -w - .0016, w + .0016, v - .008, v + .008, .146, .1495, T); B.box('wallh', -w - .0012, w + .0012, v - .0075, v + .0075, .092, .0945, T); z = .1495
        B.add('red', [(-w - .0024, v - .009, z), (w + .0024, v - .009, z), (w + .0024, v + .009, z), (-w - .0024, v + .009, z), (0, v - .0086, z + .0125), (0, v + .009, z + .0125)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)], T); B.lathe('cap', 0, v - .005, [(.0022, z + .009), (.0026, z + .0135), (.0008, z + .017), (.0001, z + .025)], 6, 0, T)
        top = [(v - .002, .158), (-.014, .1955)]; low = [(v + .0058 + (-.0165 - v - .0058) * t, .138 + .050 * math.sin(t * math.pi / 2) ** .9) for t in np.linspace(0, 1, 9)]; up = [(top[0][0] + (top[1][0] - top[0][0]) * t, top[0][1] + (top[1][1] - top[0][1]) * t) for t in np.linspace(0, 1, 9)]; q = .0030
        B.loft('wall', [[(-q, a, b), (q, a, b), (q, c, d), (-q, c, d)] for (a, b), (c, d) in zip(low, up)], (True, True), T); B.loft('wallh', [[(-q - .0013, c - .001, d), (q + .0013, c - .001, d), (q + .0013, c, d + .0030), (-q - .0013, c, d + .0030)] for c, d in up], (True, True), T)
    for s, i, last, T, L in frames():
        c = L / 2; zs = .176; F_ = .2225
        for w, v0, v1, k in ((.0190, 0, .0050, 'wall'), (.0160, .0050, .0100, 'wall'), (.0128, .0100, D_, 'walld')): A_ = arch(T, w, v0, v1, zs, L, F_, k); B.tube('wallh', [(c - w, v0 + .0006, .012)] + [(a, v0 + .0006, b) for a, b in A_] + [(c + w, v0 + .0006, .012)], .00115, 5, T=T)
        for q in (-1, 1):
            for z0, z1, p in ((0, .012, .0022), (zs - .0045, zs - .001, .0020)): B.box('wallh', *sorted((c + q * .0195, c + q * .0275)), -p, 0, z0, z1, T)
            B.lathe('wallh', c + q * .0174, .0024, [(.0026, .012), (.0026, .016), (.0015, .018), (.0014, zs - .007), (.0026, zs - .003), (.0028, zs)], 7, 0, T)
        B.tube('wallh', [(c - .0045 * math.cos(t), -.001, zs + .0345 + .0045 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)], .0010, 5, T=T); B.lathe('recess', c, 0, [(.0042, -.0004), (.0042, .0002)], 12, 0, lambda x, y, z: T(x, -z - .0006, zs + .0345 + y))                                                                    # 拱顶上的小圆花
        B.box('wallh', 0, L, -.0048, D_, F_ - .001, F_ + .0030, T); z0, z1 = F_ + .0030, .2435; B.box('recess', 0, L, .0050, D_, z0, z1, T); m = 6; g = L / m                                   # 檐下一排小盲拱
        for j in range(m):
            x = j * g; B.box('wallh', x - .0014, x + .0014, -.0012, .0052, z0, z1, T); r_ = g / 2 - .0014; cc = x + g / 2; Q = [(cc - r_ * math.cos(math.pi * t / 6), z1 - r_ - .0035 + r_ * math.sin(math.pi * t / 6)) for t in range(7)]
            for (a, p), (b, q) in zip(Q, Q[1:]): B.add('wallh', [(a, -.0008, p), (b, -.0008, q), (b, -.0008, z1), (a, -.0008, z1), (a, .0050, p), (b, .0050, q)], [(0, 1, 2, 3), (4, 5, 1, 0)], T)
        for z2, z3, p in ((z1, z1 + .0035, .0055), (z1 + .0035, z1 + .0065, .0095), (.2590, .2625, .0085)): B.box('wallh', 0, L, -p, D_ + p, z2, z3, T)
        B.box('wall', 0, L, -.0030, D_ + .003, z1 + .0065, .2590, T)
        for j in range(9): x = (j + .5) * L / 9; B.box('wallh', x - .0016, x + .0016, -.0052, 0, z1 - .0022, z1 + .001, T)
        B.box('walld', -.006, .006, D_, D_ + .014, 0, .20, T); B.box('wallh', 0, L, -.004, 0, 0, .006, T)
        if L > 0: pier(T, i % 5 == 0)
        if i % 13 == 7 and i < 40: pass
        # 墙根：一道石沿，里面矮绿篱
        for x0, x1 in ((.004, L * .56), (L * .62, L - .002)): B.box('wallh', x0, x1, -.0870, -.0815, 0, .0062, T)
    # 塔前两个墙头：收成粗墩，顶上高一截的小尖塔，再接一道斜下来的矮墙
    for s in (-1, 1):
        x, y = path()[0]; x *= s
        for dx, dy, h, q in ((0, 0, .335, .017), (-s * .012, .070, .312, .013)): B.box('wall', x + dx - q, x + dx + q, y + dy - q, y + dy + q, 0, .268); B.box('wallh', x + dx - q - .003, x + dx + q + .003, y + dy - q - .003, y + dy + q + .003, .262, .272); B.lathe('cap', x + dx, y + dy, [(q * 1.1, .272), (q * .8, .282), (q * .95, .284), (q * .42, .298), (.0004, h + .02)], 8, .39)
    return B.out({'wallh': 40, 'cap': 30})

def green():
    """绿篱、墙根的树、路灯"""
    leaves('leafa', '#23240f', '#4b4a1e', '#8d7a34'); leaves('leafb', '#1c2010', '#38401f', '#6a6a34'); plain('iron', '#1d1918', rough=.5, metal=.6); plain('lamp', '#ffd9a0', 14., base='#d9cdb8', rough=.3); r = np.random.default_rng(6); B = Bag(); fr = list(frames())
    def clump(k, P, size):
        n = len(P); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); e = np.cross(d, r.normal(size=(n, 3))); e /= np.linalg.norm(e, axis=1, keepdims=True); f = np.cross(d, e); q = (size * r.uniform(.6, 1.4, n))[:, None]; V = np.stack([P - e * q, P + f * q * .6, P + e * q, P - f * q * .6], 1).reshape(-1, 3); B.add(k, [tuple(v) for v in V], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
    def tree(x, y, h, w, k):
        n = 2600; t = r.uniform(0, 1, n) ** .8; a = r.uniform(0, 2 * np.pi, n); lob = 1 + .22 * np.sin(a * 3 + t * 9 + x * 50) + .14 * np.sin(a * 5 - t * 14); q = w * np.sin(np.pi * np.clip(t * .86 + .12, 0, 1)) ** .7 * (1 - t * .45) * lob * np.sqrt(r.uniform(.35, 1, n)); clump(k, np.stack([x + q * np.cos(a), y + q * np.sin(a), .004 + h * t], -1), .0021)
    for s, i, last, T, L in fr:
        if i < 34:
            n = 380; P = np.stack([r.uniform(.002, L - .002, n), r.uniform(-.080, -.064, n), r.uniform(0, .0125, n) + .002 * np.sin(np.linspace(0, 40, n))], -1); clump('leafb', np.array([T(*p) for p in P]), .0014)
        if i in (2, 5, 6, 9, 13, 14, 18, 23, 24, 28): x, y, _ = T(L / 2, -.074, 0); tree(x, y, (.052, .064, .044, .072)[(i * 7 + (s > 0)) % 4] * (1.1 if i > 12 else .9), .019 + .004 * (i % 3), 'leafa' if (i + (s > 0)) % 2 else 'leafb')
        if i in (4, 11, 17, 22):
            x, y, _ = T(0, -.108, 0); B.lathe('iron', x, y, [(.0050, 0), (.0042, .008), (.0018, .014), (.0014, .096), (.0024, .099), (.0012, .112)], 8); B.tube('iron', [(x - .015, y, .102), (x - .013, y, .094), (x, y, .097), (x + .013, y, .094), (x + .015, y, .102)], .0010, 6)
            for q in (-.015, .015, 0): z = .107 if q else .116; B.lathe('lamp', x + q, y, [(.0044 * math.sin(t), z - .0044 * math.cos(t)) for t in np.linspace(.2, 3.0, 7)], 10)
    B.out({'lamp': 80, 'iron': 40})

def court():
    """塔前的宽台阶、喷泉、塔间的平台"""
    stone('step', '#6d5e53', '#978373', '#b9a591', (.052, .030, .0006), stain=.4, seam=.7); stone('font', '#7c6c5f', '#b3a08c', '#dccbb2', None, stain=.45, grain=12, worn=.6, rough=.5); plain('water', '#4b3d3f', rough=.06); B = Bag(); n = 8
    for i in range(n): y = 1.560 + i * .022; w = .520 - i * .020; B.box('step', -w, w, y, 2.6, i * .0052, (i + 1) * .0052 - .0010); B.box('wallh', -w - .001, w + .001, y - .0022, y + .012, (i + 1) * .0052 - .0010, (i + 1) * .0052)
    for s in (-1, 1):
        P0, P1 = (s * .560, 1.548), (s * .395, 1.742)                                      # 两边斜着上去的矮墙，头上一只石瓮
        u = np.array(P1) - P0; L = np.linalg.norm(u); u /= L; v = np.array([-u[1], u[0]]); T = lambda a, b, z: (P0[0] + u[0] * a + v[0] * b, P0[1] + u[1] * a + v[1] * b, z)
        B.add('wall', [T(a, b, z) for a, b, z in ((0, -.009, 0), (L, -.009, 0), (L, .009, 0), (0, .009, 0), (0, -.009, .018), (L, -.009, .060), (L, .009, .060), (0, .009, .018))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); B.add('wallh', [T(a, b, z) for a, b, z in ((-.004, -.0125, .018), (L, -.0125, .060), (L, .0125, .060), (-.004, .0125, .018), (-.004, -.0125, .0225), (L, -.0125, .0645), (L, .0125, .0645), (-.004, .0125, .0225))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        x, y = P0; B.box('wall', x - .014, x + .014, y - .014, y + .014, 0, .026); B.box('wallh', x - .017, x + .017, y - .017, y + .017, .026, .030); B.lathe('font', x, y, [(.008, .030), (.005, .034), (.013, .043), (.015, .050), (.011, .053), (.013, .056), (.004, .060), (.001, .066)], 14)
    z = n * .0052
    for s in (-1, 1):                                                                      # 平台边上的栏杆
        for i in range(17): x = s * (.150 + i * .0118); B.lathe('wallh', x, 1.79, [(.0036, z), (.0022, z + .004), (.0040, z + .012), (.0020, z + .024), (.0036, z + .028)], 8)
        B.box('wallh', *sorted((s * .142, s * .345)), 1.784, 1.796, z + .028, z + .0325)
        for i in range(4): x = s * (.142 + i * .066); B.box('wall', x - .0065, x + .0065, 1.783, 1.797, z, z + .036); B.lathe('cap', x, 1.79, [(.0072, z + .036), (.0030, z + .044), (.0002, z + .060)], 8, .39)
    fx, fy = 0, 1.450; B.lathe('font', fx, fy, [(.132, 0), (.132, .0045), (.127, .0060), (.124, .0060), (.124, .0125), (.120, .0145), (.1135, .0145), (.112, .0100), (.02, .0100)], 56); B.lathe('water', fx, fy, [(.1125, .0112), (.02, .0112)], 48, cap=(False, True))
    B.lathe('font', fx, fy, [(.020, .010), (.022, .030), (.036, .042), (.070, .0505), (.094, .0545), (.0965, .0575), (.0940, .0600), (.0900, .0585), (.052, .0560), (.014, .0555), (.0115, .0660), (.0155, .0720), (.0110, .0790), (.0230, .0850), (.0345, .0880), (.0355, .0905), (.0330, .0920), (.0090, .0900), (.0055, .0980), (.0080, .1020), (.0040, .1080), (.0008, .1170)], 48); B.lathe('water', fx, fy, [(.0890, .0590), (.0155, .0590)], 40)
    B.out({'font': 50, 'wallh': 40, 'water': 80})
    C = Bag(); r = random.Random(9)                                                         # 盘底一圈卷草托座，托座之间一片贝壳
    for i in range(10):
        a = i * math.pi / 5 + math.pi / 10; c, s_ = math.cos(a), math.sin(a); J = (lambda c, s_: lambda x, y, z: (fx + c * x - s_ * y, fy + s_ * x + c * y, z))(c, s_)
        for y in (-.0036, 0, .0036):
            C.tube('font', spline([(.036, y, .043), (.052, y, .044), (.063, y, .036), (.060, y, .026), (.066, y, .018), (.082, y, .014)], 30), np.linspace(.0036, .0044, 30), 7, T=J)
            for cx, cz, q, t0 in ((.082, .0215, .0075, -1.57), (.050, .0375, .0055, 1.57)): C.tube('font', spline([(cx + q * m * math.cos(t0 + t), y, cz + q * m * math.sin(t0 + t)) for t, m in zip(np.linspace(0, 8, 16), np.linspace(1, .15, 16))], 34), .0022, 6, T=J)
        a += math.pi / 10; c, s_ = math.cos(a), math.sin(a)
        for j in range(7): t = (j - 3) * .24; C.tube('font', spline([(fx + c * .072 - s_ * .002 * (j - 3), fy + s_ * .072 + c * .002 * (j - 3), .011), (fx + c * .068 - s_ * .030 * math.sin(t) * .55, fy + s_ * .068 + c * .030 * math.sin(t) * .55, .011 + .013 * math.cos(t)), (fx + c * .061 - s_ * .030 * math.sin(t), fy + s_ * .061 + c * .030 * math.sin(t), .011 + .024 * math.cos(t))], 10), np.linspace(.0016, .0030, 10), 6)
    C.out({'font': 60})

def city():
    """墙头上露出来的城：大屋顶宫殿、绿铜尖塔、圆顶、钟楼、洋葱顶，近的有窗有老虎窗，远的只剩轮廓"""
    stone('far', '#6b5a57', '#8f7b72', '#b39d8c', None, stain=.3, bump=0, edge=0); stone('farr', '#4a3d40', '#665357', '#83706c', None, stain=.3, bump=0, edge=0); stone('green', '#4c5a48', '#6f7f62', '#98a37e', None, stain=.35, bump=0, edge=0); plain('farw', '#2c2226'); plain('fars', '#ffc983', 4., base='#b9a48c'); r = random.Random(21); B = Bag()
    def roof(k, x0, x1, y0, y1, z, h, hip): m = (y0 + y1) / 2; B.add(k, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), (x0 + hip, m, z + h), (x1 - hip, m, z + h)], [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4)])
    def windows(x0, x1, y, z0, z1, n, m, w):
        for i in range(n):
            for j in range(m): x = x0 + (i + .5) * (x1 - x0) / n; z = z0 + (j + .25) * (z1 - z0) / m; B.box('fars' if r.random() < .13 else 'farw', x - w / 2, x + w / 2, y - .0015 * abs(y), y + .001, z, z + (z1 - z0) / m * .5)
    def house(x, y, w, z, k): d = w * .5; h = w * r.uniform(.22, .42); B.box('far', x - w / 2, x + w / 2, y, y + d, 0, z); B.box('far', x - w * .52, x + w * .52, y - w * .01, y, z - w * .03, z); roof(k, x - w * .52, x + w * .52, y - w * .02, y + d, z, h, w * r.uniform(.0, .3)); windows(x - w * .46, x + w * .46, y, .15, z - w * .03, max(3, int(w / (.013 * y))), 3, .0042 * y); [B.box('farr', q - w * .02, q + w * .02, y + d * .3, y + d * .5, z + h * .4, z + h * 1.25) for q in (x - w * .3, x + w * .27)]
    def palace(x, y, w, z, k='green'):
        d = w * .32; h = w * .20; B.box('far', x - w / 2, x + w / 2, y, y + d, 0, z); windows(x - w * .47, x + w * .47, y, z * .45, z - w * .02, 17, 2, w * .018); B.box('far', x - w * .51, x + w * .51, y - w * .008, y + d, z - w * .012, z); B.add(k, [(x - w * .5, y, z), (x + w * .5, y, z), (x + w * .5, y + d, z), (x - w * .5, y + d, z), (x - w * .45, y + d * .3, z + h), (x + w * .45, y + d * .3, z + h), (x + w * .45, y + d * .7, z + h), (x - w * .45, y + d * .7, z + h)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        for i in range(9): q = x - w * .42 + i * w * .105; s = w * (.030 if i % 4 else .046); B.box('far', q - s / 2, q + s / 2, y - .002, y + d * .25, z, z + s * 1.3); roof('far', q - s * .62, q + s * .62, y - .004, y + d * .3, z + s * 1.3, s * .9, s * .6); B.box('farw', q - s * .22, q + s * .22, y - .004, y, z + s * .25, z + s * 1.05); B.lathe('far', q, y, [(s * .10, z + s * 2.1), (0.0002, z + s * 3.0)], 5)
        for i in range(24): q = x - w * .45 + i * w * .9 / 23; B.lathe('farr', q, y + d * .3, [(w * .0022, z + h), (.0001, z + h + w * .022)], 4)
        for q in (x - w * .47, x + w * .47): B.lathe(k, q, y + d * .4, [(w * .030, z), (w * .030, z + h * .7), (w * .036, z + h * .72), (w * .018, z + h * 1.2), (.0003, z + h * 2.1)], 8)
    def needle(x, y, w, z, h, k='green'):
        B.box('far', x - w, x + w, y - w, y + w, 0, z); windows(x - w * .8, x + w * .8, y - w, z * .62, z * .95, 2, 2, w * .3)
        for a in (-1, 1): B.lathe('far', x + a * w * .92, y - w * .92, [(w * .16, z * .8), (w * .16, z), (w * .20, z * 1.005), (.0003, z + w * 1.5)], 6)
        B.lathe(k, x, y, [(w * 1.02, z), (w * .80, z + h * .10), (w * .56, z + h * .34), (w * .34, z + h * .62), (w * .10, z + h * .93), (w * .16, z + h * .94), (.0003, z + h)], 8, .39)
        for i in range(10):
            for a in range(8): q = w * (.95 - i * .085); t = a * math.pi / 4 + .39; B.box(k, x + q * math.cos(t) - w * .035, x + q * math.cos(t) + w * .035, y + q * math.sin(t) - w * .035, y + q * math.sin(t) + w * .035, z + h * (.03 + i * .088), z + h * (.045 + i * .088))
    def dome(x, y, w, z, k='far', tall=1.15):
        B.box('far', x - w * 1.25, x + w * 1.25, y - w * .3, y + w, 0, z * .86); B.lathe('far', x, y, [(w * 1.02, z * .8), (w * 1.02, z), (w * 1.10, z * 1.006), (w * 1.10, z * 1.02)], 24)
        for i in range(24): a = i * math.pi / 12; B.box('farw' if i % 2 else 'far', x + w * 1.03 * math.cos(a) - w * .05, x + w * 1.03 * math.cos(a) + w * .05, y + w * 1.03 * math.sin(a) - w * .02, y + w * 1.03 * math.sin(a) + w * .02, z * .86, z * .98)
        T_ = np.linspace(.02, 1.42, 12); B.lathe(k, x, y, [(w * math.cos(a), z * 1.02 + w * tall * math.sin(a)) for a in T_], 24)
        for i in range(12): a = i * math.pi / 6 + .1; B.tube('far', [(x + w * 1.01 * math.cos(t) * math.cos(a), y + w * 1.01 * math.cos(t) * math.sin(a), z * 1.02 + w * tall * 1.01 * math.sin(t)) for t in T_], w * .020, 5)
        q = z * 1.02 + w * tall; B.lathe('far', x, y, [(w * .17, q - w * .02), (w * .17, q + w * .26), (w * .21, q + w * .28), (w * .19, q + w * .33), (w * .07, q + w * .55), (w * .02, q + w * .7), (.0003, q + w * .95)], 12)
    def onion(x, y, w, z):
        B.box('far', x - w, x + w, y - w, y + w, 0, z); windows(x - w * .8, x + w * .8, y - w, z * .55, z * .97, 2, 3, w * .34); B.lathe('far', x, y, [(w * 1.25, z), (w * 1.25, z + w * .16), (w * .92, z + w * .2), (w * .90, z + w * 1.0), (w * 1.15, z + w * 1.05), (w * 1.15, z + w * 1.15)], 8, .39); q = z + w * 1.15; B.lathe('farr', x, y, [(w * f, q + w * g) for f, g in ((.72, 0), (1.02, .25), (1.10, .55), (.95, .9), (.58, 1.2), (.34, 1.45), (.36, 1.55), (.50, 1.7), (.46, 1.9), (.20, 2.15), (.08, 2.6), (.002, 3.6))], 14)
    def clock(x, y, w, z):
        B.box('far', x - w, x + w, y - w, y + w, 0, z); B.box('far', x - w * 1.12, x + w * 1.12, y - w * 1.12, y + w, z - w * .12, z); Q = lambda a, b, c: (x + a, y - w * 1.01 - c, z - w * .9 + b); B.lathe('fars', 0, 0, [(w * .55, 0), (w * .55, .001)], 24, 0, Q); B.tube('farr', [(w * .60 * math.cos(t), w * .60 * math.sin(t), .001) for t in np.linspace(0, 6.284, 25)], w * .07, 6, T=Q); [B.tube('farw', [(0, 0, .003), (l * math.sin(t), l * math.cos(t), .003)], w * .035, 4, T=Q) for t, l in ((2.6, w * .30), (5.5, w * .44))]; [B.tube('farw', [(w * .42 * math.cos(t), w * .42 * math.sin(t), .002), (w * .50 * math.cos(t), w * .50 * math.sin(t), .002)], w * .025, 4, T=Q) for t in np.arange(12) * math.pi / 6]; windows(x - w * .7, x + w * .7, y - w, z * .5, z - w * 1.8, 2, 3, w * .3)
        for a in (-1, 1): B.lathe('farr', x + a * w * .95, y - w * .95, [(w * .22, z), (w * .22, z + w * .5), (w * .28, z + w * .52), (.0003, z + w * 1.5)], 6)
        B.lathe('farr', x, y, [(w * 1.30, z), (w * 1.05, z + w * .3), (w * .66, z + w * 1.1), (w * .48, z + w * 1.7), (w * .55, z + w * 1.75), (w * .55, z + w * 2.05), (w * .36, z + w * 2.2), (w * .12, z + w * 3.2), (.0003, z + w * 4.4)], 4, math.pi / 4)
    e = lambda px, y: EYE + px / F * y                                                         # 露出天际线上面多少像素，换成高度
    X = lambda px, y: px / F * y
    for px, y, w, k in ((-560, 2.5, .34, 'far'), (-330, 3.0, .62, 'green'), (395, 2.9, .66, 'farr'), (820, 2.7, .5, 'green'), (-860, 3.0, .6, 'farr')): palace(X(px, y), y, w, e(26, y), k)
    needle(X(-262, 2.75), 2.75, .034, e(48, 2.75), .30); needle(X(690, 3.3), 3.3, .034, e(40, 3.3), .30, 'farr'); needle(X(-690, 3.5), 3.5, .032, e(16, 3.5), .20); needle(X(1010, 3.4), 3.4, .04, e(42, 3.4), .32)
    dome(X(-212, 3.3), 3.3, .115, e(28, 3.3)); dome(X(318, 3.7), 3.7, .10, e(26, 3.7), 'green'); dome(X(-770, 3.2), 3.2, .13, e(30, 3.2)); dome(X(900, 3.8), 3.8, .13, e(26, 3.8)); dome(X(2, 5.6), 5.6, .15, e(16, 5.6)); onion(X(560, 2.7), 2.7, .046, e(46, 2.7)); onion(X(-910, 2.8), 2.8, .05, e(46, 2.8)); clock(X(-435, 2.6), 2.6, .040, e(52, 2.6)); clock(X(470, 3.4), 3.4, .042, e(40, 3.4)); clock(X(1080, 2.8), 2.8, .05, e(46, 2.8))
    for px, y in ((-24, 5.0), (30, 5.2)): needle(X(px, y), y, .03, e(12, y), .24, 'far')
    for i in range(620):
        y = r.uniform(2.35, 7.5); x = r.uniform(-1, 1) * y * 1.4; w = y * r.uniform(.022, .060)
        if abs(x / y) > .062 or y > 4.6: house(x, y, w, e(r.uniform(2, 20 if y < 4 else 13), y), r.choice(('farr', 'farr', 'farr', 'green', 'red')))
    for i in range(70):
        y = r.uniform(3.4, 7.5); x = r.uniform(-1, 1) * y * 1.35; w = y * r.uniform(.0030, .0060); h = e(r.uniform(18, 34), y); B.lathe('far', x, y, [(w, 0), (w, h), (w * 1.3, h * 1.005), (w * 1.3, h + w), (w * .6, h + w * 3), (.0003, h + y * r.uniform(.022, .05))], r.choice((4, 6, 8)), .4)
    for px, y, h, w in ((-1000, 7.0, 150, .055), (610, 7.4, 118, .05), (-122, 7.4, 96, .045)):                                      # 远处贵族的高塔
        x = X(px, y); B.lathe('far', x, y, [(w * 1.3, 0), (w, e(h * .3, y)), (w * .9, e(h * .7, y)), (w * 1.15, e(h * .72, y)), (w * .8, e(h * .78, y)), (w * .3, e(h * .84, y)), (.001, e(h, y))], 8)
        for a in range(6): B.lathe('far', x + w * math.cos(a), y + w * math.sin(a), [(w * .16, 0), (w * .16, e(h * .74, y)), (.001, e(h * .88, y))], 5)
    B.out({'far': 32})

NEAR, TOWN = [], []
if which == 'plinth': SOLID, CUT, PLATE, RAISED = plinths()
else:
    P_ = path(); n_ = np.gradient(P_, axis=0); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); R_ = P_ + np.stack([-n_[:, 1], n_[:, 0]], -1) * (D_ + .012); R_ = [tuple(p) for p in R_ if p[1] < 1.76]      # 石板只铺到墙外脚：墙洞里看出去是亮的雾，不是另一片暗地
    edge = [(6, -.5), (6, R_[-1][1]), *R_[::-1], (.52, 1.80), (.52, 2.45)]; loop = edge + [(-x, y) for x, y in reversed(edge)]; mesh('pave', [(x, y, 0) for x, y in loop], [tuple(range(len(loop)))]); wall(); green(); court(); towers.palette(); TW = .25; a, b = (-.305, 2.03), (.305, 2.03); towers.white(a, TW, towers.SQUARE); towers.black(b, TW, towers.SQUARE); towers.bridge(a, b, TW, towers.SQUARE); NEAR = list(S.objects); city(); TOWN = [o for o in S.objects if o not in NEAR]
print('搭好', round(time.time() - T0, 1), '秒', sum(len(o.data.polygons) for o in S.objects if o.type == 'MESH'), '面')

# ---------- 光：右后方很低的太阳；暖的天在塔后，凉的天在头顶 ----------
SUNS = {}
for name, deg, up_, hot in (('sun', 104, 20, '#ffcb90'), ('rim', 52, 11, '#ffb878')):             # 右边照过来的太阳；右后方更低的一道，只取它勾的边
    az, el = math.radians(deg), math.radians(up_); sun = bpy.data.lights.new(name, 'SUN'); sun.energy = 9.; sun.angle = .014; sun.color = rgb(hot)[:3]; so = bpy.data.objects.new(name, sun); S.collection.objects.link(so); so.rotation_euler = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler(); SUNS[name] = sun
wd = S.world = bpy.data.worlds.new('w'); wd.use_nodes = True; t = wd.node_tree; bg = t.nodes['Background']; g = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Generated'], sp.inputs[0])
rp = t.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e.new(.5); e.new(.6)
for q, (p, c) in zip(e, ((0, '#5a4a50'), (.50, '#f0b890'), (.62, '#b98c98'), (1, '#6d6690'))): q.position = p; q.color = rgb(c)
mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1; t.links.new(sp.outputs[2], mr.inputs['Value']); t.links.new(mr.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], bg.inputs[0])
GLOW = [(m.node_tree.nodes['Principled BSDF'], m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value) for m in M.values() if m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value > 0]

# ---------- 镜头、出图 ----------
fw, fh = W + PL + PR, H + PT + PB; big = max(fw, fh); c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam; cam.location = (0, 0, EYE * K); cam.rotation_euler = (math.pi / 2, 0, 0)
c.sensor_fit = 'HORIZONTAL' if fw >= fh else 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = F / big * 36; c.shift_y = -(fh / 2 - PT - SKY) / big; c.shift_x = (PR - PL) / 2 / big; c.clip_start = .05; c.clip_end = 500
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(fw * zoom), round(fh * zoom); q.resolution_percentage = 100; q.film_transparent = True; q.use_persistent_data = True; y = S.cycles; y.samples = samples; y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.max_bounces = 5; y.diffuse_bounces = 3; y.glossy_bounces = 2; y.sample_clamp_indirect = 5; y.caustics_reflective = y.caustics_refractive = False
if CROP: q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x = (CROP[0] + PL) / fw, (CROP[2] + PL) / fw; q.border_max_y, q.border_min_y = 1 - (CROP[1] + PT) / fh, 1 - (CROP[3] + PT) / fh
try:                                                                          # 显卡被别的会话占满时，前面加 DEVICE=cpu，用处理器渲
    if os.environ.get('DEVICE') == 'cpu': raise RuntimeError('照吩咐')
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', True) for d_ in p.devices]; y.device = 'GPU'
except Exception as e_: print('用处理器渲', e_)
V = S.view_layers[0]; out = ROOT / f'out/orgs/twintowers/plaza_{which}{"_crop" if CROP else ""}'; im = q.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'
import OpenImageIO as oiio
def read(f_):
    f = oiio.ImageInput.open(f_); D = {}; k_ = 0
    while f.seek_subimage(k_, 0):
        s = f.spec(); a = f.read_image(k_, 0, 0, s.nchannels, 'float')
        for i, nme in enumerate(s.channelnames): D[nme if '.' in nme else f'{s.getattribute("name")}.{nme}'] = a[..., i]
        k_ += 1
    f.close(); return D
def pick(D, key, ch): return np.stack([next(v for n_, v in D.items() if key in n_ and n_.endswith('.' + c_)) for c_ in ch], -1).astype(np.float32)
save = {}
def shoot(tag, parts):
    """一层的几遍光各渲一遍；第一遍顺带出远近、朝向、编号"""
    for turn_, part in enumerate(parts):
        for n_, s_ in SUNS.items(): s_.energy = 9. if n_ == part else 0.
        bg.inputs[1].default_value = 1. if part == 'sky' else 0.
        for b_, v_ in GLOW: b_.inputs['Emission Strength'].default_value = v_ if part == 'lamp' else 0.
        first = turn_ == 0; V.use_pass_z = V.use_pass_normal = V.use_pass_object_index = V.use_pass_diffuse_color = first; q.filepath = f'{out}_{tag}{part}.exr'; t1 = time.time(); bpy.ops.render.render(write_still=True); D = read(q.filepath); save[tag + 'g_' + part] = pick(D, 'Combined', 'RGB'); save.update({tag + 'a_' + part: next(v for n_, v in D.items() if 'Combined' in n_ and n_.endswith('.A')).astype(np.float32)} if tag == 'c_' else {}); print('渲好', tag, part, round(time.time() - t1), '秒')
        if first: one = lambda key: next(v for n_, v in D.items() if key in n_).astype(np.float32); save.update({tag + 'depth': one('Depth') / K, tag + 'normal': pick(D, 'Normal', 'XYZ'), tag + 'albedo': pick(D, 'Diffuse Color', 'RGB') if any('Diffuse Color' in n_ for n_ in D) else pick(D, 'DiffCol', 'RGB'), tag + 'index': one('Index'), tag + 'alpha': next(v for n_, v in D.items() if 'Combined' in n_ and n_.endswith('.A')).astype(np.float32)})
        pathlib.Path(q.filepath).unlink()
# 近处和城分两层渲：城要另外加雾，分开了边缘才是干净的
for o in TOWN: o.hide_render = True
if os.environ.get('LAYER') == 'town': save.update({k_: v_ for k_, v_ in np.load(str(out) + '.npz').items() if k_ not in ('names', 'zoom', 'crop')})          # 只重渲城那一层，近处用上回的
elif which == 'plinth':
    for tag, off, parts in (('', [CUT, PLATE], ('sun', 'rim', 'sky')), ('s_', [SOLID, RAISED], ('sun', 'rim', 'sky')), ('c_', [CUT, PLATE, RAISED], ('sun', 'rim'))):
        for o in (SOLID, CUT, PLATE, RAISED): o.hide_render = o in off
        shoot(tag, parts)
else: shoot('', ('sun', 'rim', 'sky', 'lamp'))
if TOWN:
    for o in S.objects:
        if o.type == 'MESH': o.hide_render = o in NEAR
    y.samples = max(8, samples // 2); shoot('t_', ('sun', 'rim', 'sky', 'lamp'))
for k_ in ('normal', 'albedo', 't_normal', 't_albedo', 't_index'): save.pop(k_, None) if which != 'plinth' else None
np.savez(str(out) + '.npz', names=np.array([f'{v}:{k__}' for k__, v in IDX.items()]), zoom=zoom, crop=np.array(CROP or [-PL, -PT, W + PR, H + PB]), **save); print('出图', out, save['depth'].shape[::-1], '共', round(time.time() - T0), '秒')
