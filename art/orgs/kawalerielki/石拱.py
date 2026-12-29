"""首屏的底：石拱和当中那座吊屏。照 Avg_ac13_7.png：正中一束肋贴着往上走、到高处往两边散开，三重尖拱横着跨过去；正下方是吊屏。
肋的走法是对着官方图描的点（1280×720），造型、料子、光都是自己做的。用法：Blender -b -P 石拱.py -- 输出.png 宽 高 [tall] [drum]
drum 只渲亮着的吊屏（透明底），叠在上面控制亮灭；不写 drum 时吊屏是灭的，和石拱一起"""
import bpy, math, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, W, H = a[0], int(a[1]), int(a[2]); tall = 'tall' in a; only = 'drum' in a
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.view_settings.view_transform = 'AgX'; sc.render.film_transparent = only; sc.render.image_settings.color_mode = 'RGBA' if only else 'RGB'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; sc.cycles.device = 'GPU'
except Exception as e: print(e)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .013, .016, 1)
def mat(name, col, rough=.8, emit=0, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if bump: t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bump; t.inputs['Detail'].default_value = 9; u = n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .6; u.inputs['Distance'].default_value = .12; n.links.new(t.outputs['Fac'], u.inputs['Height']); n.links.new(u.outputs['Normal'], b.inputs['Normal'])
    return m
def rock(name, col, joints):
    """石头：大块深浅、细颗粒，沿着肋每隔一段一道接缝"""
    m = mat(name, col, .82, 0, 0); n = m.node_tree; b = n.nodes['Principled BSDF']; c = n.nodes.new('ShaderNodeTexCoord'); L = n.links.new
    a_, f_ = n.nodes.new('ShaderNodeTexNoise'), n.nodes.new('ShaderNodeTexNoise'); a_.inputs['Scale'].default_value = 1.1; a_.inputs['Detail'].default_value = 6; f_.inputs['Scale'].default_value = 26; f_.inputs['Detail'].default_value = 8; L(c.outputs['Object'], a_.inputs['Vector']); L(c.outputs['Object'], f_.inputs['Vector'])
    r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*[v * .42 for v in col], 1); r.color_ramp.elements[1].color = (*[min(1, v * 1.35) for v in col], 1); L(a_.outputs['Fac'], r.inputs['Fac']); out_ = r.outputs['Color']
    u = n.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .45; u.inputs['Distance'].default_value = .05; L(f_.outputs['Fac'], u.inputs['Height']); L(u.outputs['Normal'], b.inputs['Normal'])
    if joints:
        q = n.nodes.new('ShaderNodeSeparateXYZ'); L(c.outputs['UV'], q.inputs['Vector']); k = n.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 15; L(q.outputs['X'], k.inputs[0]); g = n.nodes.new('ShaderNodeMath'); g.operation = 'FRACT'; L(k.outputs[0], g.inputs[0]); e = n.nodes.new('ShaderNodeMath'); e.operation = 'LESS_THAN'; e.inputs[1].default_value = .035; L(g.outputs[0], e.inputs[0]); x = n.nodes.new('ShaderNodeMixRGB'); x.inputs['Color2'].default_value = (.012, .012, .014, 1); L(e.outputs[0], x.inputs['Fac']); L(out_, x.inputs['Color1']); out_ = x.outputs['Color']
    L(out_, b.inputs['Base Color']); return m
stone, web = rock('stone', (.40, .40, .41), True), rock('web', (.17, .17, .18), False); steel, lit, red, blue = mat('steel', (.10, .11, .12), .35), mat('lit', (.62, .85, 1), .5, 2.6), mat('red', (1, .05, .04), .5, 1.6), mat('blue', (.03, .42, 1), .5, 1.6)
if not only: lit = mat('unlit', (.09, .11, .13), .3); red = mat('unlit2', (.05, .045, .05), .3); blue = red
P = lambda x, y, d=0.: Vector(((x - 640) / 100, d, (360 - y) / 100))          # 官方图的像素 → 画面；d 是往里多深
def smooth(L, k=10):
    """过这几个点的光滑曲线"""
    L = [2 * L[0] - L[1], *L, 2 * L[-1] - L[-2]]; o = []
    for i in range(1, len(L) - 2):
        for j in range(k): t = j / k; p0, p1, p2, p3 = L[i - 1:i + 3]; o.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return o + [L[-2]]
