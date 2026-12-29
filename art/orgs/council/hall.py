"""三族议会的大殿，第二版：真材质、真雕花、湿石地上真的倒影。镜头、窗的分间、圆毯和高座的位置照 线框/src/大殿.py，一个数没动。
对照：references/orgs/council/Avg_24_i03.png（会场）、Avg_bg_24_g3_mainhall.png（空景）、片子 0:23.5。只对照，不取像素。
灯分成六组各渲一遍（后窗、天窗、天窗下来的那束、侧窗、檐下的灯、镜头这边的补光），再单拍一遍空气里的光柱；怎么加在一起、怎么调色在 hall_tone.py。
用法：art/orgs/council/hall.sh 横|竖 [缩放，1 = 底图一倍] [采样] [--only 组,组] [--crop 左,上,右,下]      产物 out/orgs/council/hall_<横|竖>/"""
import importlib.util, math, os, pathlib, sys, time
import bpy, numpy as np
T0 = time.time(); ROOT = pathlib.Path(__file__).resolve().parents[3]; A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda k: A[A.index(k) + 1] if k in A else ''
which, zoom, samples = A[0], float(A[1]), int(A[2]); ONLY = [s for s in opt('--only').split(',') if s]; CROP = [float(v) for v in opt('--crop').split(',')] if opt('--crop') else None
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
from kit import S, col
spec = importlib.util.spec_from_file_location('plan', ROOT / 'docs/次级势力/三族议会/线框/src/大殿.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
C = P.CAMS[which]; EYE, BACK, RUG_D = C['eye'], C['back'], C['rug']; HALF, SILL, TOP, CEIL = P.HALF, P.SILL, P.TOP, P.CEIL; TEX = ROOT / 'out/orgs/council/tex'; R = np.random.default_rng(7)

# ---------- 料子 ----------
def picture(name, data=False):
    im = bpy.data.images.load(str(TEX / f'{name}.png')) if not data else None
    if data: a = np.load(TEX / f'{name}.npy').astype(np.float32); h, w = a.shape; im = bpy.data.images.new(name + '_h', w, h, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; q = np.ones((h, w, 4), np.float32); q[..., :3] = np.clip(a, 0, 1)[..., None]; im.pixels.foreach_set(q[::-1].ravel()); im.pack()
    return im
def tex(n, im, vec, out=0): t = n.new('ShaderNodeTexImage', image=im, interpolation='Cubic', extension='REPEAT'); n.link(vec, t.inputs[0]); return t.outputs[out]
def timber(name, *tones, wide=1.2, lo=.34, shine=.25, axis='z', deep=.0016, old=.6, edge=.010, spec=.45):
    """老木头：木纹、裂缝、棱上磨亮、凹处积灰。axis 是木纹走的方向"""
    n = N(name); seed = n.rand * 60.; along, across = {'z': (n.z, n.x + n.y * .8), 'x': (n.x, n.z * 1.1 + n.y), 'y': (n.y, n.z * 1.1 + n.x)}[axis]; tone, h = grain(n, along + seed, across + seed * .3, seed, wide, .26)
    crack = n.noise(n.vec(along * .7 + seed, across * 34. / wide, seed), 3, .6).step(.645, .70); dirt = n.noise(n.vec(n.x * 2.1, n.y * 2.1, n.z * 2.1), 5, .65); st = [(.16 + .62 * i / max(1, len(tones) - 1), t) for i, t in enumerate(tones)]
    c = n.shade(n.ramp(tone * .78 + n.rand * .24, *st), dirt * .75 + .50); c = n.shade(c, 1. - crack * .7)
    b = n.new('ShaderNodeBevel', samples=6); b.inputs['Radius'].default_value = .022; g = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.link(b.outputs[0], d.inputs[0]); n.link(g.outputs['Normal'], d.inputs[1]); rub = (1. - V(n, d.outputs['Value'])).step(.006, .10) * dirt.step(.35, .62) * old
    c = n.mix(rub, c, tones[-1]); n.done(c, tone * .20 + lo - rub * .12 + dirt * .10, h=h * .8 - crack * 2.2, deep=deep, edge=edge, coat=shine, glaze=lo * .6 + dirt * .16, spec=spec)
def carved(name, dark, mid, light, lo=.40, shine=.22):
    """雕花：高低已经在形上了；凸的磨亮，凹的积灰发黑。uv 的 u 是高低"""
    n = N(name); q = n.noise(n.vec(n.x * 7., n.y * 7., n.z * 7.), 5, .65); fine = n.noise(n.vec(n.x * 60., n.y * 60., n.z * 60.), 4, .7); c = n.shade(n.ramp(n.u * .92 + q * .22 - .08, (.10, dark), (.42, mid), (.92, light)), q * .5 + .72); n.done(c, .62 - n.u * .22 + q * .14 - (.40 - lo), h=fine, deep=.0012, edge=0, coat=shine, glaze=.34, spec=.5)
timber('wood', '#120c08', '#2b1d14', '#4a3526', '#7a5d45', axis='z'); timber('woodx', '#120c08', '#2b1d14', '#4a3526', '#7a5d45', axis='x'); timber('woody', '#110c09', '#281b13', '#453124', '#735741', axis='y'); timber('ceil', '#0e0a08', '#1f1611', '#33261d', '#54412f', axis='y', shine=.1, wide=1.6); timber('wall', '#16100c', '#2e2118', '#4b382a', '#6f5642', axis='z', wide=1.7, shine=.12)
timber('red', '#1d0805', '#48160d', '#7a2c1a', '#b2603f', axis='z', lo=.20, shine=.75, old=.9, wide=.9, spec=.6); timber('bench', '#0f0705', '#2c120b', '#50241a', '#86513a', axis='y', lo=.20, shine=.7, old=.9, wide=1., spec=.6); timber('benchz', '#0f0705', '#2c120b', '#50241a', '#86513a', axis='z', lo=.22, shine=.6, old=.9, wide=1., spec=.6); timber('throne', '#241811', '#4a3728', '#77614c', '#a89178', axis='z', lo=.42, shine=.15, wide=.8, old=.85); timber('jali', '#1a110b', '#33231a', '#503a2b', '#6f543f', axis='z', lo=.46, shine=.1, old=.2, edge=0)
carved('carve', '#0b0705', '#3b2a1e', '#86694e'); carved('carve2', '#0a0605', '#33231a', '#6d543f'); carved('carvered', '#150604', '#54200f', '#a45d3e', .30, .5); carved('carvetop', '#0c0806', '#2e211a', '#5f4a39')
def slabs():
    """石地：一块块大青石板，缝里黑；一片片水把石头浸黑、像镜子，水退掉的地方是哑的，中间留着拖把一样的一道道刷痕（官方那两块冷白的亮就碎在这上头）"""
    n = N('floor'); w, d = 1.62, 1.18; row = (n.y / d).floor; off = n.white(row, 2.) * .7 + row * .37; a = n.x / w + off; k = a.floor; own = n.white(k + .3, row); ex, ey = ((a.frac - .5).abs) * w, (((n.y / d).frac - .5).abs) * d; seam = (w * .5 - ex).step(.0075, .0015).most((d * .5 - ey).step(.0075, .0015)); lip = (w * .5 - ex).step(.045, .0).most((d * .5 - ey).step(.045, .0))
    pits = n.noise(n.vec(n.x * 46., n.y * 46., 1.), 5, .72); vein = n.noise(n.vec(n.x * 2.3 + own * 40., n.y * 1.3, own * 9.), 7, .60, .25); spot = n.noise(n.vec(n.x * 9., n.y * 9., 5.), 5, .7)
    sweep = n.noise(n.vec(n.x * 2.6 + n.y * 1.1, n.y * .55 - n.x * .45, 3.), 5, .60, .30); streak = n.noise(n.vec((n.x + n.y * .55) * 26., (n.y - n.x * .55) * 2.6, 7.), 4, .60, .1); big = n.noise(n.vec(n.x * .62, n.y * .50, 11.), 3, .5); wet = (big * .62 + sweep * .56 + streak * .10 - seam * .02 + own * .05).step(.615, .715); film = (big * .62 + sweep * .56 + streak * .16).step(.50, .78)
    c = n.ramp(vein * .72 + own * .22 + spot * .16, (.22, '#1b1e1e'), (.46, '#33383a'), (.66, '#4d5250'), (.86, '#6b6c64')); c = n.shade(c, 1. - seam * .88); c = n.shade(c, 1. - wet * .52); ripple = n.noise(n.vec(n.x * 5.5, n.y * 3.2, 2.), 2, .4)
    rough = (1. - wet) * (streak * .07 + pits * .16 + .30 - film * .13) + wet * .035 + seam * .3; n.done(c, rough, h=(pits * .5 + vein * .28 + own * 1.2 - lip * .7 - seam * 5.) * (1. - wet * .93) + ripple * wet * .30, deep=.0020, edge=0, spec=.62)
def bricks():
    """六角的陶砖：一块一个深浅，釉磨掉的地方哑，没磨掉的亮；uv 的 v 是每块自己的随机数"""
    n = N('tile'); own = n.v; q = n.noise(n.vec(n.x * 12., n.y * 12., 1.), 5, .68); pits = n.noise(n.vec(n.x * 90., n.y * 90., 3.), 4, .7); big = n.noise(n.vec(n.x * 1.5, n.y * 1.5, 8.), 3); c = n.ramp(own * .62 + q * .42, (.12, '#46302a'), (.40, '#6d4b3d'), (.66, '#8b6656'), (.94, '#a88c78')); c = n.shade(c, q * .6 + .66); n.done(c, .22 + q * .26 + big * .16, h=pits * .6 + q, deep=.0016, edge=.004, spec=.55, coat=big.step(.62, .42) * .45, glaze=.22)
def grout(): n = N('grout'); q = n.noise(n.vec(n.x * 30., n.y * 30., 1.), 5, .7); n.done(n.ramp(q, (.3, '#17110d'), (.7, '#33281f')), .85, h=q, deep=.003, edge=0)
def carpet(name, vec, deep=.0035):
    n = N(name); v = vec(n); c = tex(n, picture(name), v); h = V(n, tex(n, picture(name, True), v)); fuzz = n.noise(n.vec(n.x * 260., n.y * 260., 1.), 3, .7); lay = n.noise(n.vec(n.x * 3.2, n.y * 3.2, 4.), 5, .65); n.done(n.shade(c, fuzz * .55 + lay * .45 + .46), .93, h=h * .7 + fuzz * .8 + lay * 1.4, deep=deep, edge=0, sheen=.28, tint='#ffe9cf', spec=.12)
def stone(name, *t, rough=.62): n = N(name); q = n.noise(n.vec(n.x * 3., n.y * 3., n.z * 3.), 7, .68, .5); p = n.noise(n.vec(n.x * 40., n.y * 40., n.z * 40.), 5, .75); n.done(n.shade(n.ramp(q * .85 + n.rand * .15, *t), p * .5 + .7), rough - q * .16, h=p + q * 2.2, deep=.006, edge=.014, spec=.4)
slabs(); bricks(); grout(); stone('stone', (.28, '#22262a'), (.55, '#444745'), (.8, '#6a6860')); half = P.RUG * 1.02
carpet('rug', lambda n: n.vec(n.x / (2 * half) + .5, (n.y - RUG_D) / (2 * half) + .5)); carpet('run', lambda n: n.vec(n.x / (2 * P.RUN) + .5, n.y / (8 * P.RUN)))
def cloth():
    n = N('cloth2'); q = n.noise(n.vec(n.x * 8., n.y * 8., n.z * 8.), 4, .6); w = (n.x * 900.).sin * (n.z * 900.).sin; n.done(n.shade(n.ramp(q, (.25, '#6e1b0c'), (.55, '#a93818'), (.85, '#cf5a2b')), q * .4 + .74), .78, h=w, deep=.0008, edge=0, sheen=.6, tint='#ffb187', spec=.2)
cloth(); plain('iron', '#2b2824', .42, .8, vary=.5); plain('black', '#000000', 1.)
def glow(name, colour, power, camera=None, sky=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o, e = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb(colour); e.inputs[1].default_value = power; t.links.new(e.outputs[0], o.inputs[0])
    if camera is not None: l, k = t.nodes.new('ShaderNodeLightPath'), t.nodes.new('ShaderNodeMix'); t.links.new(l.outputs['Is Camera Ray'], k.inputs[0]); k.inputs[2].default_value = power; k.inputs[3].default_value = camera; t.links.new(k.outputs[0], e.inputs[1])
    if sky:                                                    # 窗外：下半截是远处的雪山，被雪雾吃掉一大半
        g, sep, r = t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeValToRGB'); no, ad, mu = t.nodes.new('ShaderNodeTexNoise'), t.nodes.new('ShaderNodeMath'), t.nodes.new('ShaderNodeMapping'); t.links.new(g.outputs['Position'], sep.inputs[0]); t.links.new(g.outputs['Position'], mu.inputs[0]); mu.inputs['Scale'].default_value = (.9, .9, .15); t.links.new(mu.outputs[0], no.inputs[0]); no.inputs['Scale'].default_value = 1.1; no.inputs['Detail'].default_value = 6
        ad.operation = 'MULTIPLY_ADD'; t.links.new(no.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = -1.5; t.links.new(sep.outputs[2], ad.inputs[2]); el = r.color_ramp.elements; el[0].position, el[1].position = .52, .80; dim_ = tuple(v * .60 for v in lin(colour)); el[0].color = (*dim_, 1); el[1].color = rgb(colour); t.links.new(ad.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], e.inputs[0])
    M[name] = m; IDX[name] = len(IDX) + 1

# ---------- 形 ----------
def mesh(m, v, f, uv=None, smooth=False):
    """一大把点和面一次塞进去（v：n×3，f：k×4）"""
    v, f = np.asarray(v, np.float32), np.asarray(f, np.int32); me = bpy.data.meshes.new(m); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); k = f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.full(len(f), smooth)); me.update(calc_edges=True); me.materials.append(M[m]); lay = me.uv_layers.new(name='uv')
    if uv is not None: lay.data.foreach_set('uv', np.asarray(uv, np.float32)[f.ravel()].ravel())
    o = bpy.data.objects.new(m, me); col.objects.link(o); o.pass_index = IDX[m]; return o
CARVE = {k: np.load(TEX / f'{k}.npy').astype(np.float32) for k in ('vine', 'dart', 'zig', 'panel')}
def relief(m, tile, P0, U, W, lu, lw, deep, step, repeat, turn=False):
    """真的雕出来的一条：从 P0 起，沿 U 长 lu、沿 W 宽 lw，法线是 U×W；repeat 是一段花纹多长（米）"""
    a = CARVE[tile]; h, w = a.shape; nu, nw = max(2, int(lu / step[0])), max(2, int(lw / step[1])); u, v = np.meshgrid(np.linspace(0, lu, nu), np.linspace(0, lw, nw)); from_u = (u / repeat * w) % w; i0 = np.floor(from_u).astype(int); fu = from_u - i0; y = np.clip((1 - v / lw) * (h - 1), 0, h - 1.001); j0 = y.astype(int); fv = y - j0
    z = (a[j0, i0 % w] * (1 - fu) + a[j0, (i0 + 1) % w] * fu) * (1 - fv) + (a[j0 + 1, i0 % w] * (1 - fu) + a[j0 + 1, (i0 + 1) % w] * fu) * fv; U, W = np.array(U, float), np.array(W, float); nn = np.cross(U, W); p = np.array(P0, float) + u[..., None] * U + v[..., None] * W + (z * deep)[..., None] * nn; ix = np.arange(nu * nw).reshape(nw, nu); f = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    return mesh(m, p.reshape(-1, 3), f, np.stack([z, np.zeros_like(z)], -1).reshape(-1, 2), True)
def both(f, *a, **k): [f(s, *a, **k) for s in (-1, 1)]
def sbox(m, s, x0, x1, *r, **k): return box(m, *sorted((s * x0, s * x1)), *r, **k)
def plate(m, loops, depth, place_):
    c = bpy.data.curves.new('p', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth / 2; c.bevel_depth = .010; c.bevel_resolution = 1
    for q in loops: s = c.splines.new('POLY'); s.points.add(len(q) - 1); s.points.foreach_set('co', np.array([(a, b, 0, 1) for a, b in q], float).ravel()); s.use_cyclic_u = True
    c.materials.append(M[m]); o = bpy.data.objects.new(m, c); col.objects.link(o); o.pass_index = IDX[m]; o.matrix_world = place_; return o
FACE = lambda y: Matrix(((1, 0, 0, 0), (0, 0, -1, y), (0, 1, 0, 0), (0, 0, 0, 1))); SIDE_ = lambda x: Matrix(((0, 0, 1, x), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
def arch(x0, x1, z0, z1, left='o', right='o', r=.27):
    """窗洞的边。o 是外侧那种大圆角，转到底收成一个尖再放出去；b 是内侧柱头那种斜托（上下都有）；空的是直角"""
    r = min(r, (x1 - x0) * .62); b = min(.085, (x1 - x0) * .28); arc = lambda t0, t1, n=14: [(math.cos(math.radians(t0 + (t1 - t0) * i / n)), math.sin(math.radians(t0 + (t1 - t0) * i / n))) for i in range(n + 1)]
    def corner(kind):                                          # 右上角，从下往上走；x 往里是负的
        if kind == 'o': big = [(-r + r * c, -r + r * s) for c, s in arc(-32, 90)]; tip = big[0]; return [(0, tip[1] - r * .62), (-r * .03, tip[1] - r * .40), (-r * .10, tip[1] - r * .20), (tip[0] - r * .06, tip[1] - r * .02)] + big
        if kind == 'b': return [(0, -b * 3.3), (-b * .35, -b * 2.9), (-b * .9, -b * 2.2), (-b, -b * 1.7), (-b, 0)]
        return [(0, 0)]
    low = lambda kind: [(-b * .9, 0), (-b * .8, b * .5), (0, b * 1.5)] if kind == 'b' else [(0, 0)]
    return [(x1 + x, z0 + z) for x, z in low(right)] + [(x1 + x, z1 + z) for x, z in corner(right)] + [(x0 - x, z1 + z) for x, z in corner(left)[::-1]] + [(x0 - x, z0 + z) for x, z in low(left)[::-1]]
def lattice(place_, x0, x1, z0, z1, w=.085, h=.196, thick=.018, bar=.0062):
    """花格：一排月牙，月牙外面一圈六角的木环，两排之间是三层斜格。每一根都是真的木条"""
    v, f = [], []
    def slab(Q, t=thick, at=0.): k = len(Q); b0 = len(v); v.extend((x, z, at + s * t / 2) for s in (-1, 1) for x, z in Q); f.extend([(b0 + i, b0 + (i + 1) % k, b0 + k + (i + 1) % k, b0 + k + i) for i in range(k)])
    def ring(cx, cz, ro, ri, n=12, m_=6):                      # 外六角、里圆
        b0 = len(v); O = []
        for i in range(n): a = 2 * math.pi * i / n; q = ro / math.cos(((a + math.pi / m_) % (2 * math.pi / m_)) - math.pi / m_); O.append((cx + q * math.sin(a), cz + q * math.cos(a)))
        I = [(cx + ri * math.sin(2 * math.pi * i / n), cz + ri * math.cos(2 * math.pi * i / n)) for i in range(n)]; v.extend((x, z, s * thick / 2) for s in (-1, 1) for L in (O, I) for x, z in L)
        for i in range(n): j = (i + 1) % n; f.extend([(b0 + i, b0 + j, b0 + n + j, b0 + n + i), (b0 + 2 * n + i, b0 + 3 * n + i, b0 + 3 * n + j, b0 + 2 * n + j), (b0 + n + i, b0 + n + j, b0 + 3 * n + j, b0 + 3 * n + i), (b0 + i, b0 + 2 * n + i, b0 + 2 * n + j, b0 + j)])
    def disc(cx, cz, r, n=12): b0 = len(v); v.extend((cx + r * math.sin(2 * math.pi * i / n), cz + r * math.cos(2 * math.pi * i / n), s * thick / 2) for s in (-1, 1) for i in range(n)); f.extend([(b0 + i, b0 + (i + 1) % n, b0 + n + (i + 1) % n, b0 + n + i) for i in range(n)]); [f.extend([(b0 + o + 0, b0 + o + i, b0 + o + i + 1, b0 + o + i + 2) for i in range(1, n - 2, 2)]) for o in (0, n)]
    def strip(a, b, t=bar):
        (ax, az), (bx, bz) = a, b; d = math.hypot(bx - ax, bz - az); nx, nz = -(bz - az) / d * t / 2, (bx - ax) / d * t / 2; b0 = len(v); v.extend((x, z, s * thick / 2) for s in (-1, 1) for x, z in ((ax + nx, az + nz), (bx + nx, bz + nz), (bx - nx, bz - nz), (ax - nx, az - nz))); f.extend([(b0, b0 + 1, b0 + 2, b0 + 3), (b0 + 7, b0 + 6, b0 + 5, b0 + 4), (b0, b0 + 4, b0 + 5, b0 + 1), (b0 + 2, b0 + 6, b0 + 7, b0 + 3)])
    nx, nz = int(math.ceil((x1 - x0) / w)), int(math.ceil((z1 - z0) / h)) + 1; belt = .043 / .196 * h; hi = h - 2 * belt; run = hi / 3 * 1.0 * (w / 2) / (hi / 3)
    for j in range(nz):
        cz = z1 - h * .22 - j * h
        for q in (-belt, belt): strip((x0, cz + q), (x1, cz + q), bar * .9)
        for i in range(nx): cx = x0 + (i + .5) * w; k = w / .085; ring(cx, cz, .0350 * k, .0265 * k); disc(cx + .0105 * k, cz, .0195 * k); [strip((cx + w / 2, cz + s * belt), (cx + w / 2, cz + s * belt * .42), bar) for s in (-1, 1)]
        for i in range(-3, nx * 2 + 3):                        # 两排之间的斜格
            xa = x0 + i * w / 2; za, zb = cz - belt, cz - belt - hi; dx = w / 2 * 1.5
            for s in (-1, 1): strip((xa, za), (xa + s * dx, zb), bar)
    o = mesh('jali', v, f); o.matrix_world = place_; return o
def eight(m, x, y, prof, flute=0., seg=8, turn=math.pi / 8):
    """八角的柱子：prof 是一串（半径，高度）；flute 是柱面往里凹多少"""
    k = seg * (4 if flute else 1); ang = [turn + 2 * math.pi * i / k for i in range(k)]; dent = [1 - flute * (math.sin((i % 4) / 4 * math.pi) if flute else 0) for i in range(k)]; flat = [math.cos(math.pi / seg) / math.cos(((a - turn) % (2 * math.pi / seg)) - math.pi / seg) for a in ang]
    v = [(x + r * q * e * math.cos(a), y + r * q * e * math.sin(a), z) for r, z in prof for a, q, e in zip(ang, dent, flat)]; f = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(len(prof) - 1) for i in range(k)]; o = add(m, v, f, .004); return o
def column(x, y, s=1., top=TOP + .05, arms='x', red='red'):
    """暗红的木柱：台石、八角带凹槽的柱身、三道箍、一圈莲瓣、往两边挑的托木"""
    r = .105 * s; box('stone', x - r * 1.75, x + r * 1.75, y - r * 1.75, y + r * 1.75, 0, .10, .012); eight(red, x, y, [(r * 1.55, .10), (r * 1.55, .17), (r * 1.30, .20), (r * 1.42, .235), (r * 1.20, .27), (r * 1.06, .32)])
    eight(red, x, y, [(r * 1.04, .32), (r * 1.02, 1.0), (r * .94, top - .74)], .10); eight(red, x, y, [(r * 1.22, top - .74), (r * 1.26, top - .72), (r * 1.22, top - .70), (r * .98, top - .69), (r * .98, top - .62), (r * 1.18, top - .61), (r * 1.22, top - .59), (r * 1.18, top - .57), (r * 1.0, top - .56), (r * 1.02, top - .46)])
    for i in range(16): a = i * math.pi / 8; q = place([box(red, -r * .20, r * .20, r * .92, r * 1.12, 0, .085 * s, .006)], (x, y, top - .455), a, None)
    eight(red, x, y, [(r * 1.05, top - .46), (r * 1.12, top - .37), (r * 1.52, top - .345), (r * 1.58, top - .325), (r * 1.52, top - .305), (r * 1.25, top - .295), (r * 1.34, top - .20), (r * 1.75, top - .175), (r * 1.82, top - .13), (r * 1.95, top - .11), (r * 1.95, top - .02)])
    for k in (-1, 1):                                          # 托木：侧面是一道大弧，尖上回勾
        L = .34 * s; Q = [(r * .8, 0), (L, 0), (L, -.045), (L * .86, -.075), (L * .70, -.095), (L * .60, -.150), (L * .64, -.185), (L * .52, -.215), (L * .42, -.260), (L * .40, -.330), (r * .8, -.40)]; o = plate(red, [[(k * a, b) for a, b in Q]], .10 * s, (FACE(y) if arms == 'x' else Matrix.Translation((x, y, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))) if False else Matrix())
        o.matrix_world = Matrix.Translation((x, y, top - .01)) @ (Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) if arms == 'x' else Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))))

