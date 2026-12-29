"""自治团活动室：正面看过去的一间屋，壁炉是主光。照宣传片《人们，我们》2:44.5 和家具主题全景。人和线不在里面，网页里钉上去。
用法：art/orgs/autonomy/render.sh room [--shape wide|tall] [--w 像素宽] [--samples 数] [--pass 火,灯,底] [--crop x0,y0,x1,y1（设计稿坐标）] [--noflame] [--mask 0|1 --pass 罩] [--name 名字]
先跑 surfaces.py（料子）和 fire.py（火）。三路光各渲一遍、存成线性的亮度，finish.py 再按比例合，改明暗不用重渲。
坐标照设计卡的像素写（宽窗 1440×900、竖窗 820×1180），100 像素是 1 个单位；墙在 y=0，屋里朝镜头是 -y。
宽的那张画到 -380～1820，网页按窗口宽窄从中间往两边裁。"""
import bpy, math, pathlib, random, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda n, d: A[A.index('--' + n) + 1] if '--' + n in A else d
SHAPE, WPX, SAMPLES = opt('shape', 'wide'), int(opt('w', '1100')), int(opt('samples', '48'))
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/autonomy'; TALL = SHAPE == 'tall'
F = dict(x0=-30, x1=850, y0=20, y1=980, cx=410, floor=880, wain=786, top=62, dx=66, fx=372, tx=512, tw=290, split=300, tex=(-90, 910)) if TALL else dict(x0=-380, x1=1820, y0=20, y1=740, cx=720, floor=646, wain=566, top=62, dx=100, fx=514, tx=900, tw=370, split=420, tex=(-440, 1880))
R = random.Random(11); C = R.uniform; TAU = math.tau
X = lambda x: (x - F['cx']) / 100
Z = lambda y: (F['floor'] - y) / 100
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('用处理器渲', e)
import stuff as K
from stuff import T, beam, bark, block, cloth, disc, ends, glow, grain, lamp, lin, mesh, metal, noise3, plain, rock, sheet, slab, smoothed, spin, stone, tube, wood
FX, W0, W1, wt, tp, split = X(F['fx']), X(F['x0'] - 60), X(F['x1'] + 60), Z(F['wain']), Z(F['top']), X(F['split'])
NOKEY = []                                                                       # 炉子跟前那盏补光不照的：炉子自己和地

# ---------- 料子 ----------
PINE = lambda: wood('松木', '#3b2a1a', '#77583a', '#a98457', worn=.45)
OLD = lambda: wood('旧木板', '#33241a', '#65503d', '#92785c', rough=.74, worn=.4, vary=.42, bump=1.2)
OAK = lambda: wood('橡木', '#372615', '#745534', '#b08a58', rough=.50, worn=.55, vary=.2, wax=.12)
DARK = lambda: wood('深木', '#1d150e', '#3c2d20', '#665039', rough=.60, worn=.5, vary=.25, bump=1.3)
FLOOR = lambda: wood('地板', '#281a10', '#5c4431', '#8f6d4a', rough=.33, worn=.35, dirt=.8, vary=.40, wax=.30)
FIELD = lambda: rock('毛石', '#6b635a', '#a59a8c')
SLATE = lambda: rock('青石', '#3c444b', '#76818a', .34, .35, 0., .62, .45)
IRON = lambda: metal('铁', '#2b2725', '#8d8379', '#4b2b1b')
BRASS = lambda: metal('旧铜', '#8a6230', '#e6bd78', '#4a3218', .34, .22)
OCHRE = lambda: cloth('腰布', '#b8894c', '#6e4e28', repeat=3)


