"""档案底下的法庭：撕开黑白照片以后看见的那间屋子。照两张官方图：
references/orgs/nuova/Avg_bg_33_g3_srccourt.png（灰柱子、金柱头、深木护墙、弧形的铜栏杆被告席、拼木地板、上面的浅色拱顶）；
十字路口 PV 0:42.2–0:43（全黑，一束光从顶上直落在被告席，两边远处几盏小灯，前面几排长凳）。
官方图里被告席在正中；这里挪到左边：正中要放文件。用法：hall.sh 输出.png [宽] [采样]"""
import bpy, sys, math, random, pathlib
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'town')]
from kit import G, N, plain, lin
A = sys.argv[sys.argv.index('--') + 1:]; W, SPP = int(A[1]) if len(A) > 1 else 960, int(A[2]) if len(A) > 2 else 48
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .01; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.volume_bounces = 0; s.cycles.sample_clamp_indirect = 4
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.render.resolution_x, s.render.resolution_y = W, round(W * .625); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .25

def wood(name, tones, along='z', rough=.36):
    """上过漆的老木头：顺着纹理的长条、几道深的年轮、棱上磨亮、凹处发黑"""
    n = N(name); k = {'z': (1, 1, .07), 'x': (.07, 1, 1), 'y': (1, .07, 1)}[along]; band, hair, big = n.noise(.34, 5, .6, None, k, 1.2), n.noise(.035, 3, .8, None, k), n.noise(2.6, 4)
    c = n.ramp(n.add(n.mul(band, .62), n.mul(big, .38)), (.30, tones[0]), (.50, tones[1]), (.70, tones[2])); c = n.mix(.45, c, n.ramp(hair, (.30, .50), (.70, 1.10)), 'MULTIPLY'); a = n.ao(.35); c = n.mix(.8, c, n.ramp(a, (.10, .18), (.75, 1.0)), 'MULTIPLY')
    return n.done(c, n.add(rough, n.mul(hair, .22)), n.bump(n.add(n.mul(hair, .7), n.mul(band, .3)), .006), 0, .45)
def parquet():
    """人字拼的地板，打过蜡"""
    n = N('地板'); x, y, _ = n.split(n.pos); w = .16; u, v = n.mul(n.add(x, y), .7071), n.mul(n.sub(y, x), .7071); L = w * 5
    def block(a, b): t, g = n.bricks(L, w, .006, n.join(a, b), .5, .2); return t, g
    cell = n.op('FLOORED_MODULO', n.op('FLOOR', n.op('DIVIDE', u, L)), 2); t1, g1 = block(u, v); t2, g2 = block(v, u); t, g = n.mix(cell, t1, t2), n.mix(cell, g1, g2); hair = n.noise(.05, 4, .8, None, (1, 1, 1)); big = n.noise(3.4, 5)
    c = n.ramp(n.add(n.mul(t, .5), n.mul(big, .5)), (.25, '#2a170d'), (.5, '#46290f'), (.8, '#6a4420')); c = n.mix(.4, c, n.ramp(hair, (.3, .5), (.7, 1.1)), 'MULTIPLY'); c = n.mix(n.mul(g, .8), c, '#0c0704'); a = n.ao(.5); c = n.mix(.6, c, n.ramp(a, (.1, .3), (.8, 1)), 'MULTIPLY')
    return n.done(c, n.add(.22, n.mul(big, .24)), n.bump(n.add(n.mul(g, -1), n.mul(t, .2)), .004), 0, .5)