# ---------- 地 ----------
mesh('floor', [(-HALF - 1, .3, 0), (HALF + 1, .3, 0), (HALF + 1, BACK + .5, 0), (-HALF - 1, BACK + .5, 0)], [(0, 1, 2, 3)])
def tiles(x0, x1, y0, y1, a=.092, b=.118):
    """拉长的六角砖，一块块真的铺，高低和歪斜各有一点；裁到边上"""
    box('grout', x0, x1, y0, y1, .0005, .0045); rng = np.random.default_rng(int(abs(x0) * 100 + y0 * 10)); v, f, uv = [], [], []; px, py = a, b * .75; inset = .0042
    for j in range(int((y1 - y0) / py) + 2):
        for i in range(int((x1 - x0) / px) + 2):
            cx, cy = x0 + (i + .5 * (j % 2)) * px, y0 + j * py; Q = [(cx + q[0] * (a / 2 - inset), cy + q[1] * (b / 2 - inset)) for q in ((0, 1), (-1, .5), (-1, -.5), (0, -1), (1, -.5), (1, .5))]; Q = [(min(max(x, x0 + .003), x1 - .003), min(max(y, y0 + .003), y1 - .003)) for x, y in Q]
            if max(q[0] for q in Q) - min(q[0] for q in Q) < .012 or max(q[1] for q in Q) - min(q[1] for q in Q) < .012: continue
            z, tx, ty, own = .0098 + rng.normal() * .0005, rng.normal() * .012, rng.normal() * .012, rng.random(); b0 = len(v); mx, my = np.mean([q[0] for q in Q]), np.mean([q[1] for q in Q]); shr = lambda q, k: (mx + (q[0] - mx) * k, my + (q[1] - my) * k); up = lambda x, y, d: z - d + (x - cx) * tx + (y - cy) * ty
            v += [(*q, .001) for q in Q] + [(*q, up(*q, .0024)) for q in Q] + [(*shr(q, .93), up(*shr(q, .93), 0)) for q in Q]; uv += [(0, own)] * 18
            for L in (0, 6): f += [(b0 + L + k, b0 + L + (k + 1) % 6, b0 + L + 6 + (k + 1) % 6, b0 + L + 6 + k) for k in range(6)]
            f += [(b0 + 12, b0 + 13, b0 + 14, b0 + 15), (b0 + 12, b0 + 15, b0 + 16, b0 + 17)]
    mesh('tile', v, f, uv)