def relief(name, x0, x1, z0, z1, scale, base, step, mat, y=0., cut=None):
    """高低图真的顶成一面起伏的墙。cut(x, z) 是真的地方挖掉"""
    im = bpy.data.images.load(str(K.TEX / f'{name}_高.png')); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[..., 0]; nx, nz = round((x1 - x0) * step), round((z1 - z0) * step); u, v = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, nz + 1)); px, pz = np.clip(u * w - .5, 0, w - 1.001), np.clip(v * h - .5, 0, h - 1.001); i, j = px.astype(int), pz.astype(int); fu, fv = px - i, pz - j; q = (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv; gx, gz = x0 + u * (x1 - x0), z0 + v * (z1 - z0)
    n = np.arange(nz)[:, None] * (nx + 1) + np.arange(nx); f = np.stack([n, n + 1, n + nx + 2, n + nx + 1], -1)
    if cut: f = f[~cut((gx[:-1, :-1] + gx[1:, 1:]) / 2, (gz[:-1, :-1] + gz[1:, 1:]) / 2)]
    return mesh(name, np.stack([gx, y - (q - base) * scale, gz], -1).reshape(-1, 3), f.reshape(-1, 4), mat, uv=np.c_[u.ravel(), v.ravel()])
def mapped(name, rough=None, dist=.06, fine='细', soot=False):
    t = T(name); c = t.picture(name + '_色', t.uv()); c = t.mix(c, '#241a13', t.hollow(.16).ramp(.30, 1.) * .62); return t.done(c, t.picture(name + '_糙', t.uv(), True) if rough is None else rough, t.bump(t.picture(name.replace('墙', '墙' + fine) + '_高' if '墙' in name else name + fine + '_高', t.uv(), True), dist, 1.), spec=.18)


# ---------- 屋子 ----------
WIN = dict(x=X(1230), z=Z(160), r=.50, b=Z(262))                                 # 窗洞：半圆拱，圆心、半径、下沿
in_window = lambda x, z: (np.abs(x - WIN['x']) < WIN['r']) & (z > WIN['b']) & ((z < WIN['z']) | (np.hypot(x - WIN['x'], z - WIN['z']) < WIN['r'])) if not TALL else np.zeros(x.shape, bool)
in_fire = lambda x, z: (np.abs(x - FX) < .86) & (z < 1.08)
FLOORS = []
def shell():
    a, b = (X(v) for v in F['tex']); relief(f'墙_{SHAPE}', a, b, -.2, tp + .7, .30, .05, 90, mapped(f'墙_{SHAPE}'), cut=lambda x, z: in_window(x, z) | in_fire(x, z))
    if not TALL:                                                                  # 只有很宽的窗口才看得到的两头：竖木板墙
        for e, s in ((X(-60), -1), (X(1500), 1)):
            x = e
            while abs(x) < W1 + 1: w = C(.30, .46); beam(x + s * w / 2, -.27 + C(-.012, .012), -.1, w - .014, .16, tp + .6, OLD(), R, 2, .014, .004); x += s * w
            beam(e - s * .02, -.36, -.1, .20, .16, tp + .4, DARK(), R, 2, .02, .008)
    x = W0                                                                        # 左边尖头木板：高低、宽窄、歪正都不一样，每块两颗钉
    while x < FX - 1.26:
        w = C(.34, .48); a = wt + C(-.05, .06); h = w / 2 - .012; tip = C(-.03, .03); n = 7; g = lambda s: C(-.006, .006); pts = [(-h + g(0), 0.)] + [(-h + g(0), (a - .22) * k / n) for k in range(1, n + 1)] + [(tip - .025, a - .012), (tip + .025, a - .008)] + [(h + g(0), (a - .22) * k / n) for k in range(n, 0, -1)] + [(h + g(0), 0.)]
        o = slab(pts, 0, .055, OLD(), .010, 2, (x + w / 2, -.150 - C(0, .02), -.01), (0, C(-.012, .012), 0)); grain(o, 2, R); [spin([(.001, .010), (.012, .008), (.017, 0)], IRON(), (x + w / 2 + C(-.03, .03), -.206 - .016, z), 10, rot=(math.pi / 2, 0, 0)) for z in (wt * .28, wt * .66)]; x += w
    u = FX + 1.20                                                      # 右边的木线脚：一截一截接起来，压着毛石
    while u < W1: w = min(C(2.4, 4.2), W1 - u + .1); beam(u + w / 2, -.17, wt - .10, w - .006, .24, .10, DARK(), R, 0, .016, .005); beam(u + w / 2, -.155, wt - .145, w - .006, .16, .045, DARK(), R, 0, .012, .003); u += w
    y = .12; row = 0                                                              # 地板：一条条，有宽有窄，有翘有沉，缝里黑
    while y > -6.2:
        d = C(.30, .40); u = W0 - C(0, 3)
        while u < W1: w = C(2., 4.4); NOKEY.append(beam(u + w / 2, y - d / 2, -.12 + C(-.006, .004), w - .010, d - .012, .12, FLOOR(), R, 0, .010, .0035, (C(-.006, .006), 0, 0), step=.22, chip=.006)); FLOORS.append(NOKEY[-1]); [NOKEY.append(spin([(.001, .004), (.011, .002), (.013, 0)], IRON(), (u + s, y - d / 2 + q * d * .28, .001), 8)) for s in (.07, w - .07) for q in (-1, 1)]; u += w
        y -= d
    box = block(W1 - W0 + 1, 7.4, .2, .01, 1.); mesh('地下', box[0], box[1], plain('黑', '#0c0705', 1.), at=(0, -3, -.36)); box = block(W1 - W0 + 1, 8, .2, .01, 1.); mesh('天花', box[0], box[1], DARK(), at=(0, -3.3, tp + .62))
    u = W0                                                                        # 贴墙的大梁和一根根往外伸的梁：斧子劈出来的，不直
    while u < W1: w = min(C(4.5, 7), W1 - u + .2); beam(u + w / 2, -.30, tp + C(-.012, .012), w - .008, .52, .38, DARK(), R, 0, .035, .020, rough=.55, chip=.03); u += w
    for u in np.arange(X(F['cx']) - 12.4, 12.5, 2.48):
        beam(u, -1.9, tp + .05, .30, 3.0, .32, OLD(), R, 1, .035, .018, rough=.5, chip=.03); o = slab([(-.11, .20), (.11, .20), (.105, .02), (.07, -.10), (.0, -.17), (-.07, -.10), (-.105, .02)], 0, .20, OLD(), .016, 3, (u, -.545, tp + .0)); grain(o, 2, R); [spin([(.001, .016), (.018, .013), (.022, 0)], OAK(), (u + s, -.745, tp + .10), 12, rot=(math.pi / 2, 0, 0)) for s in (-.05, .05)]


def window():
    """拱窗：石头砌的窗套，墙有厚度，窗在里头；外面天快黑了，正下雪，雪堆在窗脚"""
    x, z, r, b = WIN['x'], WIN['z'], WIN['r'], WIN['b']; st, wd = SLATE(), wood('窗棂', '#4d5358', '#9aa2a6', '#cfd2cf', rough=.55, paint='#93a0ab'); V = [(x + r * 1.01 * math.cos(t), z + r * 1.01 * math.sin(t)) for t in np.linspace(0, math.pi, 33)]; V = [(x + r * 1.01, b)] + V + [(x - r * 1.01, b)]
    n = len(V); v = [(px, y, pz) for y in (-.13, .0, .20, .42) for px, pz in V]; f = [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(3) for i in range(n - 1)]; mesh('窗洞', v, f, rock('窗洞石', '#8d8478', '#bdb1a0'))
    for t0, t1 in zip(np.linspace(0, math.pi, 10)[:-1], np.linspace(0, math.pi, 10)[1:]):          # 一圈楔形石
        g = .012; q = [(rr * math.cos(t), rr * math.sin(t)) for rr, ts in ((r + .005, np.linspace(t0 + g, t1 - g, 5)), (r + .15 + C(-.008, .012), np.linspace(t1 - g * .8, t0 + g * .8, 5))) for t in ts]; slab(q, 0, .15 + C(0, .02), st, .014, 3, (x, -.08, z))
    for s in (-1, 1):
        u = b
        while u < z - .02: h = min(C(.26, .40), z - u); stone(x + s * (r + .078), -.155, u + .004, .15 + C(0, .015), .16, h - .010, st, R, .018, .006, chip=.02); u += h
    stone(x, -.22, b - .13, 1.46, .36, .13, st, R, .022, .008, chip=.03)
    beam(x, .27, b, .052, .05, z + r - b, wd, R, 2, .010, .002); beam(x, .27, z - .02, r * 2, .05, .052, wd, R, 0, .010, .002); [beam(x + s * (r - .022), .28, b, .05, .06, z - b, wd, R, 2, .01, .002) for s in (-1, 1)]; beam(x, .28, b, r * 2, .07, .055, wd, R, 0, .010, .002); tube([(x + (r - .02) * math.cos(t), .28, z + (r - .02) * math.sin(t)) for t in np.linspace(0, math.pi, 30)], .030, wd, 8)
    # 玻璃外面的天：一张算出来的黄昏雪景，越靠窗框霜越厚
    n = 360; yy, xx = np.mgrid[0:n, 0:n] / n; r_ = np.random.default_rng(3); sky = np.array(lin('#5d7ea3')) * (1 - yy[..., None]) + np.array(lin('#b9c6d6')) * yy[..., None]; far = noise3(np.c_[xx.ravel() * 3, yy.ravel() * 0, yy.ravel() * 0], .3, 3, 4).reshape(n, n); hill = 1 / (1 + np.exp((.80 + far * .06 - yy) * 90)); sky = sky * (1 - hill[..., None]) + np.array(lin('#5b6f8a')) * hill[..., None]
    for _ in range(170): a, c, s = r_.uniform(0, 1), r_.uniform(0, 1), r_.choice((.0035, .0055, .010), p=(.6, .3, .1)); sky += np.exp(-((xx - a) ** 2 + (yy - c) ** 2 * .7) / s ** 2)[..., None] * (.55 if s < .008 else .20)
    px, pz = (xx - .5) * 2 * r, (z + r) - yy * (z + r - b); dist = np.minimum.reduce([r - np.abs(px), np.abs(px) + .02, pz - b, np.abs(pz - z) + .02, np.where(pz > z, r - np.hypot(px, pz - z), 9)]); frost = np.exp(-np.maximum(dist, 0) / .055) * (.75 + .5 * noise3(np.c_[px.ravel(), pz.ravel(), px.ravel() * 0], .05, 5, 5).reshape(n, n)); sky = sky * (1 - np.clip(frost, 0, .8)[..., None]) + np.array(lin('#cddbe8')) * np.clip(frost, 0, .8)[..., None]
    im = bpy.data.images.new('窗外', n, n, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; q = np.ones((n, n, 4), np.float32); q[..., :3] = sky[::-1]; im.pixels.foreach_set(q.ravel()); t = T('窗外'); m = t.new('ShaderNodeTexImage'); m.image = im; t.put(m.inputs[0], t.uv()); t.put(t.b.inputs['Base Color'], '#0b0f14'); t.put(t.b.inputs['Roughness'], .15); t.shine(K.S(t, m.outputs[0]), .55, '底'); mesh('窗外', [(x - r, .30, b), (x + r, .30, b), (x + r, .30, z + r), (x - r, .30, z + r)], [(0, 1, 2, 3)], t.m, 0, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    snow = plain('积雪', '#dfe6ee', .9, vary=.02); sheet(lambda u, v: (x - r + u * 2 * r, .255 - v * .03, b + .05 + (1 - v) * (.10 + .06 * np.sin(u * 5 + 1) + .03 * np.sin(u * 13)) * (u * (1 - u) * 4) ** .3), 40, 6, snow, .02)
    lamp('底', 'AREA', (x, -.10, (z + b) / 2 + .1), 46, '#7ea6dc', .85, (x - .9, -4.5, 0), 1.2)


def firebox():
    """炉膛：往里收的砖壁，熏得漆黑，靠火的地方烧得发红；铁架子、烧透的木柴、一堆红炭、灰"""
    a, sp, cr = .76, .60, .97; rise = cr - sp; rr = (a * a + rise * rise) / (2 * rise); top = lambda x: math.sqrt(max(rr * rr - x * x, 0)) - rr + cr; edge = [(-a, 0.)] + [(-a, sp * k / 4) for k in range(1, 5)] + [(x, top(x)) for x in np.linspace(-a, a, 25)[1:-1]] + [(a, sp * k / 4) for k in range(4, 0, -1)] + [(a, 0.)]
    t = T('炉膛砖'); br = t.new('ShaderNodeTexBrick'); q = t.new('ShaderNodeCombineXYZ'); t.put(q.inputs[0], t.x + t.y); t.put(q.inputs[1], t.z); t.put(br.inputs['Vector'], K.S(t, q.outputs[0])); [setattr(br.inputs[k], 'default_value', v) for k, v in (('Scale', 1.), ('Mortar Size', .008), ('Mortar Smooth', .4), ('Brick Width', .27), ('Row Height', .115))]; br.inputs['Color1'].default_value = (*lin('#7b4630'), 1); br.inputs['Color2'].default_value = (*lin('#5a3425'), 1); br.inputs['Mortar'].default_value = (*lin('#4a3c33'), 1); n1, n2 = t.noise(.22, 6, .62, seed=1), t.noise(.04, 5, .6, seed=2); c = t.mix(K.S(t, br.outputs[0]), '#120c09', (t.z.ramp(.10, .72) * .72 + n1 * .20 + .10).clip()); t.done(t.scale(c, 1 + n2 * .14), .92, t.bump(K.S(t, br.outputs[1]) * -1. + n2 * .25 + n1 * .2, .016, 1.), spec=.15)
    ring = lambda y, k: [(FX + px * k, y, pz * (1 - (1 - k) * .5)) for px, pz in edge]; V = ring(-1.07, 1.) + ring(-.93, .985) + ring(-.5, .95) + ring(-.02, .86); m = len(edge); mesh('炉膛', V, [(k * m + i, (k + 1) * m + i, (k + 1) * m + i + 1, k * m + i + 1) for k in range(3) for i in range(m - 1)], t.m, 30); mesh('炉背', ring(-.02, .87), [tuple(range(m))], t.m, 0)
    ash = plain('灰', '#57504a', 1., vary=.18); sheet(lambda u, v: (FX - .78 + u * 1.56, -.02 - v * 1.02, .05 + .030 * np.sin(u * 9 + v * 4) * np.sin(v * 7) + .045 * np.exp(-((u - .5) / .3) ** 2 - ((v - .45) / .3) ** 2)), 50, 34, ash, 0)
    # 木柴：黑炭皮，裂缝里透红
    t = T('烧着的柴'); long = t.noise(.09, 7, .62, (.25, 1, 1), 1, .5); vein = t.noise(.075, 5, .62, (.42, 1, 1), 3, .8); net = 1 - t.math('ABSOLUTE', vein).ramp(.0, .16); fine = t.noise(.025, 4, .6, seed=4); hot = (net * (t.noise(.20, 4, .55, seed=5) * .9 + .30).clip() * (.55 - t.nz * .75).clip() * 1.25).clip(); c = t.mix('#1a1310', '#4b382c', (long * .4 + .35).clip()); c = t.mix(c, '#8f8780', (t.nz.ramp(.3, 1.) * (fine * .5 + .25).clip() * .6)); t.done(c, .95, t.bump(long * .6 - net * .8 + fine * .2, .025, 1.), spec=.1); e = t.new('ShaderNodeValToRGB'); e.color_ramp.elements[0].color = (*lin('#a01c04'), 1); e.color_ramp.elements[1].color = (*lin('#ffa040'), 1); t.put(e.inputs[0], hot); st = t.b.inputs['Emission Strength']; g = t.math('MULTIPLY', hot, 1.); k = g.k.node; t.put(t.b.inputs['Emission Color'], K.S(t, e.outputs[0])); t.put(st, g); K.LAMPS.append(('火', k.inputs[1], 4.2)); fired = t.m
    for px, py, pz, L, rad, ry, rz in ((-.02, -.64, .155, 1.10, .075, .02, .03), (.06, -.40, .165, 1.16, .085, -.03, -.05), (-.10, -.22, .17, 1.0, .08, .04, .02), (-.14, -.54, .270, .90, .066, -.17, .20), (.20, -.40, .280, .82, .062, .20, -.24), (-.30, -.70, .215, .46, .040, .34, -.30), (.34, -.69, .205, .40, .036, -.30, .42)):
        o = spin([(.004, 0)] + [(rad * (.94 + .06 * math.sin(k * 2.1)), L * k / 11) for k in range(12)] + [(.004, L)], fired, (0, 0, 0), 30, .022, .13, R.randrange(99), smooth=60); o.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -L / 2))); o.location = (FX + px, py, pz); o.rotation_euler = (0, math.pi / 2 + ry, rz)
    t = T('炭'); n = t.noise(.045, 4, .6, seed=1); h = (n * .55 + (t.isle - .62) * 1.3 + .30 - t.nz * .42).clip(); t.done(t.mix('#0f0b09', '#6d665f', t.nz.ramp(.35, 1.) * .5), .95, t.bump(n, .01, .8), spec=.1); e = t.new('ShaderNodeValToRGB'); e.color_ramp.elements[0].color = (*lin('#7a1202'), 1); e.color_ramp.elements[1].color = (*lin('#ff7a22'), 1); t.put(e.inputs[0], h); g = t.math('MULTIPLY', h, 1.); t.put(t.b.inputs['Emission Color'], K.S(t, e.outputs[0])); t.put(t.b.inputs['Emission Strength'], g); K.LAMPS.append(('火', g.k.node.inputs[1], 3.6)); V, Q = [], []
    for i in range(620): u = R.gauss(0, .22); py = -.50 + R.gauss(0, .15); s = .010 + .034 * R.random() ** 2.4; b, f = block(s * C(.8, 1.5), s * C(.8, 1.4), s, s * .3, 1., s * .22, i, s); a_ = C(0, 6.28); b = np.c_[b[:, 0] * math.cos(a_) - b[:, 1] * math.sin(a_), b[:, 0] * math.sin(a_) + b[:, 1] * math.cos(a_), b[:, 2]] + (FX + max(-.56, min(.56, u)), max(-.88, py), .050 + .060 * math.exp(-(u / .3) ** 2) * C(.2, 1.)); Q.append(f + sum(map(len, V))); V.append(b)
    mesh('红炭', np.vstack(V), np.vstack(Q), t.m, 40)
    ir = IRON()                                                                   # 柴架：两根立柱带圆头，横杆挡着柴
    for s in (-1, 1): spin([(.026, 0), (.030, .02), (.018, .05), (.017, .30), (.026, .315), (.016, .335), (.034, .365), (.040, .395), (.030, .430), (.001, .44)], BRASS(), (FX + s * .50, -.86, .045), 20); tube([(FX + s * .50, -.86, .10), (FX + s * .50, -.12, .10)], .018, ir, 8)
    tube([(FX - .50, -.86, .27), (FX + .50, -.86, .27)], .012, ir, 8)
    tube(smoothed([(FX + px * .985, -1.085, pz * .985 + .004) for px, pz in edge], 3), .024, BRASS(), 10)          # 炉口一圈铜边，官方那扇炉门的颜色
    if '--mask' in A:                                                             # 只要火那一层没被柴、柱子、横杆挡住的地方：前一层 0，后一层 1
        w, h = np.load(K.TEX / '火_定格.npz')['size']; y, dx, zz = ((-.60, 0., .02), (-.30, .10, .05))[int(opt('mask', '0'))]; mesh('罩', [(FX - w / 2 + dx, y, zz), (FX + w / 2 + dx, y, zz), (FX + w / 2 + dx, y, zz + h), (FX - w / 2 + dx, y, zz + h)], [(0, 1, 2, 3)], glow('罩', '#ffffff', 1., '罩'), 0)
    elif '--noflame' not in A:
        d = np.load(K.TEX / '火_定格.npz'); w, h = d['size']
        for i, (y, dx, zz) in enumerate(((-.60, 0., .02), (-.30, .10, .05))):
            c, al = d['colour'][i], d['alpha'][i]; n = c.shape; im = bpy.data.images.new(f'火{i}', n[1], n[0], float_buffer=True, alpha=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; q = np.dstack([c, al])[::-1]; q = q[:, ::-1] if i else q; im.pixels.foreach_set(q.astype(np.float32).ravel()); m = bpy.data.materials.new(f'火{i}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new; tx = N('ShaderNodeTexImage'); tx.image = im; tx.extension = 'CLIP'; em, tr, ad, out = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeAddShader'), N('ShaderNodeOutputMaterial'); mix = N('ShaderNodeMath'); mix.operation = 'SUBTRACT'; mix.inputs[0].default_value = 1; L(tx.outputs[1], mix.inputs[1]); L(tx.outputs[0], em.inputs[0]); L(mix.outputs[0], tr.inputs[0]); L(em.outputs[0], ad.inputs[0]); L(tr.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs[0]); K.LAMPS.append(('火', em.inputs[1], (1.0, .55)[i])); mesh(f'火{i}', [(FX - w / 2 + dx, y, zz), (FX + w / 2 + dx, y, zz), (FX + w / 2 + dx, y, zz + h), (FX - w / 2 + dx, y, zz + h)], [(0, 1, 2, 3)], m, 0, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
def hearth():
    n0 = set(bpy.data.objects); w, h = 2.46, 1.32; pad = .06; a, sp, cr = .76, .60, .97; rise = cr - sp; rr = (a * a + rise * rise) / (2 * rise); hole = lambda x, z: (np.abs(x - FX) < a) & (z < np.where(np.abs(x - FX) < a, np.sqrt(np.maximum(rr * rr - (x - FX) ** 2, 0)) - rr + cr, 0)); m = mapped('炉面', .86, .04); relief('炉面', FX - w / 2 - pad, FX + w / 2 + pad, 0, h + pad, .20, .05, 150, m, -.98, hole)
    for s in (-1, 1): o = relief('炉面', -.98, 0, 0, h + pad, .16, .05, 90, m); o.rotation_euler = (0, 0, s * math.pi / 2); o.location = (FX + s * (w / 2 + .055), 0, 0); o.location.y = 0 if s > 0 else -.98          # 两侧
    firebox(); sl = SLATE()
    stone(FX, -.57, h, w + .24, 1.20, .13, sl, R, .022, .010, chip=.045); stone(FX, -.55, h - .055, w + .10, 1.10, .055, sl, R, .015, .006, chip=.02)          # 炉台：一整块青石，边上磕过
    u = FX - 1.42
    for w_ in (.92, 1.04, .88): stone(u + w_ / 2, -1.52, -.01, w_ - .014, .92, .075 + C(-.004, .006), rock('炉前石', '#4d443c', '#8a7d6e', .3, .7, .22, .60, .4), R, .02, .007, chip=.03); u += w_          # 炉前三块石板
    b = h + .13; paper = plain('书页', '#cbb893', .9, vary=.10)
    for i, (c1, w_, t_, dx, a_) in enumerate((('#5b3a26', .58, .070, 0, .03), ('#33474f', .52, .055, -.02, -.09), ('#7a6536', .46, .052, .03, .12))):
        z = b + (0, .070, .125)[i]; cv = T('书' + str(i)); n = cv.noise(.05, 5, .6); cv.done(cv.mix(cv.scale(c1, 1 + n * .10), cv.scale(c1, 1.9), cv.edge(.012) * .55), .55, cv.bump(n, .004, .6), spec=.4); at, ro = (FX - .72 + dx, -.72, z), (0, 0, a_)
        v, f = block(w_ - .03, .36, t_ - .018, .004, .06, .0015, i); mesh('书页', v + (0, 0, .009), f, paper, 30, at, ro); [mesh('书皮', v, f, cv.m, 40, (at[0], at[1], z + q), ro) for q in (0, t_ - .009) for v, f in (block(w_, .38, .009, .004, .1, .001, i),)]; o = spin([(t_ / 2, 0), (t_ / 2, .38)], cv.m, (0, 0, 0), 20); o.scale = (.5, 1, 1); o.rotation_euler = (math.pi / 2, 0, a_); o.location = (at[0] - math.cos(a_) * w_ / 2 - math.sin(a_) * .19 * -1, at[1] + .19, z + t_ / 2)
    box_(FX + .02, -.62, b, .50, .34, .19, OAK())
    run = cloth('台布', '#b08f56', '#5f4a28', '台布', repeat=1.); x0, x1 = FX + .56, FX + 1.08
    def drape(u, v): s = v * 1.36; dn = np.maximum(s - .94, 0); y = -.24 - np.minimum(s, .94) - .012 * np.sin(np.clip(dn * 30, 0, 1.57)) - dn * .02 - .010 * np.sin(u * 17 + 1) * np.clip(dn * 5, 0, 1); return x0 + (x1 - x0) * u + .01 * np.sin(v * 9), y, b + .012 - dn + .004 * np.sin(u * 9) * np.sin(v * 14)
    sheet(drape, 40, 70, run, .010, (1, 2.2)); fringe(x0, x1, -1.205, b - .405, .06, '#b08f56', 44)
    lit = [o for o in bpy.data.objects if o not in n0]; NOKEY.extend(lit)
def box_(x, y, z, w, d, h, m):
    """小木盒：四面板、盖子、铁合页"""
    beam(x, y, z, w, d, h * .74, m, R, 0, .010, .003, chip=.01); beam(x, y, z + h * .76, w + .022, d + .022, h * .24, m, R, 0, .014, .003, chip=.012); [beam(x + s * w * .30, y - d / 2 - .008, z + h * .42, .030, .012, h * .56, IRON(), R, 2, .003, .001) for s in (-1, 1)]; beam(x, y - d / 2 - .012, z + h * .52, .05, .014, h * .26, BRASS(), R, 2, .005, .001)
def fringe(x0, x1, y, z, long, colour, n, spread=.004):
    m = cloth('穗' + colour, colour, '#4a3b22', repeat=6); [tube([(x0 + (x1 - x0) * (i + .5) / n, y, z), (x0 + (x1 - x0) * (i + .5) / n + C(-1, 1) * spread, y - C(0, .012), z - long * .5), (x0 + (x1 - x0) * (i + .5) / n + C(-2, 2) * spread, y - C(0, .008), z - long * C(.8, 1.1))], (.0052, .0046, .0030), m, 5) for i in range(n)]


# ---------- 木雕 ----------
def bow(at, k, turn, mat, sx):
    """腰侧的蝴蝶结：两只布圈、两条垂下来的尾巴、中间一个结。布圈是鼓的，有褶"""
    def loop(side, up):
        def f(u, v): g = np.sin(np.pi * u) ** .85; a = 30 * g; w = (3.2 + 13.5 * np.sin(np.pi * u) ** 1.3) * (v - .5) * 2; c = 7.5 * np.sin(2 * np.pi * u) + 1.7 * np.sin(v * 13 + u * 5) * g; return side * a * math.cos(up) - w * math.sin(up) * side, c, a * math.sin(up) + w * math.cos(up)
        return f
    def tail(side, lean):
        def f(u, v): s = 34 * v; w = (3.2 + 7.0 * v ** .8) * (u - .5) * 2; return side * (s * math.sin(lean) + w * math.cos(lean)) + 1.6 * np.sin(v * 6), -2 - 3.0 * np.sin(v * 5 + side) - 1.3 * np.sin(u * 9) * v, -s * math.cos(lean) + w * math.sin(lean) * .8 + np.abs(u - .5) * 5 * v
        return f
    root = bpy.data.objects.new('结', None); S.collection.objects.link(root); parts = [sheet(loop(1, .35), 26, 12, mat, 1.1, (.5, .3)), sheet(loop(-1, .28), 26, 12, mat, 1.1, (.5, .3)), sheet(tail(1, .42), 10, 22, mat, 1.0, (.2, .5)), sheet(tail(-1, .16), 10, 22, mat, 1.0, (.2, .5))]; v, f = block(9, 8, 11, 3.6, 2., .7, 3, 4); parts.append(mesh('结头', v - (0, 3, 5.5), f, mat, 60, uv=v[:, [0, 2]] / 60))
    for o in parts: o.parent = root
    root.location = at; root.scale = (k,) * 3; root.rotation_euler = (0, turn, .35 * sx)
def bear(x, base, h, y, face=0.):
    """套娃样子的木雕：一条轮廓线转一圈，面上看得见刻刀的平面；漆亮，刻口露木色；腰上缠布，侧边一个蝴蝶结"""
    k = h / 200; prof = [(.4, 0), (44, 0), (55, 3), (60, 10), (62.5, 13), (64, 22), (65, 42), (61, 72), (58, 98), (56, 118), (50, 142), (40, 165), (27, 180), (13, 187), (.3, 189)]; P = smoothed(prof, 6); P[:, 0] = np.maximum(P[:, 0], .2); P[:, 1] = np.maximum(P[:, 1], 0); seed = R.randrange(999)
    if '熊漆' not in K.KEEP:
        for key, img in (('熊漆', True), ('耳漆', False)):
            t = T(key); fine, big = t.noise(.03, 5, .6, seed=1), t.noise(.30, 5, .6, seed=2); c = t.picture('熊_色', t.uv(), extend='EXTEND') if img else t.scale('#5f443a', 1 + fine * .10); c = t.scale(c, 1 + big * .07); c = t.mix(c, '#9a6a4c', t.edge(.02) * .4); c = t.mix(c, '#140b09', t.hollow(.14).ramp(.25, .95) * .65); K.KEEP[key] = t.done(c, t.picture('熊_糙', t.uv(), True, 'EXTEND') if img else .36, t.bump(t.picture('熊_高', t.uv(), True, 'EXTEND') if img else fine, .030 if img else .006, .9), spec=.45, Coat_Weight=.45, Coat_Roughness=.16)
        plain('耳里', '#c4a67c', .6, vary=.12)
    turn = face; o = spin(P * k, K.KEEP['熊漆'], (x, y, base), 96, .55 * k, 26 * k, seed, (0, 0, turn), 180); me = o.data; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)[vi]; me.uv_layers['面'].data.foreach_set('uv', np.c_[.5 + co[:, 0] / k / 140, co[:, 2] / k / 200].astype(np.float32).ravel()); at = lambda a, b, c: (x + (a * math.cos(turn) - b * math.sin(turn)) * k, y + (a * math.sin(turn) + b * math.cos(turn)) * k, base + c * k)
    for s in (-1, 1):
        for r, m, dy, sc in ((17, K.KEEP['耳漆'], 2, (1, .60, 1)), (10.5, plain('耳里', ''), -6.5, (1, .45, 1))): v, f = block(2 * r * k, 2 * r * k, 2 * r * k, r * k * .999, r * k * .3, .3 * k, seed + s, 9 * k); mesh('耳', v - (0, 0, r * k), f, m, 180, at(s * 39, dy, 172)).scale = sc
    m = OCHRE(); spin([(58 * k, 92 * k), (60.8 * k, 94.5 * k), (61.4 * k, 99 * k), (60.4 * k, 103.5 * k), (57.4 * k, 107 * k)], m, (x, y, base), 80, .5 * k, 8 * k, seed, ribs=lambda a, z: .55 * k * np.sin(a * 21 + z / k * .8), smooth=180); sx = 1 if x > X(F['dx'] + 60) else -1; bow(at(sx * 57, -30, 99), k * (1.02 if h < 1 else .86), C(-.12, .12), m, sx)


# ---------- 家具 ----------
def candle(x, y, z, h, r=.05):
    t = T('蜡') if '蜡' not in K.KEEP else None
    if t: t.done('#ead9b0', .42, t.bump(t.noise(.03, 3), .004, .5), spec=.4, Subsurface_Weight=.55, Subsurface_Radius=(.10, .05, .02), Subsurface_Scale=.5); K.KEEP['蜡'] = t.m
    seed = R.randrange(99); w = K.KEEP['蜡']; drip = lambda a, b: r * .10 * np.maximum(np.sin(a * 3 + seed), 0) ** 4 * np.clip(b / h, 0, 1); spin([(r * 1.25, 0), (r * 1.10, .012), (r, .03), (r * .98, h * .5), (r * .98, h - .02), (r * .90, h), (r * .72, h - .012), (.001, h - .018)], w, (x, y, z), 32, r * .10, .06, seed, ribs=drip, smooth=180)
    for i in range(3): a = -1.57 + C(-1.1, 1.1); L = h * C(.25, .7); tube([(x + r * 1.0 * math.cos(a), y + r * 1.0 * math.sin(a), z + h - .004), (x + r * 1.05 * math.cos(a), y + r * 1.05 * math.sin(a), z + h - L * .5), (x + r * 1.06 * math.cos(a), y + r * 1.06 * math.sin(a), z + h - L)], (r * .10, r * .13, r * .20), w, 8)
    tube([(x, y, z + h - .02), (x + .003, y, z + h + .03)], .004, plain('烛芯', '#1a120c'), 6)
    if '烛火' not in K.KEEP: t = T('烛火'); c = t.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; e[0].color, e[1].color = (*lin('#ff8a24'), 1), (*lin('#ffdf9c'), 1); t.put(c.inputs[0], t.split(t.uv())[1] * 9.); t.shine(K.S(t, c.outputs[0]), 9., '灯'); t.done('#000000', 1.); K.KEEP['烛火'] = t.m
    spin([(.001, 0), (.012, .012), (.0165, .032), (.013, .060), (.005, .090), (.001, .112)], K.KEEP['烛火'], (x, y, z + h + .012), 16); lamp('灯', 'POINT', (x, y - .03, z + h + .12), 9., '#ffb266', .03)
def table(x, w, y):
    top = Z(y); yy = -1.18; L = w / 100; m = OAK(); d = 1.16
    for q, dw in ((-.29, .575), (.29, .575)): beam(X(x) + L / 2 + C(-.02, .02), yy + q, top - .18 + C(-.004, .004), L, dw, .18, m, R, 0, .030, .012, rough=.4, chip=.05)
    beam(X(x) + L / 2, yy, top - .245, L - .5, .8, .07, DARK(), R, 0, .01, .004)
    c = X(x + 52); bk, en = bark('树皮', '#38281c', '#7d654b'), ends('树桩断面', '#6f4c2c', '#c79c66', '#3a291c'); spin([(.30, 0), (.275, .05), (.25, top * .4), (.255, top - .22)], bk, (c, yy, 0), 90, .018, .14, 5, ribs=lambda a, z: .014 * np.sin(a * 13 + np.sin(z * 9)) + .010 * np.sin(a * 29 + z * 3), smooth=180)
    br, x0, z = rock('墩砖', '#6e6153', '#a3927c', .25, .4), X(x + w - 104), 0.
    for r_ in range(3):                                                           # 右边那条腿是砖石垒的
        u = -.42; hh = (top - .19) / 3
        while u < .40: bw = min(C(.20, .34), .42 - u); bw = .42 - u if .42 - u - bw < .10 else bw; stone(x0 + u + bw / 2, yy, z + .004, bw - .014, .80, hh - .010, br, R, .022, .008, chip=.03); u += bw
        z += hh
    q = plain('砖缝', '#7d705f', 1.); v, f = block(.80, .76, top - .20, .01, .3); mesh('砖缝', v, f, q, at=(x0, yy, 0))
    # 桌布：从桌面搭下来，折过桌沿往下垂，有褶，有穗
    a, b = X(x + 74), X(x + 74 + w * .49); yel = cloth('黄布', '#dbb466', '#a07f42', repeat=2.2); front = yy - d / 2 - .012
    def over(u, v): s = v * 1.52; dn = np.maximum(s - 1.15, 0); g = np.clip(dn * 4, 0, 1); return a + (b - a) * (u + (.012 * np.sin(v * 7)) * g), yy + d / 2 - np.minimum(s, 1.15) - .022 * np.sin(np.clip(dn * 26, 0, 1.57)) - g * (.030 * np.sin(u * 17 + .6 + 1.4 * np.sin(u * 5)) + .012 * np.sin(u * 39 + 2) + .018) - dn * .02, top + .012 + .006 * np.sin(u * 5) * np.sin(v * 8) - dn + g * .008 * np.sin(u * 11)
    sheet(over, 110, 90, yel, .012, (3.2, 3.0)); fringe(a, b, front - .045, top - .345, .055, '#dbb466', 90)
    sheet(lambda u, v: (a + .42 + u * .92, yy + .22 - v * .62, top + .026 + .004 * np.sin(u * 8)), 30, 20, cloth('桌旗', '#b98a4a', '#6b4a26', '桌旗'), .008, (1, 1))
    bear(X(x + 92), top + .012, .78, yy + .02)
    br_ = BRASS(); [spin([(.001, .012), (.088, .010), (.105, .030), (.110, .030), (.092, .0), (.001, 0)], br_, (X(x + p_), yy - .16 - e, top + .030), 36) for p_, e in ((190, 0), (213, .10))]; candle(X(x + 190), yy - .16, top + .038, .34); candle(X(x + 213), yy - .26, top + .038, .22)
    px, py = X(x + 268 * w / 370), yy - .16; gl = plain('盘', '#d9cdb6', .22, .5, .04, Coat_Weight=.6, Coat_Roughness=.08); spin([(.001, .010), (.17, .010), (.235, .022), (.30, .050), (.305, .046), (.24, .012), (.18, 0), (.001, 0)], gl, (px, py, top + .004), 64, smooth=180)
    t = T('饼'); n1, n2 = t.noise(.05, 6, .62, seed=1), t.noise(.018, 4, .6, seed=2); c = t.mix('#a8642a', '#dba05a', (n1 * .35 + .5).clip()); c = t.mix(c, '#7a3f18', t.edge(.02) * .55); t.done(t.mix(c, '#5a2f14', n2.ramp(.8, 1.5) * .7), .78, t.bump(n1 * .6 + n2 * .4, .012, 1.), spec=.25)
    for i in range(9):
        ly = i // 4; a_ = i * 2.1; rr = (.125, .085, .0)[ly]; v, f = block(.17, .135, .036, .017, .02, .005, i, .05); s = np.hypot(v[:, 0] / .085, v[:, 1] / .0675); v[:, :2] *= (1 / np.maximum(1, s * .96))[:, None]; mesh('饼', v, f, t.m, 180, (px + rr * math.cos(a_), py + rr * .75 * math.sin(a_), top + .030 + ly * .036 + i * .002), (C(-.14, .14), C(-.14, .14), C(0, 3)))
    if w > 320:                                                                   # 蜂蜜罐：玻璃里头真的装着蜜，布盖子扎着绳
        jx, jy = X(x + 330), yy - .12; t = T('蜜'); t.done('#d08a22', .10, spec=.5, Transmission_Weight=.75, IOR=1.45, Subsurface_Weight=0.); honey = t.m; t = T('玻璃'); t.done('#fbf3e2', .03, spec=.5, Transmission_Weight=1., IOR=1.25); gls = t.m; spin([(.001, .008), (.125, .010), (.146, .04), (.148, .17), (.130, .205), (.001, .207)], honey, (jx, jy, top), 48, smooth=180); spin([(.001, 0), (.13, 0), (.153, .025), (.156, .18), (.132, .225), (.126, .245), (.130, .26)], gls, (jx, jy, top), 48, smooth=180); lin_ = cloth('罐布', '#cdbb92', '#7a6844', repeat=4); spin([(.001, .288), (.10, .284), (.136, .270), (.140, .246), (.146, .232), (.168, .205)], lin_, (jx, jy, top), 72, .004, .05, 3, ribs=lambda a, z: .013 * np.sin(a * 15) * np.clip((.285 - z) / .06, 0, 1.2), smooth=180); tube([(jx + .147 * math.cos(a), jy + .147 * math.sin(a), top + .238) for a in np.linspace(0, TAU, 40)], .006, plain('麻绳', '#8a6d42', .95), 7, 60, 2)
        lamp('灯', 'POINT', (jx + .02, jy + .06, top + .11), .10, '#ffb040', .05)
def bench(x):
    """蓝漆凳：漆磨掉的地方露木头，凳面中间坐得有点塌"""
    m = wood('蓝凳', '#3a2a1c', '#7c5f43', '#a98a65', rough=.6, vary=.10, paint='#5f7d92'); y = -2.0; beam(X(x), y, .405, 1.10, .44, .085, m, R, 0, .026, .005, sag=.018, chip=.03); [beam(X(x) + s * .36, y, .33, .07, .38, .08, m, R, 1, .012, .003) for s in (-1, 1)]; [beam(X(x) + s * .40, y + e * .14, -.005, .085, .080, .42, m, R, 2, .014, .003, (e * .13, s * -.16, 0), chip=.014) for s in (-1, 1) for e in (-1, 1)]; beam(X(x), y, .165, .70, .045, .050, m, R, 0, .012, .003)
def rug(x0, x1):
    """羊毛毯：一簇簇弯着的毛，朝向一片片不同"""
    r = np.random.default_rng(3); cx, a, cy, b = (X(x0) + X(x1)) / 2, (X(x1) - X(x0)) / 2, -2.05, .98; n = 62000 if WPX > 2000 else 34000; t = r.uniform(0, TAU, n * 2); q = np.sqrt(r.random(n * 2)); u, v = r.uniform(-1.06, 1.06, n * 2), r.uniform(-1.08, 1.08, n * 2); wob = noise3(np.c_[u * a * 1.0, v * b, u * 0], .35, 2, 4) * .07; ok = (np.abs(u) ** 5 + np.abs(v) ** 5 < 1 + wob); u, v = u[ok][:n], v[ok][:n]; n = len(u); x, y = cx + u * a, cy + v * b; p = np.c_[x, y, x * 0]; ang = noise3(p, .55, 5, 3) * 3.6 + r.normal(0, .5, n); lean = .030 + .022 * r.random(n); h = .050 * r.uniform(.6, 1.35, n) * (1 + .35 * noise3(p, .3, 6, 3)); s = r.uniform(0, math.pi, n); w = r.uniform(.0040, .0085, n); V = []
    for f in (0, .4, .75, 1.): c = np.c_[x + np.cos(ang) * lean * f ** 1.7, y + np.sin(ang) * lean * f ** 1.7, .008 + h * (f - .30 * f ** 2)]; e = (w * (1 - .72 * f))[:, None] * np.c_[np.cos(s), np.sin(s), s * 0]; V += [c - e, c + e]
    V = np.stack(V, 1).reshape(-1, 3); i = np.arange(n)[:, None] * 8; Q = np.stack([i + np.array(q) for q in ((0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6))], 1).reshape(-1, 4); t = T('羊毛'); c = t.mix('#9c8a6c', '#ded0b2', (t.isle * .55 + t.noise(.5, 4, .55, seed=2) * .22 + .28 + t.z * 5).clip()); mesh('毛毯', V, Q, t.done(c, .95, spec=.12, Sheen_Weight=.4, Sheen_Roughness=.4), 180)
    th = np.linspace(0, TAU, 121)[:-1]; e = lambda c: np.sign(c) * np.abs(c) ** .4; mesh('毯底', np.c_[cx + a * .985 * e(np.cos(th)), cy + b * .985 * e(np.sin(th)), th * 0 + .010], [tuple(range(120))], plain('毯底', '#8f7d60', 1.), 0)
def lantern(x, y):
    """马灯：顶上的铁盖、玻璃罩里真的点着灯芯、提梁，麻绳吊在梁上"""
    ir, c = IRON(), (X(x), -.62, Z(y)); P = lambda q: spin(q, ir, c, 40, smooth=40); P([(.001, 0), (.19, 0), (.205, .015), (.205, .045), (.15, .070), (.13, .085), (.001, .085)]); P([(.001, .56), (.030, .555), (.045, .52), (.095, .495), (.10, .47), (.150, .445), (.165, .41), (.155, .395), (.120, .40), (.001, .40)]); [tube([(c[0] + .150 * math.cos(a), c[1] + .150 * math.sin(a), c[2] + z) for z in (.05, .20, .42)], .0085, ir, 8) for a in (.55, 2.59, 3.69, 5.73)]; [tube([(c[0] + .158 * math.cos(a), c[1] + .158 * math.sin(a), c[2] + z) for a in np.linspace(0, TAU, 36)], .0055, ir, 6) for z in (.17, .31)]
    t = T('灯罩'); fz = t.z - c[2]; q = t.math('EXPONENT', ((fz - .20) * (fz - .20) * -42.)); face = t.new('ShaderNodeLayerWeight'); face.inputs[0].default_value = .35; t.shine('#ffd48c', 1., '灯'); st = t.b.inputs['Emission Strength']; K.LAMPS.pop(); g = (q * 1.0 + .22) * (1 - K.S(t, face.outputs[1]) * .45); k = t.math('MULTIPLY', g, 1.); t.put(st, k); K.LAMPS.append(('灯', k.k.node.inputs[1], 2.6)); spin([(.105, .085), (.130, .13), (.137, .20), (.128, .29), (.105, .40)], t.done('#c9b48c', .08, spec=.6), c, 40, smooth=180)
    tube([(c[0] + .17 * math.cos(a), c[1], c[2] + .46 + .30 * math.sin(a)) for a in np.linspace(-.12, math.pi + .12, 24)], .008, ir, 8); tube([(c[0], c[1], z) for z in np.linspace(c[2] + .755, tp + .1, 60)], .020, plain('麻绳', '#8a6d42', .95), 14, 42, 3); [tube([(c[0] + .024 * math.cos(a), c[1] + .024 * math.sin(a), c[2] + .80 + e + .006 * math.sin(a)) for a in np.linspace(0, TAU, 16)], .011, plain('麻绳', ''), 7) for e in (0, .022, .044)]
    lamp('灯', 'POINT', (c[0], c[1] - .30, c[2] + .22), 74, '#ffbe74', .14)
def patches(q):
    """三块织毯：上沿缝在一根小木棍上，木棍搭在两颗铁钉上；下沿留着穗"""
    for i, (x, y, w, h) in enumerate(q):
        m = cloth(f'墙贴{i}', '#c2a372', '#5a452c', f'墙贴{i}'); ph = C(0, 6); a = C(-.012, .012); root = bpy.data.objects.new('墙贴', None); S.collection.objects.link(root); old = set(bpy.data.objects); W, H = w / 100, h / 100
        sheet(lambda u, v: ((u - .5) * W + .006 * np.sin(v * 7 + ph) * (1 - v), -.165 - (1 - v) * (.012 + .012 * np.sin(u * 9 + ph)) - .006 * np.sin(u * 21 + ph), -H * (1 - v) + .004 * np.sin(u * 13) * (1 - v)), 40, 44, m, .012, (1, 1)); fringe(-W / 2 + .01, W / 2 - .01, -.183, -H + .004, .050, ('#b0926a', '#b99e70', '#8a6c46')[i], round(W * 62)); tube([(-W / 2 - .035, -.172, .004), (W / 2 + .035, -.172, .004)], .013, OAK(), 10); [spin([(.016, 0), (.017, .008), (.001, .014)], IRON(), (s * (W / 2 + .012), -.196, .020), 10, rot=(math.pi / 2, 0, 0)) for s in (-1, 1)]; [tube([(s * (W / 2 + .012), -.10, .020), (s * (W / 2 + .012), -.20, .020)], .006, IRON(), 6) for s in (-1, 1)]
        for o in set(bpy.data.objects) - old: o.parent = root
        root.location = (X(x) + W / 2, 0, Z(y)); root.rotation_euler = (0, a, 0)
def guitar(x):
    """靠墙立着的电吉他：深褐到琥珀的渐变漆、白护板、六根弦。底脚着地，琴头搭在墙上"""
    k = .86; at, rot = (X(x), -.66, .006), (-.345, .085, 0); P = smoothed([(.0, .0), (.17, .015), (.27, .13), (.245, .28), (.205, .36), (.235, .49), (.215, .60), (.115, .635), (.065, .53), (-.065, .52), (-.11, .64), (-.225, .66), (-.245, .52), (-.205, .37), (-.235, .27), (-.275, .14), (-.18, .02)], 6, True) * k; g = lambda pts, y, d, m, b=.006, s=2: slab([tuple(p) for p in pts], y, d, m, b, s, at, rot)
    t = T('琴漆'); tc = t.split(K.S(t, t.new('ShaderNodeTexCoord').outputs['Object'])); d = t.math('SQRT', (tc[0] * 3.9) * (tc[0] * 3.9) + ((tc[2] - .30) * 2.95) * ((tc[2] - .30) * 2.95)); q = t.new('ShaderNodeValToRGB'); e = q.color_ramp.elements; e[0].position, e[1].position = .28, 1.02; e[0].color, e[1].color = (*lin('#cc9440'), 1), (*lin('#140d09'), 1); m = e.new(.66); m.color = (*lin('#5e3a1a'), 1); t.put(q.inputs[0], d + t.noise(.05, 5, .6, (1, 1, .12)) * .03); lac = t.done(K.S(t, q.outputs[0]), .16, spec=.5, Coat_Weight=.8, Coat_Roughness=.06); g(P, 0, .075, lac, .020, 4)
    pg = plain('护板', '#e4dccb', .30, .5, .03); g(smoothed([(-.10, .17), (.06, .12), (.135, .15), (.14, .30), (.115, .42), (.135, .50), (.06, .50), (.03, .47), (-.035, .47), (-.085, .53), (-.135, .50), (-.10, .40), (-.075, .30)], 4, True) * k, -.075, .006, pg, .002); nk = wood('琴颈', '#6d4a27', '#b98850', '#dcb27a', rough=.35, wax=.3); o = g([(-.034 * k, .48 * k), (.034 * k, .48 * k), (.027 * k, 1.42 * k), (-.027 * k, 1.42 * k)], -.07, .038, nk, .008); grain(o, 2, R); o = g(smoothed([(-.028, 1.41), (.028, 1.41), (.05, 1.47), (.075, 1.60), (.05, 1.68), (.0, 1.675), (-.035, 1.60), (-.05, 1.50)], 5, True) * k, -.070, .032, nk, .006); grain(o, 2, R)
    ir, ch = plain('拾音', '#e9e2d2', .35), metal('镀铬', '#8f8c88', '#e8e4dc', '#4b4038', .18, .10, 1.); [g([(-.055 * k, z * k), (.055 * k, z * k), (.055 * k, (z + .032) * k), (-.055 * k, (z + .032) * k)], -.080, .012, ir, .004) for z in (.20, .29, .38)]; g([(-.06 * k, .115 * k), (.06 * k, .115 * k), (.06 * k, .150 * k), (-.06 * k, .150 * k)], -.080, .016, ch, .004); [g([(-.0285 * k, z * k), (.0285 * k, z * k), (.0285 * k, (z + .004) * k), (-.0285 * k, (z + .004) * k)], -.107, .004, ch, 0) for z in [.50 + .90 * (1 - 2 ** (-i / 12)) / .7 for i in range(1, 13)]]; [tube([((-.036 + j * .0144) * k, -.100, .13 * k), ((-.021 + j * .0084) * k, -.116, 1.41 * k), ((-.030 + j * .012) * k, -.108, (1.50 + j * .024) * k)], .0021, ch, 5, at=at, rot=rot) for j in range(6)]
    for j in range(6): o = spin([(.001, .014), (.010, .012), (.012, 0)], ch, (0, 0, 0), 10); o.location = Vector(at) + __import__('mathutils').Euler(rot).to_matrix() @ Vector(((-.030 + j * .012) * k, -.104, (1.50 + j * .024) * k)); o.rotation_euler = (math.pi / 2 + rot[0], 0, 0)
def stump(x):
    """箭筒：一截带皮的圆木，外面裹着兽皮，皮绳交叉扎紧，插着两支箭"""
    c = (X(x), -.70, 0); bk, en = bark('树皮', ''), ends('树桩断面', '', '', ''); spin([(.262, 0), (.250, .04), (.232, .3), (.236, .6), (.226, .92)], bk, c, 80, .014, .12, 8, ribs=lambda a, z: .012 * np.sin(a * 11 + np.sin(z * 8)) + .008 * np.sin(a * 27 + z * 2), smooth=180); disc(.230, en, (c[0], c[1], .921), amp=.01)
    hide = T('兽皮'); n1, n2 = hide.noise(.18, 6, .62, seed=1), hide.noise(.03, 5, .62, seed=2); hide.done(hide.mix(hide.mix('#a48a5e', '#dcc79c', (n1 * .35 + .55).clip()), '#6b5330', (hide.edge(.02) * .5 + hide.hollow(.08).ramp(.3, 1.) * .5).clip()), .85, hide.bump(n1 * .5 + n2 * .5, .014, .9), spec=.2, Sheen_Weight=.3)
    def wrap(u, v): a = -math.pi / 2 + (u - .5) * 3.5; rag = .030 * np.sin(u * 31) + .022 * np.sin(u * 13 + 1); z = .25 + .56 * v + rag * (np.abs(v - .5) * 2) ** 3; r = .262 + .010 * np.sin(u * 9 + v * 5) + .012 * (np.abs(v - .5) * 2) ** 4; return c[0] + r * np.cos(a), c[1] + r * np.sin(a), z
    sheet(wrap, 60, 26, hide.m, .018); cord = plain('皮绳', '#4a3220', .7); at = lambda s, z: (c[0] + .285 * math.cos(-math.pi / 2 + s), c[1] - .285 * math.cos(s), z); n = 5
    for j in range(n):
        for s in (-1, 1): z0 = .33 + j * .092; tube([at(-s * .30, z0), at(0, z0 + .046), at(s * .30, z0 + .092)], .0095, cord, 7)
    [spin([(.016, 0), (.018, .006), (.010, .010)], BRASS(), at(s * .31, .33 + j * .092), 12, rot=(math.pi / 2, 0, s * .31)) for j in range(n + 1) for s in (-1, 1)]
    for dx, lean, h in ((-.07, -.10, .36), (.05, .07, .42)):
        p, q = Vector((c[0] + dx, c[1] - .03, .90)), Vector((c[0] + dx + math.sin(lean) * h, c[1] - .05, .90 + math.cos(lean) * h)); tube([p, q], .0085, OAK(), 8); dr = (q - p).normalized(); fe = plain('箭羽', '#5f6f7c', .9, vary=.12)
        for s in (-1, 1): side = Vector((dr.z, 0, -dr.x)) * s; mesh('羽', [q - dr * .02, q + side * .034 - dr * .012, q + side * .040 - dr * .090, q - dr * .125], [(0, 1, 2, 3)], fe, 0)
def chest(x):
    m = OLD(); X_ = X(x)
    for i in range(3): beam(X_, -.78, .02 + i * .245, 1.36, .74, .238, m, R, 0, .014, .005, chip=.02)
    beam(X_, -.78, .755, 1.48, .84, .075, DARK(), R, 0, .018, .005, chip=.03); [beam(X_ + s * .55, -1.165, .0, .06, .022, .76, IRON(), R, 2, .004, .002) for s in (-1, 1)]
    pot = rock('陶盆', '#5a3c2e', '#8d6450', .2, .3, 0., .8); spin([(.13, 0), (.15, .02), (.195, .24), (.225, .25), (.225, .30), (.195, .30), (.185, .26), (.001, .25)], pot, (X_ - .3, -.78, .83), 40, .004, .1, 4, smooth=50); g = [plain('叶' + str(i), c, .5, .4, .10, Subsurface_Weight=.15) for i, c in enumerate(('#6f8c50', '#4f7040', '#8aa566'))]
    for i in range(46): a, e = i * 2.4, i / 46; r = .16 * (1 - e) + .02; L = .15 * (1 - e * .4); v, f = block(.055, .020, L, .009, .02, .002, i); v[:, 0] *= np.sin(np.clip(v[:, 2] / L * 2.7 + .35, 0, math.pi)) ** .7; mesh('叶', v, f, g[i % 3], 180, (X_ - .3 + r * math.cos(a) * .7, -.78 + r * math.sin(a) * .7, 1.10 + e * .05), (0, .95 * (1 - e * .8), a))
def shelf(x):
    m, X_ = OAK(), X(x)
    for z in (1.5, 2.15, 2.8): beam(X_, -.50, z, 1.72, .60, .085, m, R, 0, .018, .006, chip=.025); [grain(slab([(-.045, 0), (.045, 0), (.045, -.40), (-.045, -.32)], 0, .36, m, .010, 2, (X_ + s * .72, -.20, z)), 2, R) for s in (-1, 1)]
    t = T('瓷'); q = t.split(t.uv()); d = t.math('SQRT', (q[0] - .5) * (q[0] - .5) + (q[1] - .5) * (q[1] - .5)); a = t.math('ARCTAN2', q[1] - .5, q[0] - .5); pet = t.math('SINE', a * 12.) * .02; blue = ((d + pet).ramp(.36, .372) * (1 - (d + pet).ramp(.42, .432)) + (d + pet).ramp(.20, .21) * (1 - (d + pet).ramp(.23, .24))).clip(); por = t.done(t.mix('#d9dad3', '#5f7f9e', blue * .85), .14, spec=.5, Coat_Weight=.6, Coat_Roughness=.05)
    for i in range(3): spin([(.001, .012), (.15, .012), (.20, .024), (.262, .050), (.266, .044), (.20, .008), (.15, 0), (.001, 0)], por, (X_ + .08 + i * .27, -.66 - i * .035, 3.145), 64, rot=(1.40, 0, 0), capuv=True, smooth=180)
    for i in range(6): spin([(.001, .010), (.16, .010), (.235, .028), (.238, .022), (.17, 0), (.001, 0)], plain('盘', ''), (X_ - .32 + C(-.008, .008), -.55, 2.236 + i * .017), 48, smooth=180)
    spin([(.15, 0), (.25, .06), (.285, .20), (.27, .34), (.205, .43), (.20, .47), (.222, .49), (.20, .50), (.001, .47)], rock('蜜罐', '#6e4422', '#b07a42', .2, .3, 0., .45, .5), (X_ + .33, -.55, 1.586), 56, .006, .1, 6, smooth=180); br = BRASS(); spin([(.10, 0), (.11, .02), (.06, .05), (.07, .08), (.16, .17), (.185, .27), (.175, .36), (.10, .42), (.11, .435), (.07, .46), (.05, .52), (.075, .545), (.04, .58), (.001, .60)], br, (X_ - .46, -.52, 2.886), 48, smooth=60); [tube([(X_ - .46 + s * .17, -.52, 3.20), (X_ - .46 + s * .25, -.52, 3.24), (X_ - .46 + s * .24, -.52, 3.14), (X_ - .46 + s * .175, -.52, 3.11)], .010, br, 8) for s in (-1, 1)]


shell(); hearth(); table(F['tx'], F['tw'], F['wain'] + (22 if TALL else 12))
dx = F['dx']                                                                     # 五只叠着的，照官方那一组：大的在后，小的坐在它头上，前面三只一只比一只小
bear(X(dx + 98), 0, 1.60, -.72, .10); bear(X(dx + 98), 1.47, .78, -.72, .22); bear(X(dx + 44), 0, 1.14, -1.35, .16); bear(X(dx + 154), 0, .92, -1.30, .20); bear(X(dx + 198), 0, .66, -1.62, .26)
if TALL: rug(500, 830)
else: window(); lantern(1086, 196); patches([(1048, 262, 58, 46), (1116, 250, 46, 62), (1070, 326, 48, 56)]); rug(872, 1296); bench(702); stump(800); guitar(846); chest(-10); shelf(1470)

# ---------- 光 ----------
rest = bpy.data.collections.new('收炉火补光的'); skip = set(NOKEY); [rest.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and o not in skip]
stones = bpy.data.collections.new('炉子'); [stones.objects.link(o) for o in skip if o.type == 'MESH']
block_ = bpy.data.collections.new('挡火光的'); [block_.objects.link(o) for o in rest.objects]                    # 炉子自己不在墙上投重影：不然炉台正上方一片黑，那根红线就没了；另有一盏弱的投
K.room_lights(SHAPE, FX, X(F['cx']), tp, only=rest, blocker=block_)
lamp('火', 'AREA', (FX, -1.02, .46), 80, '#ff8a38', 1.2, (FX, -4.2, .05), .62)                                   # 炉口往外照：地板、炉前石、木雕
floor_ = bpy.data.collections.new('地'); [floor_.objects.link(o) for o in FLOORS]
lamp('火', 'POINT', (FX, -1.75, .62), 38, '#ff9a50', .30, falloff='Linear', only=floor_)                          # 地板上的一大片火光，越远越淡
lamp('火', 'POINT', (FX, -.72, .48), 10, '#ff7a28', .16)                                                          # 炉膛里的砖和柴
lamp('火', 'POINT', (FX - .25, -2.6, .62), 34, '#ffa866', .50, only=stones)                                            # 地上反上来的光，照亮炉子正面的下半截
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.visible_camera = False; o.visible_glossy = False

# ---------- 镜头和出图 ----------
D = 17; x0, y0, x1, y1 = F['x0'], F['y0'], F['x1'], F['y1']; wd = (x1 - x0) / 100; c = bpy.data.cameras.new('镜头'); cam = bpy.data.objects.new('镜头', c); S.collection.objects.link(cam); S.camera = cam; cam.location = (X((x0 + x1) / 2), -D, Z((y0 + y1) / 2)); cam.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * D / wd; c.clip_end = 100
r = S.render; r.resolution_x = WPX; r.resolution_y = round(WPX * (y1 - y0) / (x1 - x0)); r.resolution_percentage = 100; S.view_settings.view_transform = 'Raw'; cy = S.cycles; cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'ACCURATE'; cy.max_bounces = 8; cy.diffuse_bounces = 4; cy.transparent_max_bounces = 16; cy.sample_clamp_indirect = 5; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_light_tree = True
if '--crop' in A: q = [float(v) for v in opt('crop', '').split(',')]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = (q[0] - x0) / (x1 - x0), (q[2] - x0) / (x1 - x0); r.border_min_y, r.border_max_y = 1 - (q[3] - y0) / (y1 - y0), 1 - (q[1] - y0) / (y1 - y0)
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'
def switch(which):
    for k, q, e in K.LAMPS:
        v = e if k == which else 0.
        if isinstance(q, bpy.types.Light): q.energy = v
        else: q.default_value = v
if '--save' in A: switch('火'); bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f'room_{SHAPE}.blend'))
for which in opt('pass', '火,灯,底').split(','):
    switch(which); f = OUT / f'{opt("name", "room_" + SHAPE)}_{which}'; r.filepath = str(f) + '.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(f) + '.exr'); w_, h_ = im.size; a = np.empty(w_ * h_ * 4, np.float32); im.pixels.foreach_get(a); np.save(str(f) + '.npy', a.reshape(h_, w_, 4)[::-1, :, :3].astype(np.float16)); bpy.data.images.remove(im); pathlib.Path(str(f) + '.exr').unlink(); print('出图', f.name, w_, h_)