M = dict(wood=wood('木', ('#1f0f08', '#3a1d0f', '#57301a')), woodx=wood('横木', ('#24120a', '#43220f', '#64381c'), 'x'), woody=wood('纵木', ('#24120a', '#43220f', '#64381c'), 'y'), deep=wood('暗木', ('#120a06', '#1f110a', '#2f1a0f')), floor=parquet(), column=plain('灰柱', '#6d6c6e', .34, 0, .12, 2.5, dirt=.3), gilt=plain('金', '#b98a3e', .30, .9, .3, .3, dirt=.7), brass=plain('铜栏', '#c79a52', .20, 1, .15, .5), plaster=plain('灰泥', '#a3937c', .8, 0, .2, 2.2, dirt=.6), dark=plain('黑铁', '#121113', .4, .5), leather=plain('绿皮', '#3e5a44', .42, 0, .3, .3), paper=plain('纸', '#d8ccb2', .8), lamp=plain('灯', '#ffb765', .3, 0, 0, 1, 16), dado=wood('墙裙', ('#1a0d07', '#301809', '#4a2814')), black=plain('黑', '#050404', .9))
g = G(); r = random.Random(4); B = 13.0

def front(y): return lambda u, d, z: (u, y - d, z)                                     # 朝南的墙：u 往东，d 往外
def left(x): return lambda u, d, z: (x + d, u, z)                                      # 西墙，朝东
def right(x): return lambda u, d, z: (x - d, u, z)
def bx(k, P, u0, u1, d0, d1, z0, z1): q = [P(u, d, z) for u in (u0, u1) for d in (d0, d1) for z in (z0, z1)]; x, y, z = zip(*q); g.box(k, min(x), min(y), min(z), max(x), max(y), max(z))
def panel(P, u0, u1, z0, z1, folds=0, k='wood', kx='woodx', t=.11):
    """一格护墙板：四边的框、里面凹下去、可以有一排竖褶（官方图里那种）"""
    bx(k + '@.012', P, u0, u0 + t, 0, .09, z0, z1); bx(k + '@.012', P, u1 - t, u1, 0, .09, z0, z1); bx(kx + '@.012', P, u0 + t, u1 - t, 0, .085, z0, z0 + t * 1.15); bx(kx + '@.012', P, u0 + t, u1 - t, 0, .085, z1 - t, z1)
    a, b, c, e = u0 + t, u1 - t, z0 + t * 1.15, z1 - t; bx(k + '@.02', P, a + .03, b - .03, 0, .035, c + .03, e - .03)
    if folds:
        w = (b - a - .16) / folds
        for i in range(folds): bx(k + '@.016', P, a + .08 + i * w + w * .14, a + .08 + (i + 1) * w - w * .14, .02, .075, c + .10, e - .10)
def wall(P, a, b, n, top=4.5):
    """一面护墙：墙裙、竖褶板、雕花横带、檐口带一排小齿"""
    bx('deep', P, a, b, -.3, 0, 0, top); w = (b - a) / n; bx('woodx@.02', P, a, b, 0, .14, 0, .22)
    for i in range(n):
        u = a + i * w; panel(P, u + .06, u + w - .06, .26, 1.20, 0, 'dado'); panel(P, u + .06, u + w - .06, 1.40, 3.36, 6); bx('wood@.02', P, u - .07, u + .07, 0, .16, .22, 3.5)
        for j in range(3):                                                             # 横带里的小花格
            c = u + w * (j + .5) / 3; h = w / 3 * .36; bx('wood@.012', P, c - h - .03, c + h + .03, 0, .05, 3.62, 4.06)
            for q in range(3): bx('wood@.01', P, c - h * .7 + q * h * .55, c - h * .7 + q * h * .55 + h * .3, .03, .09, 3.68, 4.0)
    for z0, z1, d in ((1.22, 1.38, .15), (3.42, 3.56, .16), (4.10, 4.20, .18), (4.32, 4.50, .34), (4.26, 4.32, .26)): bx('woodx@.018', P, a, b, 0, d, z0, z1)
    for i in range(round((b - a) / .16)): bx('woodx', P, a + i * .16, a + i * .16 + .085, .1, .26, 4.20, 4.28)
