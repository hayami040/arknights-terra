"""大荒城：水田、闸坝、悬空田。里面用城自己的坐标 (u 往右, v 往后)，最后整座转 ROT 度，让三个面的明暗分开。"""
import bpy, math, random
from mathutils import Vector, noise
ROT = -14
SCALE = .92          # 收进半径 30 以内，最高处约 14.7

class Pile:
    """同一种材质的方块都堆进一个网格"""
    def __init__(s): s.v, s.f = [], []
    def hexa(s, lo, hi):
        """lo、hi 各四个角 (x, y, z)，从左前起逆时针"""
        n = len(s.v); s.v += [*lo, *hi]; s.f += [(n + 3, n + 2, n + 1, n), (n + 4, n + 5, n + 6, n + 7)] + [(n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i) for i in range(4)]
    def box(s, a, b, c, d, z0, z1): s.taper((a, b, c, d), z0, (a, b, c, d), z1)
    def taper(s, p, z0, q, z1):
        """下底 p、上底 q，都是 (左, 右, 前, 后)"""
        k = lambda r, z: [(r[0], r[2], z), (r[1], r[2], z), (r[1], r[3], z), (r[0], r[3], z)]; s.hexa(k(p, z0), k(q, z1))
    def side(s, a, b, prof):
        """侧面轮廓 prof [(v, z)…]（从右边看逆时针），沿 u 从 a 拉到 b"""
        n = len(s.v); m = len(prof); s.v += [(a, y, z) for y, z in prof] + [(b, y, z) for y, z in prof]; s.f += [tuple(n + i for i in reversed(range(m))), tuple(n + m + i for i in range(m))] + [(n + i, n + (i + 1) % m, n + m + (i + 1) % m, n + m + i) for i in range(m)]
    def quad(s, *p): n = len(s.v); s.v += p; s.f.append((n, n + 1, n + 2, n + 3))