tiles(-1.40, 1.40, RUG_D - 1.16, RUG_D + 1.22); both(lambda s: tiles(*sorted((s * P.RUN, s * P.EDGE)), .3, RUG_D - 1.163))
turned('rug', (0, RUG_D, 0), [(P.RUG + .004, .009), (P.RUG + .008, .020), (P.RUG, .031), (P.RUG - .02, .034), (.5, .033), (.002, .034)], 160)
nx, ny = 40, 420; u, y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(.3, RUG_D - .2, ny)); wav = np.random.default_rng(2); z = .019 + .0022 * np.sin(y * 7 + u * 2) * np.sin(y * 2.3) + .003 * (np.abs(u) > .9) * np.sin(y * 11 + u * 4); z[:, [0, -1]] = .004; x = u * P.RUN + .004 * np.sin(y * 3.1); ix = np.arange(nx * ny).reshape(ny, nx); mesh('run', np.stack([x, y, z], -1).reshape(-1, 3), np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4), None, True)

# ---------- 后墙：窗、柱、裙板 ----------
W = [P.SIDE, P.WIDE, P.MID, P.WIDE, P.SIDE]; x = -(P.SIDE + P.WIDE + P.GAP * 2 + P.MID / 2); holes, gaps = [], []
for k, w in enumerate(W):
    if w == P.SIDE:
        for i in range(3): a, b = x + w / 3 * i + .032, x + w / 3 * (i + 1) - .032; out = (k == 0 and i == 0) or (k == 4 and i == 2); holes.append(arch(a, b, SILL, TOP, 'o' if out and k == 0 else 'b', 'o' if out and k == 4 else 'b', .34))
    elif w == P.WIDE: holes.append(arch(x + .02, x + w - .02, SILL, TOP, 'o' if k == 1 else 'b', 'o' if k == 3 else 'b', .30))
    else: holes += [arch(x + .01, -.028, SILL, TOP, 'b', 'b'), arch(.028, x + w - .01, SILL, TOP, 'b', 'b')]
    x += w; gaps.append(x + P.GAP / 2); x += P.GAP