wall(front(B), -13, 13, 16); wall(left(-13), -4, B, 10); wall(right(13), -4, B, 10)
# 护墙上面：浅色灰泥墙、檐线、正中一个半圆的凹龛
for P, a, b in ((front(B), -13, 13), (left(-13), -4, B), (right(13), -4, B)):
    bx('plaster', P, a, b, -.3, -.02, 4.5, 11); bx('plaster@.03', P, a, b, -.02, .22, 5.5, 5.72); bx('plaster@.03', P, a, b, -.02, .12, 5.36, 5.5)
    for i in range(round((b - a) / .3)): bx('plaster@.01', P, a + i * .3, a + i * .3 + .15, 0, .14, 5.26, 5.38)
for R, d in ((3.3, .16), (3.0, .10), (1.9, .10)):
    for i in range(36): a0, a1 = [math.pi * q / 36 for q in (i, i + 1.02)]; g.hull('plaster', [(0, 0)] * 0 or [(R * math.cos(a0), B - d), (R * math.cos(a0), B)], 0, 0) if 0 else g.add('plaster', [(q * math.cos(a), B - e, 5.75 + q * math.sin(a)) for a in (a0, a1) for q in (R - .16, R) for e in (0, d)], [(1, 3, 7, 5), (0, 4, 6, 2), (3, 2, 6, 7), (1, 5, 4, 0)])
# 法官席：三角楣、壁柱、绿皮高背椅
P = front(B - .3)
for u in (-2.1, 2.1): bx('wood@.03', P, u - .22, u + .22, 0, .5, 0, 4.4); bx('gilt@.02', P, u - .27, u + .27, 0, .56, 4.2, 4.42)
bx('woodx@.03', P, -2.6, 2.6, 0, .7, 4.42, 4.72); g.add('woodx', [(-2.8, B - 1.05, 4.72), (2.8, B - 1.05, 4.72), (0, B - 1.05, 5.72), (-2.8, B, 4.72), (2.8, B, 4.72), (0, B, 5.72)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)]); g.tube('gilt', [(-2.8, B - 1.08, 4.74), (0, B - 1.08, 5.76), (2.8, B - 1.08, 4.74)], .05, 6)
g.box('deep', -4.2, B - 4.4, 0, 4.2, B - .3, .9); D = front(B - 4.4); g.box('wood', -3.6, B - 4.4, 0, 3.6, B - 3.7, 2.25); [panel(D, -3.6 + i * .9, -2.7 + i * .9, .95, 2.12, 4) for i in range(8)]; bx('woodx@.03', D, -3.8, 3.8, -.9, .16, 2.25, 2.38)
g.box('wood@.04', -.55, B - 2.3, .9, .55, B - 2.1, 3.7); g.box('leather@.08', -.42, B - 2.36, 2.0, .42, B - 2.28, 3.4)
# 柱子：灰柱身、金柱头，两侧各四根，立在护墙一样的台座上
def column(x, y):
    g.box('wood@.03', x - .55, y - .55, 0, x + .55, y + .55, 1.1); [panel(Q, a - .45, a + .45, .15, 1.0, 0) for Q, a in ((front(y - .55), x), (left(x + .55), y) if x < 0 else (right(x - .55), y))]; g.box('woodx@.03', x - .62, y - .62, 1.1, x + .62, y + .62, 1.22)
    g.lathe('column', x, y, [(.52, 1.22), (.52, 1.34), (.46, 1.40), (.48, 1.48), (.41, 1.56), (.41, 3.0), (.37, 5.3), (.40, 5.36)], 32); g.lathe('gilt', x, y, [(.40, 5.36), (.43, 5.40), (.38, 5.44), (.38, 5.75), (.46, 6.0), (.58, 6.12)], 24)
    for z, R, h, m in ((5.44, .40, .30, 10), (5.62, .42, .34, 10)):                     # 两圈翻出来的叶子
        for i in range(m): a = 2 * math.pi * (i + (.5 if z > 5.5 else 0)) / m; c, t = math.cos(a), math.sin(a); w = .11; g.loft('gilt', [[(x + c * q - t * e, y + t * q + c * e, zz) for e, q in ((-ww, qq), (ww, qq), (ww, qq + .05), (-ww, qq + .05))] for zz, qq, ww in ((z, R - .03, w), (z + h * .6, R + .02, w * .9), (z + h * .9, R + .12, w * .6), (z + h * .82, R + .20, w * .3))])
    g.box('gilt@.02', x - .56, y - .56, 6.12, x + .56, y + .56, 6.22)