def section():
    """肋的断面：中间一道圆棱，两边各退一级"""
    c = bpy.data.curves.new('s', 'CURVE'); c.dimensions = '2D'; q = c.splines.new('POLY'); L = [(-1.15, -.7), (-1.15, .10), (-.92, .16), (-.92, .34), (-.62, .40), (-.60, .56)] + [(.44 * math.cos(math.radians(a)), .60 + .46 * math.sin(math.radians(a))) for a in range(170, 9, -20)] + [(.60, .56), (.62, .40), (.92, .34), (.92, .16), (1.15, .10), (1.15, -.7)]
    q.points.add(len(L) - 1); q.use_cyclic_u = True; [setattr(p_, 'co', (*v, 0, 1)) for p_, v in zip(q.points, L)]; o = bpy.data.objects.new('s', c); sc.collection.objects.link(o); o.hide_render = True; return o
SEC = section()
def tube(pts, r, m=stone):
    if only and m is not steel: return
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; c.twist_mode = 'Z_UP'
    if m is stone and r > .07: k = SEC.copy(); k.scale = (r, r, r); k.hide_render = True; sc.collection.objects.link(k); c.bevel_mode = 'OBJECT'; c.bevel_object = k; c.twist_mode = 'MINIMUM'
    q = c.splines.new('POLY'); q.points.add(len(pts) - 1)
    for u, v in zip(q.points, pts): u.co = (*v, 1)
    c.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('t', c))
def mesh(V, F, m):
    if only and m is web: return
    d = bpy.data.meshes.new('m'); d.from_pydata([tuple(v) for v in V], [], F); d.materials.append(m); [setattr(f, 'use_smooth', True) for f in d.polygons]; sc.collection.objects.link(bpy.data.objects.new('m', d))
RIBS = [[(622, 640), (620, 430), (606, 330), (570, 230), (532, 110), (512, -60)], [(596, 640), (592, 450), (566, 345), (500, 225), (440, 105), (405, -60)], [(570, 640), (564, 468), (524, 374), (428, 245), (345, 105), (296, -60)], [(544, 640), (536, 486), (482, 396), (356, 268), (240, 105), (176, -60)], [(520, 640), (510, 505), (440, 420), (290, 300), (130, 110), (30, -60)]]
RIBS = [R_[:-1] + [R_[-1], (R_[-1][0] * 2 - R_[-2][0] + 6 * (len(R_) > 5), -230)] for R_ in RIBS]          # 竖窗看得到更高处，肋再往上接一段
ARCH = [[(640, 292), (585, 318), (520, 366), (472, 440), (452, 560), (446, 760)], [(640, 150), (555, 196), (440, 280), (356, 400), (318, 550), (306, 760)], [(640, 10), (520, 74), (350, 180), (222, 330), (160, 520), (140, 760)], [(640, -120), (470, -40), (250, 100), (96, 290), (10, 520), (-20, 760)]]
for s in (1, -1):
    X = lambda x: 640 + s * (x - 640); L = []
    for i, R in enumerate(RIBS):
        pts = smooth([P(X(x), y, -.10 * i + max(0, (430 - y)) * -.0022) for x, y in R]); L.append(pts); tube(pts, .085 if i % 2 else .115); tube([q + Vector((s * -.10, .06, 0)) for q in pts], .045)
    for A_, B_ in zip(L, L[1:]): n = min(len(A_), len(B_)); V = [q + Vector((0, .16, 0)) for q in A_[:n]] + [(p_ + q) / 2 + Vector((0, .34, 0)) for p_, q in zip(A_, B_)][:n] + [q + Vector((0, .16, 0)) for q in B_[:n]]; mesh(V, [(k + n * j, k + 1 + n * j, k + 1 + n * (j + 1), k + n * (j + 1)) for j in (0, 1) for k in range(n - 1)], web)
    for i, A_ in enumerate(ARCH): pts = smooth([P(X(x), y, -.35 - .22 * i) for x, y in A_]); tube(pts, .12); tube([q + Vector((0, -.05, .15)) for q in pts], .055); tube([q + Vector((0, -.05, -.15)) for q in pts], .055)