plate('wall', [[(-HALF - .3, 0), (HALF + .3, 0), (HALF + .3, CEIL + .6), (-HALF - .3, CEIL + .6)]] + holes, .12, FACE(BACK))
for h_ in holes[:-1] if False else holes: a, b = min(q[0] for q in h_), max(q[0] for q in h_); lattice(FACE(BACK + .01), math.floor(a / .085) * .085, math.ceil(b / .085) * .085, SILL - .03, TOP + .02)
for h_ in holes:                                               # 窗洞边上一圈细线脚，迎着光亮一线
    tube('woodx', [(q[0], BACK - .070, q[1]) for q in h_], .009, 8, True)
for s in (-1, 1): box('red', s * gaps[1] - .048 if s > 0 else gaps[1] - .048, gaps[1] + .048 if s < 0 else -gaps[1] + .048, BACK - .15, BACK - .05, .5, TOP, .012) if False else None
for g in (gaps[1], -gaps[1]): eight('red', g, BACK - .10, [(.062, .5), (.062, TOP - .32), (.075, TOP - .31), (.075, TOP - .28), (.058, TOP - .27), (.085, TOP - .06), (.09, TOP)], .08)
for g in (gaps[0], -gaps[0]): column(g, BACK - .17, .92)
both(lambda s: column(s * (HALF - .13), BACK - .17, 1.05))
box('woodx', -HALF, HALF, BACK - .17, BACK - .05, SILL - .085, SILL - .015, .012); box('woodx', -HALF, HALF, BACK - .14, BACK - .05, SILL - .13, SILL - .10, .006); relief('carve', 'zig', (-HALF, BACK - .062, .84), (1, 0, 0), (0, 0, 1), 7.2, .165, .020, (.004, .004), .24); box('woodx', -HALF, HALF, BACK - .13, BACK - .05, .795, .835, .008)
for i in range(18): a = -HALF + i * .4; box('wall', a + .018, a + .382, BACK - .085, BACK - .05, .44, .775, .014)
box('woodx', -HALF, HALF, BACK - .16, BACK - .05, .36, .425, .012); box('stone', -HALF, HALF, BACK - .30, BACK - .05, 0, .345, .02)
# ---------- 檐口：雕花的梁、斜撑、再一道雕花的梁，一层层往外挑 ----------
def cornice(put):
    """put(料, 外挑多少到多少, z0, z1)；雕花另放"""
    for m, d, z0, z1 in (('woodx', .150, TOP + .015, TOP + .050), ('woodx', .185, TOP + .050, TOP + .072), ('wall', .150, TOP + .072, TOP + .232), ('woodx', .215, TOP + .232, TOP + .262), ('woodx', .250, TOP + .262, TOP + .284), ('wall', .120, TOP + .284, TOP + .474), ('woodx', .270, TOP + .474, TOP + .500), ('wall', .250, TOP + .500, CEIL - .03), ('woodx', .330, CEIL - .03, CEIL + .02)): put(m, d, z0, z1)