for sx in (-1, 1):
    for y in (-1.2, 2.6, 6.4, 10.2): column(sx * 10.2, y)
    g.box('plaster@.04', sx * 10.2 - .6, -4, 6.22, sx * 10.2 + .6, B, 6.9); g.box('plaster@.03', sx * 10.2 - .75, -4, 6.9, sx * 10.2 + .75, B, 7.1)
    for y in (4.5, 8.3): x = sx * 12.7; g.tube('gilt', [(x, y, 2.6), (x - sx * .3, y, 2.55), (x - sx * .35, y, 2.75)], .03, 6); g.lathe('lamp', x - sx * .35, y, [(.05, 2.76), (.11, 2.82), (.12, 2.98), (.05, 3.10)], 12)
# 被告席：半圆的木围子、两道铜栏杆、一把空椅子，立在低台上
DX, DY, DR = -6.15, 4.9, 1.85
g.lathe('woodx', DX, DY, [(DR + .75, 0), (DR + .75, .16), (DR + .70, .18)], 48); g.lathe('floor', DX, DY, [(DR + .70, .181), (.01, .182)], 48)
n = 16
for i in range(n):
    a0, a1 = [math.pi + math.pi * 1.16 * q / n - .08 * math.pi for q in (i, i + 1)]; mid = (a0 + a1) / 2; half = DR * math.tan((a1 - a0) / 2); c, t = math.cos(mid), math.sin(mid)
    q = G(); keep = g; g = q; panel(front(0), -half, half, .10, 1.02, 3, 'wood', 'woodx', .09); bx('deep', front(0), -half, half, -.10, 0, 0, 1.12); bx('woodx@.02', front(0), -half * 1.04, half * 1.04, -.14, .16, 1.08, 1.20); bx('woodx@.015', front(0), -half, half, 0, .12, 0, .10); bx('dark@.02', front(0), -half - .05, -half + .05, .0, .17, .02, 1.08) if i % 4 == 0 else None; g = keep
    for k, (V, F) in q.d.items(): g.add(k, [(DX + c * DR + x * -t + y * -c, DY + t * DR + x * c + y * -t, z + .18) for x, y, z in V], F)
arc = lambda R, z, m=60: [(DX + R * math.cos(math.pi * (.92 + 1.16 * i / m)), DY + R * math.sin(math.pi * (.92 + 1.16 * i / m)), z) for i in range(m + 1)]
g.tube('brass', arc(DR, 1.74), .034, 10); g.tube('brass', arc(DR, 1.56), .018, 8)
for i in range(9): a = math.pi * (.92 + 1.16 * i / 8); x, y = DX + DR * math.cos(a), DY + DR * math.sin(a); g.lathe('brass', x, y, [(.05, 1.37), (.05, 1.40), (.022, 1.44), (.022, 1.70), (.045, 1.74), (.03, 1.79), (.01, 1.81)], 10)
cx, cy = DX + .05, DY + .35; [g.tube('wood', [(cx + a * .24, cy + b * .22, .18), (cx + a * .22, cy + b * .2, .68)], .03, 8) for a in (-1, 1) for b in (-1, 1)]; g.box('woodx@.02', cx - .29, cy - .27, .66, cx + .29, cy + .27, .72); g.box('leather@.03', cx - .25, cy - .23, .71, cx + .25, cy + .23, .78)
for a in (-1, 1): g.tube('wood', [(cx + a * .25, cy + .24, .70), (cx + a * .26, cy + .32, 1.52)], .03, 8)
g.box('woodx@.02', cx - .29, cy + .26, 1.36, cx + .29, cy + .33, 1.54); [g.tube('wood', [(cx + q * .1, cy + .26, .72), (cx + q * .1, cy + .31, 1.4)], .014, 6) for q in (-1.5, -.5, .5, 1.5)]
# 旁听席：一排排长凳的靠背，中间留过道；记录员的桌子
for j, y in enumerate((-1.6, -3.1, -4.6)):
    for a, b in ((-8.8, -1.5), (1.5, 8.8)):
        g.box('woodx@.03', a, y - .05, .38, b, y + .42, .46); g.box('wood@.02', a, y - .10, .40, b, y - .02, 1.02); g.box('woodx@.03', a - .02, y - .15, 1.0, b + .02, y + .02, 1.09); [panel(front(y - .10), a + i * .73, a + (i + 1) * .73, .44, .98, 0) for i in range(10)]
        for x in (a, b): g.box('wood@.03', x - .06, y - .16, 0, x + .06, y + .46, 1.16)