def concrete(K, name, colour, streak=.16, spots=.10):
    """混凝土：大块深浅，加竖着的水痕"""
    m, nt, b, _ = K._nodes(name); N = nt.nodes.new; tc = N('ShaderNodeTexCoord'); prev = None
    for sc, st, am in ((.35, (1, 1, 1), spots), (1.0, (1.5, 1.5, .10), streak)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; nt.links.new(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; nt.links.new(mp.outputs[0], n.inputs['Vector'])
        r = N('ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = 1 - am; r.inputs[4].default_value = 1 + am; nt.links.new(n.outputs[0], r.inputs[0]); v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; nt.links.new(r.outputs[0], v.inputs['Scale'])
        if prev: nt.links.new(prev, v.inputs[0])
        else: v.inputs[0].default_value = K.lin(colour)
        prev = v.outputs[0]
    nt.links.new(prev, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .2; return m

def mirror(K, name, deep, blue, cloud, power=.6, gloss=.7, size=(.075, .19), cut=(.42, .60)):
    """水面：真的反射，加上一片所有水田共用的云天（按位置取样，隔着田埂也接得上，镜头远近都一样）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    o = N('ShaderNodeOutputMaterial'); g = N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .05; g.inputs[0].default_value = (gloss,) * 3 + (1,); d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (*K.lin(deep), 1); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .5; L(d.outputs[0], mx.inputs[1]); L(g.outputs[0], mx.inputs[2])
    tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (*size, .1); mp.inputs['Rotation'].default_value = (0, 0, .35); mp.inputs['Location'].default_value = (3.1, 1.7, 0); L(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 3; n.inputs['Distortion'].default_value = .5; L(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = cut; e[0].color = (*K.lin(blue), 1); e[1].color = (*K.lin(cloud), 1); L(n.outputs[0], r.inputs[0]); em = N('ShaderNodeEmission'); em.inputs[1].default_value = power; L(r.outputs[0], em.inputs[0]); a = N('ShaderNodeAddShader'); L(mx.outputs[0], a.inputs[0]); L(em.outputs[0], a.inputs[1]); L(a.outputs[0], o.inputs[0]); return m

def rapids(K, name, v0, v1):
    """渠水：坝脚是白沫，越往前越青"""
    m, nt, b, _ = K._nodes(name); N = nt.nodes.new; L = nt.links.new; tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], s.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs[1].default_value = v0; r.inputs[2].default_value = v1; L(s.outputs[1], r.inputs[0])
    mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .45, 1); L(tc.outputs['Object'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 5; L(mp.outputs[0], n.inputs['Vector']); a = N('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 1.5; a.inputs[2].default_value = -.75; L(n.outputs[0], a.inputs[0]); q = N('ShaderNodeMath'); L(a.outputs[0], q.inputs[0]); L(r.outputs[0], q.inputs[1])
    c = N('ShaderNodeValToRGB'); e = c.color_ramp.elements; e[0].position, e[1].position = .25, .8; e[0].color = (*K.lin('#2f7f80'), 1); e[1].color = (*K.lin('#eef5f4'), 1); k = e.new(.5); k.color = (*K.lin('#79b5b1'), 1); L(q.outputs[0], c.inputs[0]); L(c.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; return m

def sward(K, name, box, z, h, mat, amp=.22, step=.55, seed=0, furrow=None):
    """一整块庄稼：顶面有风吹的起伏，四边陡"""
    a, b, c, d = box; nx, ny = max(2, round((b - a) / step)), max(2, round((d - c) / step)); v, f = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = a + (b - a) * i / nx, c + (d - c) * j / ny; e = i in (0, nx) or j in (0, ny); t = noise.noise(Vector((x * .45 + seed, y * .45, seed))) + .5 * noise.noise(Vector((x * 1.4, y * 1.4, seed + 3))); g = 0 if e else h + amp * t
            if furrow and not e and i % furrow == 0: g *= .35
            v.append((x, y, z + g))
    for j in range(ny):
        for i in range(nx): q = j * (nx + 1) + i; f.append((q, q + 1, q + nx + 2, q + nx + 1))
    return K.mesh(name, v, f, mat, None)

def clumps(K, name, spots, mat, seed=5):
    """树丛：几团压扁的球合成一个网格。spots [(x, y, z, 半径)…]"""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); V = [p.co.copy() for p in bm.verts]; F = [tuple(q.index for q in p.verts) for p in bm.faces]; bm.free(); v, f = [], []
    for i, (x, y, z, r) in enumerate(spots):
        n = len(v); f += [tuple(n + k for k in t) for t in F]
        for p in V: s = r * (1 + .45 * noise.noise(p * 1.7 + Vector((i * 3.1, seed, 0)))); v.append((x + p.x * s, y + p.y * s, z + p.z * s * .8))
    return K.mesh(name, v, f, mat, None)

def eaves(K, name, a, b, h, mat, loc, lift=.55, ridge=.45):
    """中式屋顶：坡面往下凹，四角翘起。a、b 是半长半宽"""
    n, m = 20, 14; v, f = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            x, y = 2 * i / n - 1, 2 * j / m - 1; t = 1 - max(abs(y), (abs(x) - ridge) / (1 - ridge)); v.append((x * a, y * b, h * max(t, 0) ** 1.35 + lift * (abs(x) * abs(y)) ** 5))
    for j in range(m):
        for i in range(n): q = j * (n + 1) + i; f.append((q, q + 1, q + n + 2, q + n + 1))
    o = K.mesh(name, v, f, mat, 35); K.solid(o, .22, -1); o.location = loc; return o

def build(K):
    rng = random.Random(47); O = []
    M = dict(grey=concrete(K, '混凝土', '#74797b', .24, .14), dam=concrete(K, '坝面', '#a3a39e', .30, .12), pale=concrete(K, '浅混凝土', '#d6d3c8', .05, .06), dark=concrete(K, '深混凝土', '#464f53', .16), road=concrete(K, '路面', '#82868a', .04, .10), pit=K.paint('洞', '#1f2629', .9), steel=K.paint('钢架', '#3a4348', .6), soil=K.paint('泥', '#4b4a38', .9, .2, .5),
        green=K.paint('秧苗', '#557a36', .8, .25, .5), lush=K.paint('青稻', '#7c9f42', .8, .25, .3), wild=K.paint('野田', '#66803c', .85, .28, .25), gold=K.paint('稻子', '#e0b03a', .8, .22, .3), tree=K.paint('树', '#3f5839', .9, .3, .4), foam=K.paint('白水', '#eef4f4', .6, .10, 1.2, emit=.15), tile=K.paint('瓦', '#333f46', .5, .15, .8), wall=K.paint('墙', '#d8d2c2', .8), stack=K.paint('谷堆', '#dcaa3e', .85, .22, .7))
    W = dict(sky=mirror(K, '水田', '#22332f', '#2c628f', '#eef5f6', .74, cut=(.47, .66)), calm=mirror(K, '祠前水', '#26352f', '#a9cbdc', '#f1f6f5', .78), res=mirror(K, '库水', '#1b4a50', '#2f7480', '#b9d9d9', .5))
    P = {k: Pile() for k in [*M, *W]}; G = P['grey']; C = P['pale']; D = P['dark']; B = P['pit']; S = P['steel']

    def rim(a, b, c, d, w, lo, z, cap=.20, e=.12):
        """一圈田埂，顶上压一条浅色的边"""
        for r in ((a, b, c, c + w), (a, b, d - w, d), (a, a + w, c + w, d - w), (b - w, b, c + w, d - w)): G.box(*r, lo, z - cap); C.box(r[0] - e, r[1] + e, r[2] - e, r[3] + e, z - cap, z)
    def crop(a, b, c, d, fl, kind, lamps=False):
        """池子里长什么：sky 只有水，row 水里插秧，green / gold 长满"""
        if kind in ('sky', 'row', 'calm'):
            P['calm' if kind == 'calm' else 'sky'].quad((a, c, fl), (b, c, fl), (b, d, fl), (a, d, fl))
            if kind == 'row':
                y = c + .7
                while y < d - .4:
                    x = a + rng.uniform(.3, 1.2)
                    while x < b - 1:                                                        # 一行断成几截，有长有短
                        q = min(x + rng.uniform(2.5, 7), b - .3); P['green'].taper((x, q, y, y + .42), fl, (x + .1, q - .1, y + .10, y + .32), fl + .42); x = q + rng.uniform(.3, 1.6)
                    y += .98
            if lamps:
                for i in range(int((b - a) / 3.4)):
                    for j in range(int((d - c) / 3.0)): x, y = a + 1.8 + i * 3.4, c + 1.6 + j * 3.0; D.box(x - .17, x + .17, y - .17, y + .17, fl, fl + .4); C.box(x - .2, x + .2, y - .2, y + .2, fl + .4, fl + .54)
        else: O.append(sward(K, '稻', (a + .1, b - .1, c + .1, d - .1), fl, .5, M['gold' if kind == 'gold' else 'lush'], amp=.3, step=.6, seed=rng.uniform(0, 90)))
    def terrace(a, b, c, d, z, cells, w=.85, base=-3):
        """一级台地：外面一圈厚挡墙，里面用细田埂切成大小不等的几块"""
        fl = z - .40; G.box(a, b, c, d, base, fl - .05); rim(a, b, c, d, w, fl - .1, z)
        for p, q, r, t, k in cells:
            p, q, r, t = p if p > a else a + w, q if q < b else b - w, r if r > c else c + w, t if t < d else d - w
            if p > a + w: C.box(p - .2, p + .2, r, t, fl - .1, z - .06)
            if r > c + w: C.box(p, q, r - .2, r + .2, fl - .1, z - .06)
            crop(p + (.2 if p > a + w else 0), q - (.2 if q < b - w else 0), r + (.2 if r > c + w else 0), t - (.2 if t < d - w else 0), fl, *(k if isinstance(k, tuple) else (k,)))

    # ---- 地上的田：一级压着一级，往前越来越低，前沿参差 ----
    # 相邻两块的种类错开，远看才分得出一块一块；同一块里只用细田埂再切一刀
    terrace(-17.2, 1.3, -2.2, 7.4, 3.5, [(-17.2, -5.6, -2.2, 7.4, ('sky', True)), (-5.6, 1.3, -2.2, 7.4, 'sky')], .95)
    terrace(-28.6, -17.0, -5.0, 3.6, 2.8, [(-28.6, -17.0, -5.0, 3.6, 'green')])
    terrace(-20.0, -10.0, -12.8, -4.7, 2.2, [(-20.0, -10.0, -12.8, -4.7, 'gold')])
    terrace(-10.2, 1.3, -12.8, -4.7, 2.2, [(-10.2, 1.3, -12.8, -4.7, 'row')])
    terrace(-28.0, -19.8, -13.4, -4.9, 1.6, [(-28.0, -19.8, -13.4, -4.9, 'sky')])
    terrace(-14.2, 1.3, -21.4, -12.6, 1.2, [(-14.2, -7.6, -21.4, -12.6, 'sky'), (-7.6, 1.3, -21.4, -12.6, 'sky')])
    terrace(-22.6, -14.0, -19.6, -11.8, .7, [(-22.6, -14.0, -19.6, -11.8, 'row')])
    terrace(-7.6, 1.3, -26.8, -21.2, .4, [(-7.6, 1.3, -26.8, -21.2, 'green')])
    terrace(8.3, 19.8, -2.6, 5.6, 3.6, [(8.3, 19.8, -2.6, 5.6, 'gold')], .95)
    terrace(19.6, 30.2, -4.6, 7.4, 2.4, [(19.6, 30.2, -4.6, 7.4, 'calm')])
    terrace(8.3, 21.8, -13.0, -4.8, 2.3, [(8.3, 14.0, -13.0, -4.8, 'sky'), (14.0, 21.8, -13.0, -4.8, ('sky', True))])
    terrace(21.6, 29.2, -12.0, -4.4, 1.5, [(21.6, 29.2, -12.0, -4.4, 'green')])
    terrace(8.3, 18.0, -20.4, -12.8, 1.2, [(8.3, 18.0, -20.4, -12.8, 'row')])
    terrace(17.8, 25.6, -19.0, -11.8, .7, [(17.8, 25.6, -19.0, -11.8, 'sky')])
    terrace(8.3, 14.6, -25.8, -20.2, .4, [(8.3, 14.6, -25.8, -20.2, 'green')])

    for a, b in ((-19.4, 1.5), (8.1, 21.8)): P['road'].box(a, b, -5.0, -2.0, -3, 3.3)
    P['road'].box(1.4, 8.2, -5.0, -2.0, 3.3, 4.1); P['road'].hexa([(-3.4, -5.0, 3.2), (1.5, -5.0, 3.2), (1.5, -2.0, 3.2), (-3.4, -2.0, 3.2)], [(-3.4, -5.0, 3.32), (1.5, -5.0, 4.1), (1.5, -2.0, 4.1), (-3.4, -2.0, 3.32)]); P['road'].hexa([(8.1, -5.0, 3.2), (13.0, -5.0, 3.2), (13.0, -2.0, 3.2), (8.1, -2.0, 3.2)], [(8.1, -5.0, 4.1), (13.0, -5.0, 3.32), (13.0, -2.0, 3.32), (8.1, -2.0, 4.1)])
    for y in (-5.1, -2.25): C.box(-19.5, -3.4, y, y + .4, 2.9, 3.62); C.box(13.0, 21.9, y, y + .4, 2.9, 3.62); C.box(1.4, 8.2, y, y + .4, 3.5, 4.45); C.hexa([(-3.4, y, 2.9), (1.4, y, 3.4), (1.4, y + .4, 3.4), (-3.4, y + .4, 2.9)], [(-3.4, y, 3.62), (1.4, y, 4.45), (1.4, y + .4, 4.45), (-3.4, y + .4, 3.62)]); C.hexa([(8.2, y, 3.4), (13.0, y, 2.9), (13.0, y + .4, 2.9), (8.2, y + .4, 3.4)], [(8.2, y, 4.45), (13.0, y, 3.62), (13.0, y + .4, 3.62), (8.2, y + .4, 4.45)])
    for x, k in ((-15.2, C), (-12.9, C), (-8.0, S), (15.6, C), (18.9, S)): k.box(x, x + 1.5, -3.9, -3.0, 3.45, 4.3); S.box(x + 1.55, x + 2.05, -3.85, -3.05, 3.4, 4.05)      # 堤路上的粮车

    # ---- 泄水渠：从坝脚一直到前边，三级跌水 ----
    steps = ((1.0, 9.5, 1.7), (-10.0, 1.0, 1.1), (-27.0, -10.0, .3))
    for v0, v1, z in steps: P['soil'].box(2.2, 7.4, v0, v1, -3, z - .3)
    O.append(K.mesh('渠水', [p for v0, v1, z in steps for p in ((2.2, v0, z), (7.4, v0, z), (7.4, v1, z), (2.2, v1, z))], [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11)], rapids(K, '渠水', -14, 9)))
    for y, z, h in ((1.0, 1.7, .6), (-10.0, 1.1, .8)): P['foam'].hexa([(2.2, y - 1.5, z - h - .1), (7.4, y - 1.5, z - h - .1), (7.4, y, z - h - .1), (2.2, y, z - h - .1)], [(2.2, y - .9, z - h + .15), (7.4, y - .9, z - h + .15), (7.4, y + .1, z + .05), (2.2, y + .1, z + .05)])
    for a, b in ((1.2, 2.3), (7.3, 8.4)): G.side(a, b, [(-27.2, -3), (10, -3), (10, 5.8), (8, 5.8), (2, 3.9), (-6, 2.8), (-27.2, .9)]); C.side(a - .08, b + .08, [(-27.3, .9), (-6, 2.8), (2, 3.9), (8, 5.8), (10, 5.8), (10, 6.04), (8, 6.04), (2, 4.14), (-6, 3.04), (-27.3, 1.14)])

    G.box(1.4, 8.2, -27.9, -27.0, -3, 1.3); C.box(1.2, 8.4, -28.0, -26.9, 1.3, 1.5)
    for x in (2.5, 4.1, 5.7): P['foam'].hexa([(x, -29.8, -1), (x + 1.2, -29.8, -1), (x + 1.2, -27.9, -1), (x, -27.9, -1)], [(x - .1, -29.6, .3), (x + 1.3, -29.6, .3), (x + 1.2, -27.9, 1.1), (x, -27.9, 1.1)])
    P['res'].quad((.6, -31.2, 0.26), (9.0, -31.2, 0.26), (9.0, -27.9, 0.26), (.6, -27.9, 0.26)); G.box(.0, .7, -31.6, -27.0, -3, .6); G.box(8.9, 9.6, -31.6, -27.0, -3, .6); G.box(.0, 9.6, -31.7, -31.1, -3, .45)
    for a, b, c, d, k in ((-13.2, -7.0, -26.4, -21.0, 'lush'), (-20.8, -13.8, -24.6, -19.9, 'green'), (-28.6, -22.0, -18.6, -14.0, 'lush'), (-6.0, -.4, -30.8, -27.0, 'green'), (10.0, 15.6, -29.0, -25.2, 'lush'), (14.8, 22.6, -24.2, -19.2, 'green'), (22.9, 27.2, -20.0, -18.0, 'lush'), (25.4, 29.6, -16.6, -12.2, 'lush'), (29.0, 32.2, -11.0, -5.6, 'green'), (30.0, 33.0, -4.8, 2.0, 'lush')):
        P['soil'].box(a - .3, b + .3, c - .3, d + .3, -3, .22); O.append(sward(K, '野田', (a, b, c, d), .18, .45, M['wild' if k == 'lush' else k], .3, .7, a, 3))

    # ---- 闸坝：几块斜面大板前后错开，中间三孔泄水，右边那块最高 ----
    def slab(a, b, front, crest, h, th=2.0):
        """重力坝一段：前脸斜，front 是坝脚，crest 是坝顶前沿"""
        P['dam'].side(a, b, [(front, -3), (crest + th, -3), (crest + th, h), (crest, h), (front + .2, .5)]); C.box(a - .10, b + .10, crest - .3, crest + th + .1, h, h + .4); C.box(a - .10, b + .10, crest - .3, crest + .1, h + .4, h + .9)
    face = lambda front, crest, h: (lambda z: front + .2 + (crest - front - .2) * (z - .5) / (h - .5))
    def windows(a, b, z0, z1, nx, nz, f, s=.26):
        """坝面上的方孔阵。f(z) 是这个高度坝面的 v"""
        for i in range(nx):
            for j in range(nz): x = a + (b - a) * (i + .5) / nx; z = z0 + (z1 - z0) * (j + .5) / nz; y = f(z); B.box(x - s, x + s, y - .12, y + .6, z - s, z + s)
    D.box(-9.6, 20.4, 12.8, 14.4, -3, 7.8)                                                                # 板缝里的暗底
    slab(-9.8, .9, 7.8, 12.0, 10.4); slab(8.9, 16.4, 6.6, 11.2, 13.6, 2.6); slab(17.1, 20.8, 9.8, 12.4, 10.2)
    slab(9.6, 13.4, 5.0, 7.4, 5.6, 3); windows(9.7, 15.0, 9.6, 12.2, 7, 3, face(6.6, 11.2, 13.6)); windows(-4.6, -.6, 7.6, 9.3, 5, 2, face(7.8, 12.0, 10.4))
    G.box(.9, 8.9, 12.4, 14.6, -3, 6.6); G.side(.9, 8.9, [(8.6, -3), (12.4, -3), (12.4, 5.8), (11.6, 5.8), (9.6, 2.4), (8.6, 1.4)])
    for i in range(3):                                                                                    # 三孔白水，摊开落进池里
        a = 1.5 + i * 2.45; b = a + 1.9; P['foam'].side(a, b, [(12.4, 5.7), (12.4, 6.5), (11.4, 6.3), (9.8, 3.6), (8.4, 2.2), (5.6, 1.75), (8.4, 1.5), (10.0, 2.9), (11.4, 5.6)]); B.box(a, b, 12.3, 12.6, 5.6, 8.4)
    O.append(clumps(K, '浪', [(2.6 + rng.uniform(0, 4.4), 6.6 + rng.uniform(-1.6, 1.8), 1.7, rng.uniform(.35, .85)) for _ in range(26)], M['foam'], 2))
    for i in range(4): x = 1.22 + i * 2.45; P['dam'].side(x - .32, x + .32, [(8.8, .5), (13.4, .5), (13.4, 9.0), (11.6, 9.0), (10.8, 6.6), (8.8, 3.2)])
    P['dam'].box(.9, 8.9, 11.9, 14.6, 8.4, 9.6); C.box(.7, 9.0, 11.6, 14.8, 9.6, 9.95)                            # 启闭机房
    for x in (2.45, 4.9, 7.35): G.box(x - .8, x + .8, 12.3, 14.2, 9.95, 11.9); C.box(x - .95, x + .95, 12.1, 14.4, 11.9, 12.2); B.box(x - .45, x + .45, 12.2, 12.4, 10.6, 11.4)
    P['res'].quad((-9.4, 13.8, 8.0), (20.2, 13.8, 8.0), (20.2, 21.6, 8.0), (-9.4, 21.6, 8.0)); D.box(-9.8, 20.6, 14.4, 21.6, -3, 7.7)                    # 库水和围着它的墙
    for r in ((-9.8, 20.6, 21.4, 22.6), (-10.4, -9.2, 14.0, 22.6), (20.0, 21.2, 14.0, 22.6)): G.box(*r, -3, 8.7); C.box(r[0] - .1, r[1] + .1, r[2] - .1, r[3] + .1, 8.7, 9.0)

    for x in (10.2, 13.6): S.box(x - .15, x + .15, 11.6, 11.9, 14.0, 15.3); S.box(x - .15, x + .15, 13.2, 13.5, 14.0, 15.3)
    S.box(9.6, 14.4, 11.4, 13.7, 15.3, 15.75); S.box(11.4, 11.9, 8.8, 12.0, 15.6, 15.95); S.box(11.55, 11.7, 9.0, 9.15, 12.6, 15.7)

    # ---- 倒梯形的大楼：坝的右肩 ----
    q = (20.8, 30.0, 9.2, 15.4); G.taper((23.6, 27.2, 10.4, 14.4), -3, (23.6, 27.2, 10.4, 14.4), 1.6); D.taper((23.2, 27.6, 10.2, 14.6), 1.4, (q[0] + .3, q[1] - .3, q[2] + .5, q[3] - .3), 6.4); P['dam'].box(*q, 6.4, 8.8); C.box(q[0] - .2, q[1] + .2, q[2] - .2, q[3] + .2, 8.8, 9.15); windows(23.0, 29.0, 6.9, 8.5, 8, 2, lambda z: 9.2); G.box(22.6, 26.0, 11.4, 15.0, 9.1, 10.9); C.box(22.4, 26.2, 11.2, 15.2, 10.9, 11.15); D.box(27.2, 29.4, 12.0, 14.6, 9.1, 9.9)

    # ---- 悬空田：粗柱子托着倒梯形的池子，一层高过一层 ----
    def tray(cx, cy, w, d, z, kind, legs, lamps=False):
        q = (cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2); p = (cx - w * .30, cx + w * .30, cy - d * .36, cy + d * .30); fl = z - .4
        D.taper(p, z - 2.7, q, z - 1.0); G.box(*q, z - 1.0, fl - .05); rim(*q, .65, fl - .1, z); crop(q[0] + .65, q[1] - .65, q[2] + .65, q[3] - .65, fl, kind, lamps)
        for x, r in legs: y = cy - d * .36 + r; G.taper((cx + x - r * 1.2, cx + x + r * 1.2, y - r, y + r * 1.4), -3, (cx + x - r, cx + x + r, y - r, y + r), z - 2.6)
    def fall(x, y, z0, z1, w=.8): P['foam'].box(x - w / 2, x + w / 2, y - .30, y - .02, z1, z0 - .1); P['foam'].taper((x - w, x + w, y - 1.3, y + .3), z1 - .1, (x - w * .5, x + w * .5, y - .5, y), z1 + .35)
    tray(-22.6, 8.0, 11.6, 7.2, 7.2, 'gold', [(-2.4, 1.0), (2.4, 1.0)])
    tray(-14.6, 14.2, 11.4, 8.0, 10.0, 'sky', [(-2.3, 1.1), (2.3, 1.1)])
    tray(-23.4, 15.4, 10.4, 7.8, 13.8, 'row', [(-.4, 1.7)])
    fall(-11.4, 10.2, 9.8, 3.2); fall(-19.2, 11.5, 13.5, 9.7, .7)

    # ---- 高架水道：贴着左边一路往前，尽头落进田里 ----
    for y0, y1 in ((-14.0, 9.0),):
        G.box(-30.0, -28.2, y0, y1, 3.9, 4.4); G.box(-30.0, -29.7, y0, y1, 4.4, 5.0); G.box(-28.5, -28.2, y0, y1, 4.4, 5.0); P['res'].quad((-29.7, y0, 4.8), (-28.5, y0, 4.8), (-28.5, y1, 4.8), (-29.7, y1, 4.8))
        for y in (-13.0, -8.4, -3.8, .8, 5.4): G.taper((-29.9, -28.3, y - .55, y + .55), -3, (-29.7, -28.5, y - .4, y + .4), 3.9)
    fall(-29.1, -14.0, 4.8, .1, 1.1); P['foam'].box(-28.9, -28.35, 7.4, 8.6, 4.8, 6.7)

    # ---- 神农祠：水田中间的一块石台，孤零零一间殿、一棵树 ----
    x, y, z = 23.8, -.6, 2.3; G.box(x - 3.1, x + 3.5, y - 2.4, y + 3.2, 0, z - .1); C.box(x - 3.2, x + 3.6, y - 2.5, y + 3.3, z - .1, z + .12); C.box(x - 2.4, x + 2.4, y - 1.8, y + 1.9, z + .1, z + .3); P['wall'].box(x - 1.6, x + 1.6, y - .8, y + 1.0, z + .3, z + 2.3); B.box(x - .5, x + .5, y - .88, y - .7, z + .3, z + 1.8)
    for i in range(4): S.box(x - 2.0 + i * 1.26, x - 1.78 + i * 1.26, y - 1.45, y - 1.2, z + .3, z + 2.3)
    O.append(eaves(K, '祠顶', 2.8, 1.9, 2.0, M['tile'], (x, y + .1, z + 2.2), .9, .5)); C.box(x - 1.6, x + 1.6, y - .14, y + .14, z + 4.05, z + 4.5); C.box(x - .35, x + .35, -4.0, y - 1.8, 1.4, z)
    O.append(clumps(K, '祠树', [(28.0, 4.6, z + 1.9, 1.25), (27.5, 5.2, z + 2.6, 1.0), (28.6, 5.2, z + 2.5, 1.0)], M['tree'])); S.box(27.9, 28.2, 4.6, 4.9, 1, z + 1.6); G.box(27.0, 29.2, 3.9, 6.0, 0, z)

    # ---- 谷堆和树丛 ----
    G.box(15.2, 19.6, 5.6, 8.8, -3, 3.6)
    for x, y, z, r in ((15.9, 7.3, 3.55, .8), (17.4, 6.6, 3.55, .95), (19.0, 7.4, 3.55, 1.1), (20.6, -23.0, .5, .8), (-10.4, -25.2, .5, .85), (-9.0, -24.4, .5, .65)): O.append(K.lathe('草垛', [(r * .8, 0), (r * .86, r * .95), (r * 1.12, r * .9), (r * .62, r * 1.5), (r * .12, r * 1.95), (0, r * 2.0)], M['stack'], 14, (x, y, z), 40))
    sp = [(-22 + rng.uniform(-1.4, 1), -21.8 + rng.uniform(-3, 2), .2, rng.uniform(.5, 1.0)) for _ in range(5)] + [(23 + rng.uniform(-1.5, 2.5), -21.6 + rng.uniform(-1, 1), .2, rng.uniform(.5, 1.2)) for _ in range(8)] + [(-27 + rng.uniform(-1, 1), -18.6 + rng.uniform(-1, 1), .2, rng.uniform(.5, 1.2)) for _ in range(6)] + [(30.6 + rng.uniform(-.6, .8), rng.uniform(2.6, 7.4), .3, rng.uniform(.6, 1.2)) for _ in range(7)]
    O.append(clumps(K, '树丛', sp, M['tree'], 9))
    for k, p in P.items():
        if p.v: O.append(K.mesh('大荒-' + k, p.v, p.f, {**M, **W}[k], None))
    return K.group('dahuang', O, rot=(0, 0, ROT), scale=SCALE)