cornice(lambda m, d, z0, z1: box(m, -HALF, HALF, BACK - d, BACK, z0, z1, .007)); relief('carve', 'vine', (-HALF, BACK - .152, TOP + .074), (1, 0, 0), (0, 0, 1), 7.2, .156, .030, (.0032, .0032), .50); relief('carve2', 'dart', (-HALF, BACK - .252, TOP + .502), (1, 0, 0), (0, 0, 1), 7.2, .115, .024, (.0035, .004), .115)
for i in range(9):
    a = -HALF + .0 + i * .8; a0, a1 = a + .03, a + .77; z0, z1 = TOP + .292, TOP + .466
    for p_, q_ in (((a0, z0), (a1, z1)), ((a0, z1), (a1, z0))): d = math.hypot(q_[0] - p_[0], q_[1] - p_[1]); o = box('woodx', 0, d, -.016, .016, -.017, .017, .004); o.matrix_world = Matrix.Translation((p_[0], BACK - .135, p_[1])) @ Matrix.Rotation(-math.atan2(q_[1] - p_[1], q_[0] - p_[0]), 4, 'Y')
    box('red', a - .025, a + .025, BACK - .16, BACK - .10, TOP + .284, TOP + .474, .005)
def side_cornice(s):
    cornice(lambda m, d, z0, z1: sbox('woody' if m == 'woodx' else m, s, HALF - d, HALF, .3, BACK, z0, z1, .007))
    P0, U = ((s * (HALF - .152), BACK, TOP + .074), (0, -1, 0)) if s > 0 else ((s * (HALF - .152), .3, TOP + .074), (0, 1, 0)); relief('carve', 'vine', P0, U, (0, 0, 1), BACK - .3, .156, .030, (.005, .004), .50); relief('carve2', 'dart', (s * (HALF - .252), *P0[1:2], TOP + .502), U, (0, 0, 1), BACK - .3, .115, .024, (.006, .006), .115)
    for i in range(14):
        a = .5 + i * .84; z0, z1 = TOP + .292, TOP + .466
        for p_, q_ in ((z0, z1), (z1, z0)): d = math.hypot(.74, q_ - p_); o = box('woody', -.016, .016, 0, d, -.017, .017, .004); o.matrix_world = Matrix.Translation((s * (HALF - .135), a + .05, p_)) @ Matrix.Rotation(math.atan2(q_ - p_, .74), 4, 'X')
