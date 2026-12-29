"""尚蜀：一座瘦高石峰，顶上一座亭子，腰上挂着层层楼阁；左边矮峰拉索道，右边山脚有码头。
所有零件按材质攒成几个大网格（见 Pile），物体总数很少。原点是城中心的地面。"""
import math, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PEAK = (-1.0, 6.5)            # 主峰的轴
LOW = (-18.2, 1.2)            # 左边的矮峰，索道站在它顶上
rad = math.radians

class Pile:
    """按材质攒面，最后一种材质出一个网格"""
    def __init__(s): s.d = {}
    def add(s, m, vs, fs, M=None):
        v, f = s.d.setdefault(m, ([], [])); k = len(v)
        v += [tuple(M @ Vector(p)) if M else tuple(p) for p in vs]; f += [tuple(k + i for i in q) for q in fs]
    def box(s, m, c, size, M=None, top=(1, 1)):
        """c 是底面中心；top 是顶面相对底面的收分"""
        x, y, z = c; w, d, h = size[0] / 2, size[1] / 2, size[2]; a, b = w * top[0], d * top[1]
        s.add(m, [(x - w, y - d, z), (x + w, y - d, z), (x + w, y + d, z), (x - w, y + d, z), (x - a, y - b, z + h), (x + a, y - b, z + h), (x + a, y + b, z + h), (x - a, y + b, z + h)],
              [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], M)
    def bar(s, m, a, b, t, u=None):
        """两点之间的方杆"""
        a, b = Vector(a), Vector(b); d = b - a; L = d.length
        if L < 1e-4: return
        s.box(m, (0, 0, 0), (t, u or t, L), Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())

def place(x, y, z, yaw=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, 'Z')