# 吊屏：倒锥的八角筒，底下亮，正中一条灯带
def ring(r, y, n=16): return [Vector((r * math.cos(2 * math.pi * (k + .5) / n), -1.5 + r * .8 * math.sin(2 * math.pi * (k + .5) / n), (360 - y) / 100 + .16 * r * math.sin(2 * math.pi * (k + .5) / n))) for k in range(n)]
def drum(r0, a, r1, b, f, n=16): r0 *= .8; r1 *= .8; V = ring(r0, a) + ring(r1, b); [mesh([V[k], V[(k + 1) % n], V[n + (k + 1) % n], V[n + k]], [(0, 1, 2, 3)], f(k)) for k in range(n)]
drum(1.30, 604, 1.34, 582, lambda k: steel); drum(1.24, 606, 1.24, 632, lambda k: red if k in (8, 9, 10, 11) else blue); drum(1.30, 634, 1.30, 642, lambda k: steel); drum(1.12, 644, .92, 700, lambda k: lit if k % 2 else steel); mesh(ring(1.34 * .8, 582), [tuple(range(16))], steel)
for s in (-1, 1): tube([P(640 + s * 60, 584, -1.5), P(640 + s * 60, 300, -1.2)], .02, steel)
# 拱后面远处的赛场：一圈圈看台、看台上零星的灯、地上一格格围栏往里收。照 23_G08。没有透视镜头，收的方向是自己算的
if not only:
    import random
    R_ = random.Random(11); seat, rail, spark, warm = mat('seat', (.085, .10, .12), .9), mat('rail', (.45, .62, .72), .5, .22), mat('spark', (.75, .9, 1), .5, 5), mat('warm', (1, .8, .5), .5, 4)
    bowl = lambda x, k: 545 - k * 17 - (abs(x - 640) / 640) ** 2.2 * (95 + k * 9)            # 第 k 排在 x 处多高
    for k in range(12):
        xs = [-40 + i * 34 for i in range(41)]; V = [P(x, bowl(x, k), 4 + k * .12) for x in xs] + [P(x, bowl(x, k) - 10, 4 + k * .12) for x in xs]; n = len(xs); mesh(V, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], seat)
        for _ in range(34):
            x = R_.uniform(-20, 1300); c = P(x, bowl(x, k) - R_.uniform(1, 9), 3.9); q = R_.uniform(.006, .013); mesh([c + Vector((i * q, 0, j * q)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], warm if R_.random() < .3 else spark)
    Y = lambda t: 556 + 190 * t ** 2.1                                                # 地面：t 从远到近
    dirt = rock('dirt', (.15, .125, .095), False); G_ = lambda u, t: P(640 + u * (95 + 330 * t ** 2.1), Y(t), 3.6 - 1.5 * t)          # 一块块土场，中间留出暗的过道，不画亮线：线只留给人和人的关系
    for a_, b_ in ((-3, -1.8), (-1.8, -.6), (-.6, .6), (.6, 1.8), (1.8, 3)):
        for t0, t1 in ((0, .28), (.28, .50), (.50, .72), (.72, .98), (.98, 1.3)): k0, k1 = t0 + .02, t1 - .02; mesh([G_(a_ + .05, k1), G_(b_ - .05, k1), G_(b_ - .05, k0), G_(a_ + .05, k0)], [(0, 1, 2, 3)], dirt)
def area(loc, to, sx, sy, e, col):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; o = bpy.data.objects.new('a', l); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
area((-2.5, -4, 6.5), (0, 0, 0), 5, 1.2, 420, (1, .95, .9)); area((3, -3, -4.5), (0, 0, 1), 4, 1, 130, (.7, .85, 1)); area((-8, -3, 2.5), (-2, 0, 1.5), 1, 5, 420, (1, .10, .08)); area((8, -3, 1), (2, 0, 1), 1, 5, 420, (.05, .42, 1))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; o = bpy.data.objects.new('c', cam); sc.collection.objects.link(o); sc.camera = o; o.location = (0, -20, 0); o.rotation_euler = (math.pi / 2, 0, 0)
cam.ortho_scale = 12.8 if not tall else 8.2; o.location.z = .98 if tall else 0          # 竖窗：吊屏落到最下面那条带子里
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