both(side_cornice)
# ---------- 天花和天窗 ----------
OX, Y0, Y1 = 1.75, 5.2, 10.8
for i in range(22): a = -HALF + i * 7.2 / 22; b = a + 7.2 / 22 - .006; [box('ceil', max(a, l), min(b, r), *yy, CEIL + .012 + R.random() * .006, CEIL + .06, .004) for l, r, yy in ((-HALF, HALF, (.3, Y0 - .02)), (-HALF, HALF, (Y1 + .02, BACK)), (-HALF, -OX, (Y0 - .02, Y1 + .02)), (OX, HALF, (Y0 - .02, Y1 + .02))) if min(b, r) - max(a, l) > .01]
for w0, w1, z0, m in ((0, .07, CEIL - .055, 'wood'), (.07, .30, CEIL - .020, 'wall'), (.30, .37, CEIL - .060, 'wood'), (.37, .43, CEIL - .030, 'wood')):
    both(lambda s: sbox('woody' if m == 'wood' else m, s, OX + w0, OX + w1, Y0 - w1, Y1 + w1, z0, CEIL + .02, .006)); box('woodx' if m == 'wood' else m, -OX - w0, OX + w0, Y1 + w0, Y1 + w1, z0, CEIL + .02, .006); box('woodx' if m == 'wood' else m, -OX - w0, OX + w0, Y0 - w1, Y0 - w0, z0, CEIL + .02, .006)
relief('carvetop', 'vine', (-OX - .06, Y1 + .295, CEIL - .021), (1, 0, 0), (0, -1, 0), 2 * OX + .12, .22, .026, (.004, .005), .66); [relief('carvetop', 'vine', (s * OX + (.075 if s > 0 else -.295), Y0, CEIL - .021) if False else ((s * (OX + .075) if s > 0 else -OX - .295), Y1, CEIL - .021), (0, -1, 0), (1, 0, 0), Y1 - Y0, .22, -.026, (.008, .005), .66) for s in (-1, 1)]
lattice(Matrix.Translation((0, (Y0 + Y1) / 2, CEIL + .03)), -OX - .02, OX + .02, -(Y1 - Y0) / 2 - .05, (Y1 - Y0) / 2 + .05, .205, .62, .003, .015)
for y in (6.6, 8.0, 9.4): box('woodx', -OX, OX, y - .03, y + .03, CEIL - .005, CEIL + .07, .006)
for x in (-.58, .58): box('woody', x - .022, x + .022, Y0, Y1, CEIL + .0, CEIL + .07, .006)
for y in (2.2, 4.2): box('woodx', -HALF, HALF, y, y + .20, CEIL - .15, CEIL + .02, .012); relief('carvetop', 'vine', (HALF, y - .002, CEIL - .14), (-1, 0, 0), (0, 0, 1), 7.2, .14, -.022, (.006, .006), .45)
box('black', -HALF - .4, -OX - .02, .2, BACK + .1, CEIL + .075, CEIL + .11); box('black', OX + .02, HALF + .4, .2, BACK + .1, CEIL + .075, CEIL + .11); box('black', -OX - .03, OX + .03, .2, Y0, CEIL + .075, CEIL + .11); box('black', -OX - .03, OX + .03, Y1, BACK + .1, CEIL + .075, CEIL + .11)          # 天花板背面垫实，不然板缝漏光
g_ = np.random.default_rng(12); xs = -OX
while xs < OX:                                                 # 天窗上一溜一溜的积雪：光从没盖住的地方下来，才有一道一道的光柱；镜头看不见它
    w_ = g_.uniform(.06, .26); a = g_.uniform(Y0 - .2, 8.); o = box('black', xs, xs + w_, a, a + g_.uniform(1.6, 4.6), CEIL + .078, CEIL + .10); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; xs += w_ + g_.uniform(.05, .34)
