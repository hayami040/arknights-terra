"""车底下那片沥青：和车同一台整页镜头，骨料、裂缝、灌缝的沥青条、补过的方块、磨掉的标线、路边吹来的沙。
用法（在项目文件夹里）：<Blender> -b --factory-startup --python art/orgs/routezero/road.py -- 出图.png [--k 2.7] [--samples 200]
出的是页面上 x -20～1460、y 684～914 那一块（layout.js 的 edge 加 6 像素），routezero.js 的 resize() 里按这块摆。"""
import math, pathlib, random, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import drive_path as D, kit as K
A = sys.argv[sys.argv.index('--') + 1:]; take = lambda n, d: A[A.index(n) + 1] if n in A else d
KX = float(take('--k', '2.7')); BOX = (-20, 684, 1460, 914); EDGE = [(-60, 802), (300, 772), (760, 722), (1080, 694), (1200, 690), (1330, 697), (1500, 715)]
s = K.reset('CYCLES', int(take('--samples', '200'))); s.cycles.use_denoising = False; s.cycles.adaptive_threshold = .008; s.cycles.max_bounces = 3; r_ = random.Random(6)


class Mat:
    """省字的节点写法"""
    def __init__(self, name): self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.nt = self.m.node_tree; self.nt.nodes.clear(); o = self.N('OutputMaterial'); self.b = self.N('BsdfPrincipled'); self.L(self.b.outputs[0], o.inputs[0]); self.P = self.N('NewGeometry').outputs['Position']
    def N(self, t): return self.nt.nodes.new('ShaderNode' + t)
    def L(self, a, b): self.nt.links.new(a, b)
    def put(self, v, sock): self.L(v, sock) if isinstance(v, bpy.types.NodeSocket) else setattr(sock, 'default_value', v)
    def f(self, op, *v, clamp=False):
        n = self.N('Math'); n.operation = op; n.use_clamp = clamp
        for i, x in enumerate(v): self.put(x, n.inputs[i])
        return n.outputs[0]
    def step(self, v, a, b): n = self.N('MapRange'); n.interpolation_type = 'SMOOTHSTEP'; self.put(v, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def at(self, stretch=(1, 1, 1), move=(0, 0, 0), turn=0.): n = self.N('Mapping'); n.vector_type = 'TEXTURE' if turn else 'POINT'; n.inputs['Scale'].default_value = tuple(1 / x for x in stretch) if turn else stretch; n.inputs['Location'].default_value = move; n.inputs['Rotation'].default_value = (0, 0, turn); self.L(self.P, n.inputs[0]); return n.outputs[0]
    def noise(self, scale, detail=5, rough=.6, vec=None, warp=0.): n = self.N('TexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; self.L(vec or self.P, n.inputs['Vector']); return n.outputs[0]
    def cells(self, scale, feature='F1', vec=None): n = self.N('TexVoronoi'); n.feature = feature; n.inputs['Scale'].default_value = scale; self.L(vec or self.P, n.inputs['Vector']); return n
    def mix(self, t, a, b):
        n = self.N('Mix'); n.data_type = 'RGBA'; self.put(t, n.inputs['Factor'])
        for i, v in ((6, a), (7, b)): self.put((*K.lin(v), 1) if isinstance(v, str) else v, n.inputs[i])
        return n.outputs[2]
    def grey(self, v): n = self.N('SeparateColor'); self.L(v, n.inputs[0]); return n.outputs[0]


def tar(name, dark, pale, stone, fresh=0.):
    """沥青：深色的胶里嵌着石子，走得多的地方石子磨白，细裂缝，零星油渍"""
    m = Mat(name); f = m.f; big, mid = m.noise(.22, 5, .6), m.noise(1.3, 6, .62, warp=.4); lane = m.noise(.55, 4, .55, m.at((.18, 1.6, 1), turn=math.radians(48))); rub = m.step(f('ADD', f('MULTIPLY', big, .55), f('ADD', f('MULTIPLY', mid, .35), f('MULTIPLY', lane, .45))), .48, .86)
    one, two = m.cells(62), m.cells(150); tone = m.grey(one.outputs['Color']); tone2 = m.grey(two.outputs['Color']); gap = m.step(one.outputs['Distance'], .0, .62); bare = f('MULTIPLY', f('SUBTRACT', 1, gap), m.step(tone, .30, .62)); C = m.mix(rub, dark, pale); C = m.mix(f('MULTIPLY', bare, .38 + .50 * (1 - fresh)), C, m.mix(tone2, '#8d857c', stone)); C = m.mix(f('MULTIPLY', m.step(tone2, .70, .98), .30), C, '#c9c2b8'); C = m.mix(f('MULTIPLY', gap, .46), C, '#3a3634')
    if not fresh:
        near = m.noise(.9, 5, .7, warp=.6); net = m.cells(1.15, 'DISTANCE_TO_EDGE', shaken(m, .35)); thin = f('MULTIPLY', f('SUBTRACT', 1, m.step(net.outputs['Distance'], .002, .022)), m.step(m.noise(.17, 3), .53, .64)); fine = m.cells(4.2, 'DISTANCE_TO_EDGE', shaken(m, .16)); thin = f('MAXIMUM', thin, f('MULTIPLY', f('SUBTRACT', 1, m.step(fine.outputs['Distance'], .004, .045)), f('MULTIPLY', m.step(m.noise(.31, 3, .5, m.at(move=(4, 9, 0))), .60, .70), .85))); C = m.mix(f('MULTIPLY', thin, .78), C, '#35302d'); oil = f('MULTIPLY', m.step(m.noise(.75, 4, .5, m.at(move=(31, 7, 0))), .66, .78), .30); C = m.mix(oil, C, '#4b4642')
        sand = f('MULTIPLY', m.step(m.noise(.45, 7, .68, m.at((.7, 1.3, 1), (3, 2, 0))), .52, .80), .34); C = m.mix(sand, C, '#c0a283')
    m.L(C, m.b.inputs['Base Color']); wet = f('SUBTRACT', .80, f('MULTIPLY', rub, .16)); m.L(f('ADD', wet, f('MULTIPLY', tone, .12)), m.b.inputs['Roughness']); m.b.inputs['Specular IOR Level'].default_value = .5
    h = f('ADD', f('MULTIPLY', f('SUBTRACT', 1, gap), .75), f('ADD', f('MULTIPLY', m.noise(210, 2), .35), f('MULTIPLY', mid, 1.5))); h = f('SUBTRACT', h, f('MULTIPLY', thin, 1.3)) if not fresh else h; bump = m.N('Bump'); bump.inputs['Strength'].default_value = .75; bump.inputs['Distance'].default_value = .006; m.L(h, bump.inputs['Height']); m.L(bump.outputs[0], m.b.inputs['Normal']); return m.m


def shaken(m, amount): n = m.N('TexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 5; m.L(m.P, n.inputs['Vector']); v = m.N('VectorMath'); v.operation = 'MULTIPLY_ADD'; m.L(n.outputs['Color'], v.inputs[0]); v.inputs[1].default_value = (amount,) * 3; m.L(m.P, v.inputs[2]); return v.outputs[0]


def worn(name, colour, keep, scale=2.6, rough=.8, solid=.92, fine=26, spread=.10):
    """磨得一块一块的薄层：标线、沙。keep 越大剩得越多"""
    m = Mat(name); f = m.f; a = f('ADD', f('MULTIPLY', m.noise(scale, 6, .66), .62), f('MULTIPLY', m.noise(fine, 4, .6), .42)); uv = m.N('UVMap'); sep = m.N('SeparateXYZ'); m.L(uv.outputs[0], sep.inputs[0]); fade = f('MULTIPLY', m.step(sep.outputs[0], 0, spread), m.step(f('SUBTRACT', 1, sep.outputs[0]), 0, spread)) if spread else 1.
    m.L(f('MULTIPLY', f('MULTIPLY', m.step(f('ADD', a, keep), .50, .66), fade), solid), m.b.inputs['Alpha']); m.L(m.mix(m.noise(9, 4), colour, '#a89f92'), m.b.inputs['Base Color']); m.b.inputs['Roughness'].default_value = rough; b = m.N('Bump'); b.inputs['Strength'].default_value = .4; b.inputs['Distance'].default_value = .004; m.L(m.noise(90, 3), b.inputs['Height']); m.L(b.outputs[0], m.b.inputs['Normal']); return m.m


def strip(name, pts, wide, mat, z=.002, sway=0., seed=1):
    """沿着一串点铺一条"""
    q = random.Random(seed); P = [Vector((*p, 0)) for p in pts]; v, f, uv = [], [], []; go = 0
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x, 0)); w = wide * (1 + sway * q.uniform(-1, 1)) / 2; go += (p - P[i - 1]).length if i else 0
        for e in (-1, 1): v.append((*(p + n * e * w).xy, z)); uv.append(((e + 1) / 2, go))
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)]; o = K.mesh(name, v, f, mat, 180, uv); return o