# ---------- 材质 ----------
def snowy(K, name, colours, lo, hi, patch=.5, grain=.8, streak=(1, 1, .3), rough=.85, bump=0):
    """朝上的面积雪：lo 到 hi 是法线朝上多少开始积，patch 是雪边缘碎的程度"""
    m, nt, b, _ = K._nodes(name); N, ln = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = streak; ln(tc.outputs['Object'], mp.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = grain; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .62; ln(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .36, .64; e[0].color, e[1].color = (*K.lin(colours[0]), 1), (*K.lin(colours[1]), 1); ln(n.outputs[0], r.inputs[0])
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = .9; n2.inputs['Detail'].default_value = 4; ln(tc.outputs['Object'], n2.inputs['Vector'])
    g = N('ShaderNodeNewGeometry'); sx = N('ShaderNodeSeparateXYZ'); ln(g.outputs['True Normal'], sx.inputs[0])
    a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; ln(n2.outputs[0], a.inputs[0]); a.inputs[1].default_value = patch; ln(sx.outputs[2], a.inputs[2])
    mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = lo + patch / 2; mr.inputs['From Max'].default_value = hi + patch / 2; ln(a.outputs[0], mr.inputs[0])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; ln(mr.outputs[0], mx.inputs[0]); ln(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*K.lin('#e3e9ef'), 1); ln(mx.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2
    if bump:
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .5; ln(n.outputs[0], bp.inputs['Height']); ln(bp.outputs[0], b.inputs['Normal'])
    return m

def mats(K):
    return {'rock': snowy(K, '尚蜀石', ('#565759', '#a3917a'), .45, .74, .55, .45, (1, 1, .22), bump=.8),
            'conc': snowy(K, '尚蜀混凝土', ('#66655f', '#86827a'), .8, .95, .3, .5),
            'dark': K.paint('尚蜀深色构件', '#33302f', .7, .12, 1),
            'wood': K.paint('尚蜀木柱', '#5a4030', .75, .15, 1),
            'wall': K.paint('尚蜀木墙', '#cb9a63', .8, .14, .8),
            'win': K.paint('尚蜀窗', '#1e2329', .3, .1, 1),
            'tile': K.paint('尚蜀瓦', '#3a4450', .7, .2, .6),
            'ridge': K.paint('尚蜀屋脊', '#2b333d', .7, .1, 1),
            'plank': snowy(K, '尚蜀栈板', ('#6d5a48', '#86705a'), .5, .9, .5, 1.2),
            'steel': K.paint('尚蜀钢', '#3d444c', .5, .1, 1, metal=.2),
            'cabin': K.paint('尚蜀轿厢', '#e0d6be', .5, .06, 1, emit=.28), 'sail': K.paint('尚蜀帆', '#d2bf98', .8, .1, 1),
            'pine': snowy(K, '尚蜀松', ('#1f2c28', '#3a4a3c'), .86, 1.0, .7, 1.4, (1, 1, 1)),
            'snow': K.paint('尚蜀雪', '#dfe5ea', .85, .12, .5),
            'water': K.paint('尚蜀水', '#23525e', .35, .15, .3, spec=.35),
            'red': K.paint('尚蜀灯笼', '#d3281b', .6, .08, 1, emit=.6)}

# ---------- 石头 ----------
AXES = (-80, -8, 48, 108, 168, 206)      # 棱的方位：左前一整面迎着西南的太阳，右前一整面背光
def rock(P, cx, cy, r, h, seed, taper=.7, cut=(0, 0), z0=-3.5, lean=(0, 0), store=None, jit=9):
    """一根棱角分明的石柱：几圈多边形，棱线对齐，顶上斜切一刀"""
    R = random.Random(seed); an = [rad(a + R.uniform(-jit, jit)) for a in AXES]; n = len(an); rr = [r * R.uniform(.88, 1.12) for _ in an]
    lv = [0, R.uniform(.26, .4), R.uniform(.58, .72), .95, 1]; fa = [1.12, 1 - (1 - taper) * .25, 1 - (1 - taper) * .72, taper, taper * .84]; v = []
    for j, (t, k) in enumerate(zip(lv, fa)):
        for i, a in enumerate(an):
            q = rr[i] * k * (R.uniform(.94, 1.06) if 0 < j < 3 else 1); x, y = q * math.cos(a), q * math.sin(a); z = z0 + (h - z0) * t + (cut[0] * x + cut[1] * y) * (t ** 3)
            v.append((cx + x + lean[0] * t, cy + y + lean[1] * t, z + (R.uniform(-.06, .06) * h if 0 < j < 3 else 0)))
    f = []
    for j in range(4):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n; c, d = b + n, a + n; f += [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
    f.append(tuple(range(4 * n, 5 * n))); P.add('rock', v, f)
    if store is not None: k = len(store[0]); store[0].extend(v); store[1].extend(tuple(k + i for i in q) for q in f)

# ---------- 屋顶和房子 ----------
def roof(P, M, w, d, h, over=.8, up=.7, rid=.55, seg=6, thick=.34, bar=.3):
    """翘角的庑殿顶：厚檐口是黑的，檐边一圈露瓦，上面积雪。w、d 是墙的尺寸，over 出檐，up 翘角，rid 是正脊占面宽的比例"""
    a, b = w / 2 + over, d / 2 + over; pts = []
    for s in range(4):
        for i in range(seg):
            t = i / seg * 2 - 1; pts.append([(t, -1), (1, t), (-t, 1), (-1, -t)][s])
    n = len(pts); rx = w / 2 * rid; v = []
    for k, (t, z) in enumerate(((0, -thick), (0, 0), (.24, .15), (.6, .48), (1, 1))):
        for x, y in pts:
            c = (abs(x) * abs(y)) ** 4; o = 1 + .08 * c * (1 - t); X = x * a * o; Y = y * b * o; v.append((X + (max(-rx, min(rx, X)) - X) * t, Y * (1 - t), z * (h if k > 1 else 1) + up * .62 * c * (1 - t) ** 1.7))
    q = lambda k: [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    P.add('tile', v, q(1), M); P.add('snow', v, q(2) + q(3), M); P.add('ridge', v[:2 * n], q(0), M); P.add('dark', v[:n], [tuple(range(n))], M)
    P.box('ridge', (0, 0, h - .1), (2 * rx + .3, bar, .2 + bar), M)
    for s in (-1, 1):
        P.box('ridge', (s * (rx + .15), 0, h), (bar, bar * 1.1, bar * 2.2), M)
        for e in (-1, 1):                                                       # 四条戗脊
            g = [Vector((s * (rx + (a * (1 + .08 * (1 - t)) - rx) * (1 - t)), e * b * (1 + .08 * (1 - t)) * (1 - t), z * h + up * .62 * (1 - t) ** 1.7 + .06)) for t, z in ((1, 1), (.6, .48), (0, 0))]
            for p, r in zip(g, g[1:]): P.bar('ridge', M @ p, M @ r, bar * .6)

def house(P, x, y, z, w, d, floors=1, yaw=0, fh=1.7, rh=None, over=.8, up=.7, stilt=None, conc=False, post=.3, bay=2.0):
    """一栋楼：厚楼板、柱子、凹进去的窗带、木墙、翘角屋顶。stilt 是柱脚的高度（吊脚楼）"""
    M = place(x, y, z, yaw); n = max(2, round(w / bay)); wall = 'conc' if conc else 'wall'
    for f in range(floors):
        q = f * fh; P.box('conc' if conc or f == 0 else 'wood', (0, 0, q - .2), (w + .7, d + .7, .4), M); P.box('win', (0, 0, q + .2), (w - .5, d - .5, fh - .2), M); P.box(wall, (0, 0, q + .2), (w - .16, d - .16, fh * .42), M); P.box(wall, (0, 0, q + fh * .86), (w - .1, d - .1, fh * .16), M)
        for i in range(n + 1):
            u = (i / n - .5) * (w - post); k = i % n == 0
            for s in (-1, 1): P.box('conc' if k and conc else 'wood', (u, s * (d / 2 - post / 2), q), (post * (1.5 if k and conc else 1), post, fh), M)
        for s in (-1, 1): P.box('wood', (s * (w / 2 - post / 2), 0, q), (post, post, fh), M)
    roof(P, M @ Matrix.Translation((0, 0, floors * fh + .1)), w, d, rh or .3 * d + .5, over, up)
    if stilt is not None:
        m = max(1, n - 1); t = stilt - z; fr = [((i / m - .5) * (w - .4), -(d / 2 - .1)) for i in range(m + 1)]
        for u, v in fr: P.box('conc' if conc else 'wood', (u, v, t), (post * 1.2, post * 1.2, -t), M); P.bar('wood', M @ Vector((u, v, t * .62)), M @ Vector((u, d / 2, -.1)), post * .8)
        for g, e in zip(fr, fr[1:]): P.bar('wood', M @ Vector((*g, t * .8)), M @ Vector((*e, -.2)), post * .6)

def lanterns(P, x, y, z, n=3, r=.24):
    """一串灯笼，从屋檐吊下来"""
    P.bar('dark', (x, y, z), (x, y, z - n * r * 2.5), .05)
    for i in range(n):
        c = z - .2 - i * r * 2.5; v = [(x + r * k * math.cos(a * math.pi / 3), y + r * k * math.sin(a * math.pi / 3), c - r * 2 * t) for t, k in ((0, .5), (.25, 1), (.75, 1), (1, .5)) for a in range(6)]
        P.add('red', v, [(j * 6 + a, j * 6 + (a + 1) % 6, j * 6 + 6 + (a + 1) % 6, j * 6 + 6 + a) for j in range(3) for a in range(6)] + [tuple(range(6)), tuple(range(18, 24))])

def pavilion(P, x, y, z, r=2.15, h=2.3, H=2.6):
    """峰顶的六角亭：石座、六根柱、厚檐、积雪的攒尖顶"""
    v = [(x + q * math.cos(rad(60 * i + 30)), y + q * math.sin(rad(60 * i + 30)), c) for q, c in ((r * 1.2, z - 1.6), (r * 1.3, z + .3)) for i in range(6)]; P.add('conc', v, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]); P.add('snow', v[6:], [tuple(range(6))]); z += .3
    c = [(x + r * math.cos(rad(60 * i + 30)), y + r * math.sin(rad(60 * i + 30))) for i in range(6)]
    for i in range(6):
        P.box('dark', (*c[i], z), (.36, .36, h)); e, f = c[i], c[(i + 1) % 6]
        for q, t in ((h - .2, .36), (.55, .16)):
            if not (q == .55 and i == 4): P.bar('dark', (*e, z + q), (*f, z + q), t)
    m = 24; v = []
    for k, (t, e) in enumerate(((0, -.32), (0, 0), (.30, .17), (.66, .50), (1, 1))):
        for i in range(m):
            a = 2 * math.pi * i / m + rad(30); g = abs((i % 4) / 2 - 1) ** 2.2; q = r * 1.72 * (.866 + .27 * g) * (1 - t) + .1; v.append((x + q * math.cos(a), y + q * math.sin(a), z + h + e * (H if k > 1 else 1) + .75 * g * (1 - t) ** 1.7))
    q = lambda k: [(k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i) for i in range(m)]
    P.add('ridge', v, q(1)); P.add('tile', v, q(2)); P.add('snow', v, q(3)); P.add('ridge', v[:2 * m], q(0) + [tuple(range(m))])
    for i in range(6):
        for k in (1, 2, 3): P.bar('ridge', Vector(v[k * m + i * 4]) + Vector((0, 0, .06)), Vector(v[(k + 1) * m + i * 4]) + Vector((0, 0, .06)), .24)
    P.box('ridge', (x, y, z + h + H - .15), (.55, .55, .5)); P.box('ridge', (x, y, z + h + H + .35), (.32, .32, 1.0), None, (.3, .3))

def pine(P, x, y, z, s=1, dirn=180, seed=0):
    """黄山松：斜着伸出去的干，一层层平的树冠"""
    R = random.Random(seed); d = Vector((math.cos(rad(dirn)), math.sin(rad(dirn)), 0)); p = [Vector((x, y, z - .4)), Vector((x, y, z)) + d * .3 * s + Vector((0, 0, 1.0 * s)), Vector((x, y, z)) + d * .9 * s + Vector((0, 0, 1.7 * s)), Vector((x, y, z)) + d * 1.2 * s + Vector((0, 0, 2.5 * s))]
    for a, b, t in zip(p, p[1:], (.26, .2, .14)): P.bar('wood', a, b, t * s)
    for c, r in ((p[3] + Vector((0, 0, .1)), 1.0), (p[2] + d * .9 * s, 1.05), (p[1] - d * .7 * s + Vector((0, 0, .35 * s)), .75)):
        P.bar('wood', p[1] if r < .8 else p[2], c, .1 * s); n = 7; k = [R.uniform(.75, 1.2) for _ in range(n)]; r *= s
        P.add('pine', [(c.x + q * r * k[i] * math.cos(2 * math.pi * i / n), c.y + q * r * .8 * k[i] * math.sin(2 * math.pi * i / n), c.z + e * s) for q, e in ((.6, -.12), (1, .02), (.62, .3)) for i in range(n)] + [(c.x, c.y, c.z + .42 * s)], [(j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i) for j in (0, 1) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)] + [tuple(range(n))])

def boat(P, x, y, z, L=3.4, w=1.0, yaw=0, cover=True, cabin=False):
    M = place(x, y, z, yaw); st = [(-.5, .35, .55), (-.3, .9, .32), (0, 1, .26), (.3, .85, .34), (.5, .12, .7)]; v = []
    for t, k, h in st: v += [(t * L, -w / 2 * k, h * w), (t * L * .94, -w / 2 * k * .6, -.2), (t * L * .94, w / 2 * k * .6, -.2), (t * L, w / 2 * k, h * w)]
    P.add('wood', v, [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(4) for i in range(3)] + [(0, 1, 2, 3), (16, 17, 18, 19)], M); P.add('plank', [(p[0], p[1] * .86, p[2] - .1) for i, p in enumerate(v) if i % 4 in (0, 3)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], M)
    if cover:
        n = 6; q = [(u * L, -w * .44 * math.cos(math.pi * i / n), .22 * w + w * .62 * math.sin(math.pi * i / n)) for u in (-.24, .16) for i in range(n + 1)]; P.add('tile', q, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)] + [tuple(range(n + 1)), tuple(range(n + 1, 2 * n + 2))], M)
    if cabin: P.box('cabin', (-L * .2, 0, .2), (L * .3, w * .7, 1.0), M); P.box('win', (-L * .2, 0, .72), (L * .31, w * .72, .28), M); P.box('conc', (-L * .2, 0, 1.2), (L * .36, w * .84, .14), M); P.box('dark', (-L * .3, 0, 1.3), (.3, .3, .8), M)

# ---------- 整座城 ----------
def build(K):
    P = Pile(); px, py = PEAK; S = ([], [])
    # 一、主峰：一根高的，几根矮的靠着它，棱都朝一个方向
    rock(P, px + 1.9, py, 4.0, 16.0, 5, .76, (.12, .05), lean=(.5, .2), store=S, jit=3)
    for x, y, r, h, sd, tp, ct in ((-1.9, -.2, 3.8, 9.8, 21, .72, (.75, .1)), (-5.6, .8, 3.1, 7.4, 29, .74, (.6, .1)), (5.6, 1.0, 2.8, 6.0, 22, .7, (-.7, .1)), (1.6, 3.4, 3.8, 9.8, 23, .65, (.1, -.3)), (3.6, -3.0, 2.9, 4.2, 26, .74, (-.2, .5)), (3.0, -1.3, 3.0, 8.4, 30, .78, (-.35, .3))):
        rock(P, px + x, py + y, r, h, sd, tp, ct, store=S)
    # 二、左边矮峰（索道站），右边托着高楼的石头，零星几块
    lx, ly = LOW
    for x, y, r, h, sd, tp, ct in ((0, 0, 3.7, 7.6, 31, .8, (.04, .06)), (3.0, -1.0, 2.4, 3.8, 32, .7, (-.4, .2)), (-2.4, -1.8, 2.6, 3.4, 33, .7, (.5, .4))): rock(P, lx + x, ly + y, r, h, sd, tp, ct)
    for x, y, r, h, sd in ((15.4, .2, 4.1, 2.9, 41), (-17.4, 13.0, 3.6, 9.4, 43), (-20.6, 10.6, 2.6, 5.0, 48), (9.4, 13.6, 3.5, 8.2, 49), (12.6, 11.2, 2.7, 4.8, 44), (-20, -8.5, 2.0, 1.8, 45)): rock(P, x, y, r, h, sd, .72, (.3, .15))
    tree = BVHTree.FromPolygons([Vector(v) for v in S[0]], S[1])
    def face(a, z, c=(px + 2.1, py)):
        """主峰在方位 a、高 z 处的表面半径"""
        d = Vector((math.cos(a), math.sin(a), 0)); h = tree.ray_cast(Vector((c[0], c[1], z)) + d * 14, -d); return (h[0].xy - Vector(c)).length if h[0] else 0
    # 三、地块：三块厚平台，边沿是带扶壁的舱体
    for M, w, d, z in ((place(-1, -4.5, 0), 19, 15, .7), (place(-15, -4, 0, 8), 10, 13, .1), (place(13, -6.5, 0, -7), 9, 12, .25)):
        P.box('dark', (0, 0, -3.4), (w - .6, d - .6, 3), M); P.box('conc', (0, 0, z - .9), (w, d, .9), M)
        for i in range(int(w // 3)): P.box('conc', (-w / 2 + 1.4 + i * (w - 2.8) / max(1, w // 3 - 1), -d / 2 + .1, -3.4), (1.1, .9, 2.6 + z), M, (1, .7))
    # 四、山脚的石台：斜墩子托着一块大平板，右侧是大台阶
    P.box('dark', (px - 3.4, .6, .4), (11.6, 5.6, 1.4))
    for i in range(4): P.box('conc', (px - 8.4 + i * 3.3, -2.3, .4), (1.3, 2.2, 1.5), None, (1, .5))
    P.box('conc', (px - 3.4, .3, 1.6), (13.0, 7.6, .7))
    for i in range(4): P.box('plank', (4.6, -5.6 + i * .85, .5), (3.8, .9, .45 + i * .42))
    for s in (-1, 1): P.add('conc', [(4.6 + s * 2.2 + o, y, z) for o in (-.35, .35) for y, z in ((-6.3, .3), (-6.3, 1.4), (-2.2, 3.1), (-2.2, .3))], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)])
    P.box('conc', (4.6, -.2, .4), (5.0, 4.4, 1.9))
    # 五、挂在山腰的楼。正厅下半截是混凝土块体：大斜撑、深窗洞，上半截才是木楼
    hx = px - 3.8; P.box('conc', (hx, .4, 2.3), (10.6, 4.2, 1.4), None, (1.05, 1.12)); P.box('win', (hx, -1.75, 2.6), (8.2, .5, .7))
    for i in range(5): P.box('conc', (hx - 4.6 + i * 2.3, -1.9, 2.3), (.7, 1.5, 1.5), None, (1, .55))
    house(P, hx, .4, 3.8, 9.4, 3.8, 1, 0, 1.9, 1.9, .9, .6)
    house(P, px - 2.9, 2.9, 6.4, 5.2, 3.2, 1, 6, 2.0, 1.6, .75, .55, 3.0)
    house(P, px + 6.4, 2.6, 4.4, 3.4, 3.0, 1, -12, 2.0, 1.4, .7, .5, 1.6)
    cxh, cyh, zh = px + 7.2, 5.0, 8.2; house(P, cxh, cyh, zh, 3.0, 2.8, 1, -10, 1.8, 1.4, .65, .5)
    for q in (-1.0, 1.0): P.bar('conc', (cxh + .9, cyh + q, zh - .1), (cxh - 3.0, cyh + q * .6, zh - 3.6), .5); P.bar('conc', (cxh + 1.2, cyh + q, zh - .3), (cxh - 3.0, cyh + q, zh - .3), .5)
    # 六、右边的高楼：混凝土筒体，一层层挑出来的楼板，顶上才盖瓦；一座有顶的天桥通到主峰
    M = place(15.2, -.4, 2.0, -8); P.box('conc', (-1.5, .6, -1), (1.9, 3.4, 10.4), M); P.box('conc', (1.9, .8, -1), (1.0, 3.0, 8.2), M)
    for i, (w, d) in enumerate(((5.6, 4.6), (5.0, 4.0), (5.6, 4.6))): P.box('conc', (.2, 0, 1.6 + i * 2.0), (w, d, .5), M); P.box('win', (.3, .1, 2.1 + i * 2.0), (w - 1.5, d - 1.3, 1.5), M); P.box('wall', (.3, .1, 2.1 + i * 2.0), (w - 1.3, d - 1.1, .6), M)
    roof(P, M @ Matrix.Translation((.4, 0, 7.7)), 4.4, 3.4, 1.6, .85, .55); P.box('conc', (-1.5, 1.4, 8.4), (1.7, 1.5, 2.0), M)
    M = place(10.2, 1.6, 3.8, -10); P.box('conc', (0, 0, 0), (6.4, 1.7, .4), M); P.box('win', (0, 0, .4), (6.4, 1.2, .9), M); P.box('conc', (0, 0, 1.2), (6.4, 1.8, .4), M); P.box('conc', (-.4, 0, -5), (1.0, 1.4, 5.1), M)
    M = place(-14.4, -5.0, .1, 6)
    for i, (x, y, w, d) in enumerate(((0, 0, 6.6, 4.4), (-.7, .5, 5.0, 3.4), (-1.5, .9, 3.2, 2.6))):
        P.box('win', (x, y, i * 1.5), (w - .7, d - .7, 1.5), M); P.box('conc', (x, y, i * 1.5 + 1.1), (w, d, .55), M)
        for k in range(4 - i): P.box('conc', (x - w / 2 + .35 + k * (w - .7) / (3 - i), y - d / 2 + .3, i * 1.5), (.5, .6, 1.2), M)
    house(P, 12.2, -8.0, .4, 4.8, 3.4, 1, -8, 1.6, 1.5, .75, .5, None, True)
    # 七、前面留空的广场，只立一座牌楼
    for x, h in ((-3.4, 2.4), (-1.4, 3.5), (2.2, 3.5), (4.2, 2.4)): P.box('conc', (x, -9.2, .6), (.6, .7, h))
    for x, w, z in ((.4, 4.2, 4.1), (-2.5, 1.7, 3.0), (3.3, 1.7, 3.0)): P.box('wood', (x, -9.2, z - .7), (w, .45, .75)); roof(P, place(x, -9.2, z + .1), w - .4, .4, .7, .6, .45, .75)
    # 八、绕峰而上的栈道：大踏板贴着崖壁，外侧有栏杆，底下有斜撑
    N = 76; a0, a1, z0, z1 = rad(-62), rad(-62 + 430), 2.6, 14.8; zz = lambda i: z0 + (z1 - z0) * (i / N) ** .78; rr = [face(a0 + (a1 - a0) * i / N, zz(i)) for i in range(N + 1)]
    for i in range(N + 1):
        a = a0 + (a1 - a0) * i / N; z = zz(i); r = max(rr[max(0, i - 3):i + 4]) + .55; D = Vector((math.cos(a), math.sin(a), 0)); c = Vector((px + 2.1, py, z)); P.box('plank', (0, 0, -.1), (1.6, .46, .2), Matrix.Translation(c + D * r) @ Matrix.Rotation(a, 4, 'Z')); o = c + D * (r + .7)
        if i % 4 == 0:
            P.bar('dark', o, o + Vector((0, 0, .8)), .15); P.bar('dark', o, c + D * (r - 1.2) - Vector((0, 0, 2.0)), .2)
            if i: P.bar('dark', o + Vector((0, 0, .75)), last, .14)
            last = o + Vector((0, 0, .75))
    # 九、峰顶：亭子和松
    top = tree.ray_cast(Vector((px + 2.7, py + .3, 30)), Vector((0, 0, -1)))[0].z; pavilion(P, px + 2.7, py + .3, top + .1)
    pine(P, px - .3, py - .2, top - 1.0, 1.55, 178, 1)
    pine(P, lx - 2.6, ly - 1.8, 3.4, 1.4, 190, 4); pine(P, -19.4, -7.8, 1.6, 1.3, 170, 6); pine(P, 12.8, 11.0, 4.6, 1.5, 20, 7); pine(P, -21.2, 10.4, 4.6, 1.5, 180, 8)
    # 十、索道：矮峰顶上一座混凝土站房，主峰斜肩上一座架子，两根索，两个轿厢
    P.box('conc', (lx, ly, 6.4), (6.4, 5.0, 1.4), None, (1.06, 1.06)); P.box('win', (lx + .3, ly + .2, 7.8), (4.8, 3.4, 2.0))
    for s in (-1, 1): P.box('conc', (lx + .3 + s * 2.2, ly + .2, 7.8), (.9, 4.4, 2.2))
    P.box('conc', (lx + .3, ly + .2, 9.8), (6.6, 5.4, .8), None, (.96, .92)); P.box('conc', (lx - 1.7, ly + .9, 10.5), (2.0, 2.4, 1.9)); P.box('steel', (lx - 2.2, ly + 1.4, 12.3), (.22, .22, 2.6))
    A = Vector((lx + 2.6, ly + .3, 12.6)); g = tree.ray_cast(Vector((px - 4.2, py - .2, 30)), Vector((0, 0, -1)))[0].z; B_ = Vector((px - 4.2, py - .2, max(g + 3, 13.4))); u = (B_ - A).normalized(); sd = Vector((-u.y, u.x, 0)).normalized()
    for q, foot in ((A, 10.4), (B_, g - 1)):
        for s in (-1, 1): P.bar('steel', q + sd * s * 1.5 + Vector((0, 0, foot - q.z)), q + sd * s * .7, .42)
        P.bar('steel', q + sd * 1.3, q - sd * 1.3, .45)
    P.box('conc', (B_.x, B_.y, g - 1.2), (3.0, 3.0, 1.4))
    for s in (-1, 1):
        q = [A + (B_ - A) * (i / 10) + sd * s * 1.0 - Vector((0, 0, 4.4 * (i / 10) * (1 - i / 10))) for i in range(11)]
        for a, b in zip(q, q[1:]): P.bar('dark', a, b, .15)
        c = q[6 if s > 0 else 3]; P.bar('dark', c, c - Vector((0, 0, .8)), .16); M = Matrix.Translation(c - Vector((0, 0, 2.9))) @ Matrix.Rotation(math.atan2(u.y, u.x), 4, 'Z'); P.box('cabin', (0, 0, 0), (2.6, 1.8, 2.0), M); P.box('win', (0, 0, .85), (2.66, 1.86, .6), M); P.box('snow', (0, 0, 2.0), (2.7, 1.9, .22), M)
    # 十一、码头：一汪水（水面比平地略高，靠一圈雪岸围住）、石驳岸、木栈桥、船
    R = random.Random(9); wx, wy, wz = 23.8, 6.4, .3; n = 22; o = [(wx + 7.6 * k * math.cos(t), wy + 6.8 * k * math.sin(t)) for i in range(n) for t, k in ((2 * math.pi * i / n, R.uniform(.86, 1.12)),)]
    P.add('water', [(x, y, wz) for x, y in o], [tuple(range(n))]); bank = [(wx + (x - wx) * k, wy + (y - wy) * k, z) for j, (k, z) in enumerate(((.97, wz - .3), (1.0, wz + .3), (1.07, wz + .32), (1.2, wz - 1.6))) for x, y in o]
    P.add('snow', bank, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)])
    P.box('conc', (17.6, 8.6, -3), (3.6, 7.4, 4.4)); house(P, 17.0, 10.0, 1.6, 3.4, 4.2, 1, 0, 1.8, 1.6, .75, .5, None, True)
    for y, L in ((5.6, 4.6), (10.4, 3.6)):
        P.box('plank', (19.2 + L / 2, y, .95), (L, 1.4, .3))
        for i in range(3):
            for s in (-1, 1): P.box('wood', (19.8 + i * (L - .8) / 2, y + s * .7, -1.5), (.32, .32, 3.1))
    boat(P, 25.2, 7.8, wz, 6.6, 2.1, 8, False, True); boat(P, 25.4, 3.0, wz, 4.6, 1.6, -20); boat(P, 22.8, 11.4, wz, 4.4, 1.5, 14, False)
    for x, y, h, w in ((26.1, 7.9, 5.0, 3.1), (23.1, 11.5, 3.8, 2.4)):
        P.bar('wood', (x, y, wz), (x, y, wz + h + .5), .2); g = [(x - w * .45, y - .1, wz + 1.0), (x + w * .55, y - .5, wz + .9), (x + w * .5, y - .4, wz + h * .7), (x - w * .3, y - .1, wz + h)]; P.add('sail', g, [(0, 1, 2, 3)])
        for t in (.25, .5, .75): P.bar('wood', [g[0][i] + (g[3][i] - g[0][i]) * t for i in range(3)], [g[1][i] + (g[2][i] - g[1][i]) * t for i in range(3)], .09)
    # 十二、灯笼的红，只在三处：正厅檐下、牌楼、码头
    for x in (hx - 4.9, hx + 4.9): lanterns(P, x, -2.35, 5.3, 3, .42)
    for x in (-.8, 1.6): lanterns(P, x, -9.7, 3.6, 1, .5)
    P.bar('wood', (23.4, 5.1, 1), (23.4, 5.1, 4.4), .24); P.bar('wood', (23.4, 5.1, 4.2), (22.1, 5.1, 4.2), .18); lanterns(P, 22.2, 5.1, 4.2, 2, .42)
    m = mats(K); return K.group('shangshu', [K.mesh('尚蜀-' + k, v, f, m[k], None) for k, (v, f) in P.d.items()])