# ---------- 侧墙 ----------
bays = [(9.62, 11.36, 'win'), (7.42, 9.06, 'panel'), (5.42, 6.92, 'panel'), (3.02, 4.92, 'win'), (.5, 2.5, 'win')]; posts = (11.62, 9.34, 7.17, 5.17, 2.76)
def side(s):
    plate('wall', [[(.2, 0), (BACK, 0), (BACK, CEIL + .1), (.2, CEIL + .1)]] + [arch(a, b, SILL, TOP, 'o', 'o', .34) for a, b, w in bays if w == 'win'], .10, SIDE_(s * (HALF + .03)))
    for a, b, w in bays:
        if w == 'win': lattice(SIDE_(s * (HALF + .035)), a - .02, b + .02, SILL - .03, TOP + .02, .105, .235, .008, .0075); tube('woody', [(s * (HALF - .035), *q) for q in arch(a, b, SILL, TOP, 'o', 'o', .34)], .011, 8, True)
        else:
            for i in range(3):
                u0, u1 = a + (b - a) * i / 3 + .02, a + (b - a) * (i + 1) / 3 - .02; sbox('wall', s, HALF - .030, HALF, u0 - .012, u1 + .012, 1.13, TOP - .02, .01); W_ = u1 - u0; P0, U = ((s * (HALF - .030), u1, 1.15), (0, -1, 0)) if s > 0 else ((s * (HALF - .030), u0, 1.15), (0, 1, 0)); relief('carve2', 'panel', P0, U, (0, 0, 1), W_, TOP - 1.19, .026, (.004, .0045), W_)
        z = SILL - .02; sbox('woody', s, HALF - .10, HALF, a - .25, b + .25, z - .06, z, .010)
    for y in posts: column(s * (HALF - .165), y, 1.18, arms='y')
    # 长椅：高靠背、一条花带、坐板、椅头的卷头柱
    sbox('benchz', s, HALF - .115, HALF - .055, .4, 11.25, .44, 1.04, .008); sbox('bench', s, HALF - .150, HALF - .045, .4, 11.25, 1.03, 1.085, .014); sbox('bench', s, HALF - .135, HALF - .045, .4, 11.25, .82, .845, .006); P0, U = ((s * (HALF - .117), 11.25, .85), (0, -1, 0)) if s > 0 else ((s * (HALF - .117), .4, .85), (0, 1, 0)); relief('carvered', 'zig', P0, U, (0, 0, 1), 10.85, .175, .015, (.007, .006), .26)
    for i in range(44): y = .5 + i * .245; sbox('benchz', s, HALF - .130, HALF - .1, y, y + .215, .50, .80, .010)
    sbox('bench', s, HALF - .66, HALF - .10, .4, 11.05, .415, .460, .012); sbox('bench', s, HALF - .635, HALF - .60, .4, 11.05, .335, .415, .008); sbox('bench', s, HALF - .60, HALF - .14, .4, 11.05, .06, .11, .006)
    for y in (11.0, 9.0, 7.05, 5.1, 3.15, 1.4):
        for q in (-.055, .055):
            Q = [(.05, 0), (.72, 0), (.72, .05), (.66, .09), (.66, .40), (.70, .47), (.69, .60), (.62, .67), (.55, .69), (.30, .70), (.22, .78), (.20, 1.12), (.23, 1.24), (.20, 1.33), (.12, 1.36), (.05, 1.32)]; o = plate('benchz', [[(s * (HALF - a), b) for a, b in Q]], .060, FACE(y + q))
        turned('benchz', (s * (HALF - .625), y, .69), [(.0, .0), (.045, .0), (.052, .02), (.040, .04), (.062, .065), (.066, .095), (.050, .125), (.022, .14), (.028, .158), (.0, .175)], 20)
    for y in (8.24, 6.82, 3.90):                               # 檐下的灯：六角的铁框，底下一块亮的
        X = s * (HALF - .20); z = TOP + .010; hexa = lambda r, k=1.: [(X + r * k * math.cos(i * math.pi / 3), y + r * math.sin(i * math.pi / 3)) for i in range(6)]; big, small = hexa(.21, .80), hexa(.125, .80)
        add('iron', [(*p, z + .03) for p in big] + [(*p, z - .085) for p in small], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6))], .003); [rod('iron', (*big[i], z + .03), (*small[i], z - .085), .008, 8) for i in range(6)]; add('iron', [(*p, z + .055) for p in hexa(.225, .8)] + [(*p, z + .03) for p in hexa(.225, .8)], [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [tuple(range(6, 12))], .004); LAMPS['lamp'].append(add('g_lamp', [(*p, z - .0875) for p in hexa(.112, .80)], [tuple(range(6))]))
LAMPS = dict(win=[], sky=[], sun=[], side=[], lamp=[], fill=[], gleam=[]); glow('g_win', '#fff0de', 7.5, 1.7, True); glow('g_side', '#dcebec', 4.2, 1.0, True); glow('g_sky', '#e9ecea', 3.4, 2.0); glow('g_lamp', '#fff3e2', 34); glow('g_gleam', '#dfeaec', 1.6)
both(side)
# ---------- 高座 ----------
Q = P.SEAT
def plank(m, x0, x1, z0, z1, y, lean=0., thick=.05, bev=.010): o = box(m, x0, x1, y, y + thick, 0, z1 - z0, bev); mx = (x0 + x1) / 2; o.matrix_world = Matrix.Translation((mx, 0, z0)) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Translation((-mx, 0, 0)); return o
box('stone', -1.40, 1.40, Q - .70, Q + .42, 0, .085, .018); box('stone', -1.24, 1.24, Q - .52, Q + .42, .085, .16, .014)
both(lambda s: [plank('throne', *sorted((s * a, s * b)), .16, z, Q + .10 + d, s * l, .055) for a, b, z, d, l in ((.47, .62, 1.28, .00, .0), (.62, .77, 1.245, .02, .0), (.77, .93, 1.05, .04, .0), (.90, 1.02, .99, .055, .0), (1.02, 1.17, .87, .07, .0), (1.12, 1.24, .74, .02, .06))])
both(lambda s: [plank('throne', *sorted((s * a, s * b)), .30, z, Q - .02 - d, s * l, .045) for a, b, z, d, l in ((.86, .98, .80, .00, .20), (.80, .92, .72, .03, .38), (.74, .86, .62, .06, .58))])       # 两边一片片往外斜的扇板
plank('throne', -.47, .47, .16, 1.10, Q + .12, 0, .06); box('throne', -.455, .455, Q + .13, Q + .20, 1.02, 1.50, .012); relief('carve2', 'zig', (-.44, Q + .128, 1.05), (1, 0, 0), (0, 0, 1), .88, .10, .012, (.003, .003), .20)
turned('carve', (0, 0, 0), [(.0, 0), (.13, .0), (.13, .012), (.115, .018), (.105, .010), (.0, .010)], 48).matrix_world = Matrix.Translation((0, Q + .128, 1.255)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
def bar(a, b, w=.052, d=.060): L = math.hypot(b[0] - a[0], b[1] - a[1]); o = box('throne', -w / 2, w / 2, -d / 2, d / 2, -w * .35, L + w * .35, .007); o.matrix_world = Matrix.Translation((a[0], Q + .085, a[1])) @ Matrix.Rotation(math.atan2(b[0] - a[0], b[1] - a[1]), 4, 'Y')
for a, b in (((-.43, 1.045), (0, 1.70)), ((0, 1.70), (.43, 1.045)), ((-.43, 1.045), (.43, 1.045)), ((-.76, 1.03), (-.45, 1.49)), ((-.45, 1.49), (0, .80)), ((.76, 1.03), (.45, 1.49)), ((.45, 1.49), (0, .80))): bar(a, b)
for r_, z, t in ((.195, 1.262, .022), (.085, .985, .014)): bpy.ops.mesh.primitive_torus_add(major_radius=r_, minor_radius=t, major_segments=72, minor_segments=12, location=(0, Q + .070, z), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.data.materials.append(M['throne']); o.pass_index = IDX['throne']; soft(o)
box('throne', -.46, .46, Q - .40, Q + .14, .16, .54, .016); both(lambda s: (sbox('throne', s, .40, .56, Q - .44, Q + .14, .16, .78, .018), sbox('throne', s, .38, .58, Q - .47, Q + .14, .775, .815, .012), relief('carvered', 'zig', (s * .48 - .07, Q - .443, .50), (1, 0, 0), (0, 0, 1), .14, .20, .012, (.003, .003), .14)))
nx, nt = 90, 90; u, t = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nt)); L = t * .95; over = np.clip(L - .50, 0, None); y = np.where(L < .50, Q + .10 - L, Q - .412 - .018 * np.sin(np.clip(over / .45, 0, 1) * np.pi) - .012 * (np.sin(u * 15 + over * 3) + .6 * np.sin(u * 31 + 1)) * np.clip(over * 6, 0, 1)); z = np.where(L < .50, .552 + .012 * np.sin(u * 5) * np.sin(L * 14) - .02 * np.exp(-((u / .5) ** 2 + ((L - .28) / .16) ** 2)), .545 - over * (.80 + .05 * np.sin(u * 7))); ix = np.arange(nx * nt).reshape(nt, nx); mesh('cloth2', np.stack([u * .385, y, z], -1).reshape(-1, 3), np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4), None, True)
both(lambda s: [sbox('stone', s, a, b, Q - c, Q + .36, z0, z1, .016) for a, b, c, z0, z1 in ((1.48, 2.42, .20, 0, .12), (1.56, 2.34, .10, .12, .30), (1.50, 2.40, .16, .30, .345), (1.62, 2.28, .04, .345, .47), (1.54, 2.36, .10, .47, .52))])

# ---------- 灯 ----------
def panel_light(g, m, *p): o = add(m, p, [tuple(range(len(p)))]); o.visible_shadow = False; LAMPS[g].append(o); return o
panel_light('win', 'g_win', (-HALF - .4, BACK + .5, .7), (HALF + .4, BACK + .5, .7), (HALF + .4, BACK + .5, 3.1), (-HALF - .4, BACK + .5, 3.1)); panel_light('sky', 'g_sky', (-OX - .1, Y0 - .1, CEIL + .12), (OX + .1, Y0 - .1, CEIL + .12), (OX + .1, Y1 + .1, CEIL + .12), (-OX - .1, Y1 + .1, CEIL + .12)); both(lambda s: panel_light('side', 'g_side', (s * (HALF + .5), .1, .8), (s * (HALF + .5), BACK, .8), (s * (HALF + .5), BACK, 3.0), (s * (HALF + .5), .1, 3.0)))
def lamp(g, kind, power, colour, at, aim, seen=False, **kw):
    d = bpy.data.lights.new('l', kind); d.energy = power; d.color = lin(colour)
    for k, v in kw.items(): setattr(d, k, v)
    o = bpy.data.objects.new('l', d); col.objects.link(o); o.location = at; o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o.visible_glossy = seen; LAMPS[g].append(o); return o