def smooth(pts, n=40):
    o = []
    for i in range(len(pts) - 1):
        a, b, c, d = (Vector((*pts[max(0, min(len(pts) - 1, i + k))], 0)) for k in (-1, 0, 1, 2))
        for j in range(n): t = j / n; o.append(tuple((.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)).xy))
    return o + [tuple(pts[-1])]


def aside(pts, off): return [(lambda d: (p[0] + d[1] * off, p[1] - d[0] * off))(Vector((pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0], pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1])).normalized()) for i, p in enumerate(pts)]


bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 60, 0)); bpy.context.object.data.materials.append(tar('沥青', '#676361', '#9b9591', '#c2bab0'))
edge = smooth([D.ground(*p) for p in EDGE]); lane = aside(edge, 4.6); white = worn('标线', '#ece7dd', .10, 2.2, spread=.06); sand = worn('路边沙', '#c9ab86', .06, 1.1, .95, .86, 34, .46); seal = tar('灌缝', '#4a4644', '#5a5552', '#6e6862', .8)
go, on = 0, []
for a, b in zip(lane, lane[1:]):                         # 虚线：三米一段，空三米
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / .1))
    for j in range(n):
        p = (a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n); go += L / n
        if (go + 1.4) % 6 < 3: on.append(p)
        elif len(on) > 3: strip('虚线', on, .26, white); on = []
        else: on = []