g.box('woodx@.03', -1.7, 5.4, .74, 1.7, 6.6, .82); g.box('wood', -1.6, 5.5, 0, 1.6, 6.5, .74); [g.box('paper', x, 5.8 + q * .1, .82, x + .3, 6.2 + q * .1, .825 + .01 * q) for q, x in enumerate((-1.1, -.5, .4, .9))]
g.quad('floor', (-13, -9, 0), (13, -9, 0), (13, B, 0), (-13, B, 0)); g.quad('black', (-13, -9, 11), (-13, B, 11), (13, B, 11), (13, -9, 11)); g.put(M, '厅')
# 光：一束从顶上直落在被告席；暗处只留一点冷的底和几盏小灯
def light(kind, at, to, e, col, **k):
    l = bpy.data.lights.new('灯', kind); l.energy = e; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new('灯', l); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
light('SPOT', (DX - .75, DY + .5, 10.9), (DX + .05, DY - .1, 0), 26000, (1, .76, .50), spot_size=.285, spot_blend=.34, shadow_soft_size=.10)
light('SPOT', (DX - .75, DY + .5, 10.9), (DX + .3, DY - .3, 0), 5200, (1, .68, .42), spot_size=1.0, spot_blend=1, shadow_soft_size=.3, volume_factor=.12)
for sx in (-1, 1):
    for y in (4.5, 8.3): light('POINT', (sx * 12.2, y, 2.95), (0, 0, 0), 90, (1, .56, .26), shadow_soft_size=.08)
light('AREA', (-3, -7.5, 6), (-5, 6, 1), 190, (1, .72, .48), size=6, volume_factor=0); light('AREA', (0, 9, 10.5), (0, 9, 0), 150, (1, .72, .48), size=14, volume_factor=0); light('AREA', (9, -6, 6), (9, 6, 2), 120, (1, .70, .46), size=5, volume_factor=0)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 3, 5.4)); v = bpy.context.object; v.scale = (25.6, 19, 10.8); m = bpy.data.materials.new('尘'); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); q = t.nodes.new('ShaderNodeVolumeScatter'); q.inputs['Density'].default_value = .026; q.inputs['Anisotropy'].default_value = .25; t.links.new(q.outputs[0], t.nodes['Material Output'].inputs['Volume']); v.data.materials.append(m)
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.006, .007, .010, 1)
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; at = Vector((0, -8.2, 3.3)); o.location = at; o.rotation_euler = (at - Vector((0, 8, 3.35))).to_track_quat('Z', 'Y').to_euler(); c.angle = 2 * math.atan(.66)
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; s.render.filepath = str(pathlib.Path(A[0]).resolve()); bpy.ops.render.render(write_still=True); print('出图', A[0])