lamp('sun', 'SUN', 15, '#ffe2c2', (0, 8.4, 9), (0, RUG_D + .55, 0), angle=.042); lamp('win', 'AREA', 30, '#ffcf9c', (0, 9.9, 2.7), (0, BACK, 2.5), shape='RECTANGLE', size=6, size_y=.8); lamp('win', 'AREA', 46, '#ffdcb4', (0, 11.6, 2.2), (0, 7.2, 0), shape='RECTANGLE', size=5.6, size_y=1.3)
both(lambda s: [lamp('lamp', 'SPOT', 34, '#ffe7c6', (s * (HALF - .20), y, TOP - .08), (s * (HALF - .32), y, 0), spot_size=2.3, spot_blend=.9, shadow_soft_size=.08) for y in (8.24, 6.82, 3.90)]); lamp('fill', 'AREA', 26, '#a9bfcb', (0, 1.2, 3.0), (0, 4.4, .4), shape='RECTANGLE', size=6, size_y=1.5)
both(lambda s: [lamp('side', 'AREA', 9, '#cfe4ea', (s * (HALF - .10), y, 1.95), (s * .6, y - .6, 0), shape='RECTANGLE', size=1.6, size_y=1.3) for y in (10.45, 3.9, 1.6)])
def gleam(s):                                                  # 官方长毯两边那两块冷白的水光。照真的反射算，天窗的倒影落在毯子上、照不到石地，所以另放两块只给倒影看的亮板
    o = panel_light('gleam', 'g_gleam', *[(s * a, b, CEIL - .16) for a, b in ((1.86, 6.9), (2.75, 7.6), (2.95, 11.3), (1.90, 11.0))]); o.visible_camera = o.visible_diffuse = o.visible_transmission = False
both(gleam); S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)

# ---------- 镜头：不低头，用平移把画面压下来（和第一版同一个） ----------
(sw, sh), (l, t, r, b) = C['stage'], C['pad']; fw, fh = sw + l + r, sh + t + b; big = max(fw, fh); c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); col.objects.link(cam); S.camera = cam
cam.location = (0, 0, EYE); cam.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL' if fw >= fh else 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = C['F'] / big * 36; c.shift_x = ((-l + fw / 2) - sw / 2) / big; c.shift_y = -((-t + fh / 2) - C['Y0']) / big; c.clip_start = .1
q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(fw * zoom), round(fh * zoom); q.resolution_percentage = 100; q.use_persistent_data = True; y = S.cycles; y.samples = samples; y.use_adaptive_sampling = True; y.adaptive_threshold = .03; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_use_gpu = True; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; y.denoising_prefilter = 'ACCURATE'; y.max_bounces = 6; y.diffuse_bounces = 3; y.glossy_bounces = 3; y.volume_bounces = 0; y.sample_clamp_indirect = 5; y.caustics_reflective = False; y.caustics_refractive = False; y.use_light_tree = True
if CROP: q.use_border = q.use_crop_to_border = True; q.border_min_x, q.border_max_x = (CROP[0] + l) / fw, (CROP[2] + l) / fw; q.border_max_y, q.border_min_y = 1 - (CROP[1] + t) / fh, 1 - (CROP[3] + t) / fh
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d_, 'use', d_.type == 'METAL') for d_ in p.devices]; y.device = 'GPU'
except Exception as e: print('用处理器渲', e)
VL = S.view_layers[0]; out = ROOT / f'out/orgs/council/hall_{which}{"_crop" + os.environ.get("HALL_TAG", "") if CROP else ""}'; out.mkdir(parents=True, exist_ok=True); im = q.image_settings
try: im.media_type = 'MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'
import OpenImageIO as oiio
def read(f_):
    f = oiio.ImageInput.open(str(f_)); D = {}; k_ = 0
    while f.seek_subimage(k_, 0):
        s = f.spec(); a = f.read_image(k_, 0, 0, s.nchannels, 'float')
        for i, nme in enumerate(s.channelnames): D[nme if '.' in nme else f'{s.getattribute("name")}.{nme}'] = a[..., i]
        k_ += 1
    f.close(); return D
def pick(D, key, ch): return np.stack([next(v for n_, v in D.items() if key in n_ and n_.endswith('.' + c_)) for c_ in ch], -1).astype(np.float32)
def shoot(name, lamps, first=False):
    for g, os_ in LAMPS.items():
        for o in os_: o.hide_render = g not in lamps
    t1 = time.time(); VL.use_pass_z = VL.use_pass_position = VL.use_pass_object_index = first; q.filepath = str(out / f'_{name}.exr'); bpy.ops.render.render(write_still=True); D = read(q.filepath); np.save(out / f'{name}.npy', pick(D, 'Combined', 'RGB').astype(np.float16))
    if first: one = lambda key: next(v for n_, v in D.items() if key in n_).astype(np.float32); np.savez(out / 'geo.npz', depth=one('Depth'), position=pick(D, 'Position', 'XYZ').astype(np.float16), index=one('Index').astype(np.uint8), names=np.array([f'{v}:{k__}' for k__, v in IDX.items()]), zoom=zoom, crop=np.array(CROP or [-l, -t, sw + r, sh + b]))
    pathlib.Path(q.filepath).unlink(); print('渲好', name, round(time.time() - t1), '秒', flush=True)
print('搭好', round(time.time() - T0), '秒，', len(S.objects), '件', flush=True); todo = [g for g in LAMPS if not ONLY or g in ONLY]
for i, g in enumerate(todo): shoot(g, (g,), i == 0)
if not ONLY or 'air' in ONLY:                                  # 空气里的光：东西全换成黑的，殿里罩一层薄雾，只开天窗下来的那束和后窗
    for o in S.objects:
        if o.type in ('MESH', 'CURVE') and not o.name.startswith('g_'): o.data.materials.clear(); o.data.materials.append(M['black'])
    M['black'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; f_ = bpy.data.materials.new('fog'); f_.use_nodes = True; t_ = f_.node_tree; t_.nodes.clear(); a = t_.nodes.new('ShaderNodeVolumeScatter'); a.inputs['Density'].default_value = .05; a.inputs['Anisotropy'].default_value = .30; b_ = t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(a.outputs[0], b_.inputs['Volume']); M['fog'] = f_; IDX['fog'] = 200; box('fog', -HALF + .02, HALF - .02, 1.0, BACK - .08, .001, CEIL - .001)
    q.resolution_percentage = 50; y.samples = max(128, samples); y.adaptive_threshold = .01; y.denoising_input_passes = 'RGB'; LAMPS['air'] = [LAMPS['sun'][0]]; LAMPS['sun'] = []; shoot('air', ('air',))
print('出图', out, '共', round(time.time() - T0), '秒')