strip('边线', aside(edge, 1.0), .30, worn('边线漆', '#e4ddd0', .06, 1.7, spread=.06)); strip('路边沙', aside(edge, .4), 2.6, sand, .003, .25); strip('路边沙二', aside(edge, 1.5), 3.4, worn('薄沙', '#c0a17e', -.03, .8, .95, .6, 28, .48), .004, .3)
patch = tar('补丁', '#5f5b59', '#8a8480', '#aea69c', .35)          # 补过的方块，四周灌了一圈
for (x, y), w, h, t in (((250, 842), 1.7, 1.2, 52), ((905, 764), 4.6, 2.2, 38)):
    cx, cy = D.ground(x, y); c, q = math.cos(math.radians(t)), math.sin(math.radians(t)); P = [(cx + i * w / 2 * c - j * h / 2 * q, cy + i * w / 2 * q + j * h / 2 * c) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; K.mesh('补丁', [(*p, .0015) for p in P], [(0, 1, 2, 3)], patch, 180)
    ringed = [(a[0] + (b[0] - a[0]) * j / 24 + r_.gauss(0, .003), a[1] + (b[1] - a[1]) * j / 24 + r_.gauss(0, .003)) for a, b in zip(P, P[1:] + P[:1]) for j in range(24)]; strip('补丁边', ringed + ringed[:1], .035, seal, .003, .3, 4)
for seed, a, b in ((1, (-30, 868), (470, 786)), (2, (520, 912), (760, 760)), (3, (1180, 905), (1470, 800)), (4, (640, 800), (1010, 742))):          # 灌缝的沥青条，弯弯扭扭
    q = random.Random(seed); (ax, ay), (bx, by) = D.ground(*a), D.ground(*b); n = 26; go = 0; P = []
    for i in range(n + 1): go = go * .80 + q.gauss(0, .11); t = i / n; d = Vector((bx - ax, by - ay)).normalized(); P.append((ax + (bx - ax) * t - d.y * go, ay + (by - ay) * t + d.x * go))
    strip('灌缝', smooth(P, 6), .05, seal, .0025, .22, seed)
sun = bpy.data.lights.new('太阳', 'SUN'); sun.energy = 3.9; sun.color = (1, .93, .84); sun.angle = .02; o = bpy.data.objects.new('太阳', sun); o.rotation_euler = Vector((-.95, -.55, .95)).to_track_quat('Z', 'Y').to_euler(); K.link(o)
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.70, .78, .90, 1); bg.inputs[1].default_value = .70
c = bpy.data.cameras.new('镜头'); eye = bpy.data.objects.new('镜头', c); K.link(eye); eye.location = D.EYE; eye.rotation_euler = (Vector(D.EYE) - Vector(D.AIM)).to_track_quat('Z', 'Y').to_euler(); s.camera = eye; W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]; c.sensor_width = 36; c.lens = 36 * D.F / W; c.shift_x = ((BOX[0] + BOX[2]) / 2 - D.PX) / W; c.shift_y = -((BOX[1] + BOX[3]) / 2 - D.PY) / W
r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = round(W * KX), round(H * KX), 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '16'; r.filepath = str(pathlib.Path(A[0]).resolve()); bpy.ops.render.render(write_still=True); print('好了')
