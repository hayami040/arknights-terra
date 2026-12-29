"""红龙广场：方砖地、石台座、钢铸的龙骨架、火。骨架由 skeleton.py、skull.py 搭好，火由 burn.py 算好。
Blender -b --factory-startup --python square.py -- <输出文件夹> [--scale 1.6] [--only amb,fire,zL,zR,zT,zH,lamps,mask,pos,p_死芒…] [--lights lights.json] [--crop 左,上,右,下]
   [--fire <burn.py 存的文件夹>] [--head <头上那份火>] [--frame 40] [--samples n]
画布单位就是网页的 1440×900，整张比窗口大：横 -160～1600，纵 -250～1290，竖窗、宽屏都从里面取。插画像素 → 画布：X = 720+(x-810)*.82，Y = .82y+16
出的是 .exr（亮过头的地方不丢），由 layers.py 合成。每张只含一组灯：amb 天光；zL、zR、zT、zH 台面左、台面右、肩后、头边；fire 四区加火本身照出来的光；lamps 摆在地上的小灯；pos 每个像素看到的东西在哪，给 march.py 用。"""
import bpy, json, math, sys, random, os, numpy as np
from mathutils import Vector as V, noise
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; opt = lambda n, d=None: A[A.index(n) + 1] if n in A else d
SCALE = float(opt('--scale', '1')); ONLY = opt('--only', 'amb,fire').split(','); LIGHTS = json.load(open(opt('--lights'))) if '--lights' in A else {}; VX = [float(q) for q in opt('--crop', '-160,-250,1600,1290').split(',')]; ROOT = os.getcwd(); MESH = opt('--mesh', 'out/near/_dublinn/v2'); FIRE = opt('--fire'); HEADFIRE = opt('--head'); FRAME = int(opt('--frame', '40'))
PITCH, F, EYE = 55, 1250, 24.0; S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
p = math.radians(PITCH); fwd = V((0, math.cos(p), -math.sin(p))); up = V((0, math.sin(p), math.cos(p))); right = V((1, 0, 0)); eye = V((0, 0, EYE))
def cv(X, Y, z): d = fwd + right * ((X - 720) / F) - up * ((Y - 450) / F); return eye + d * ((EYE - z) / -d.z)
def at(x, y, z): return cv(720 + (x - 810) * .82, .82 * y + 16, z)
def px(z): return .82 * (EYE - z) / math.sin(p) / F
class Mat:
    def __init__(s, n): s.m = bpy.data.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.co = s.n('ShaderNodeTexCoord').outputs['Object']
    def n(s, k, **a):
        q = s.t.nodes.new(k)
        for i, v in a.items():
            if i.startswith('_'): setattr(q, i[1:], v)
            else: s.put(q.inputs[i.replace('__', ' ')], v)
        return q
    def put(s, i, v): s.t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def f(s, op, a, b=0., c=0.): q = s.n('ShaderNodeMath', _operation=op); [s.put(q.inputs[i], v) for i, v in enumerate((a, b, c))]; return q.outputs[0]
    def noise(s, scale, detail=7, rough=.62, v=None): return s.n('ShaderNodeTexNoise', Vector=v or s.co, Scale=scale, Detail=detail, Roughness=rough).outputs['Fac']
    def ramp(s, v, *stops):
        q = s.n('ShaderNodeValToRGB', Fac=v); e = q.color_ramp.elements; e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
        for a, c in stops[1:-1]: k = e.new(a); k.color = (*c, 1)
        return q.outputs[0]
    def range(s, v, a, b, lo=0., hi=1.): q = s.n('ShaderNodeMapRange'); [s.put(q.inputs[i], x) for i, x in enumerate((v, a, b, lo, hi))]; return q.outputs[0]
    def mul(s, a, b): q = s.n('ShaderNodeMix', _data_type='RGBA', _blend_type='MULTIPLY'); q.inputs[0].default_value = 1; s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def mix(s, k, a, b): q = s.n('ShaderNodeMix', _data_type='RGBA'); s.put(q.inputs[0], k); s.put(q.inputs[6], a); s.put(q.inputs[7], b); return q.outputs[2]
    def bump(s, *layers):
        prev = None
        for h, st, d in layers:
            q = s.n('ShaderNodeBump', Height=h, Strength=st, Distance=d)
            if prev: s.put(q.inputs['Normal'], prev)
            prev = q.outputs[0]
        s.put(s.b.inputs['Normal'], prev)
    def set(s, **a): [s.put(s.b.inputs[k.replace('_', ' ')], v) for k, v in a.items()]; return s.m
def steel():
    """锅碗刀斧熔了铸的钢：凹处积着黑，棱上磨得发亮，到处是锤痕和铸疤"""
    m = Mat('steel'); g = m.n('ShaderNodeNewGeometry'); edge = m.range(g.outputs['Pointiness'], .455, .565); big, mid, fine = m.noise(1.1), m.noise(6, 8, .66), m.noise(34, 5); v = m.n('ShaderNodeTexVoronoi', _feature='SMOOTH_F1', Vector=m.co, Scale=8.5).outputs['Distance']
    k = m.f('ADD', m.f('MULTIPLY', edge, .74), m.f('MULTIPLY', m.range(big, .3, .7), .24)); k = m.f('MULTIPLY', k, m.range(mid, .28, .56, .50, 1.06)); c = m.ramp(k, (.12, (.012, .012, .016)), (.48, (.075, .075, .092)), (.80, (.46, .46, .50)), (1, (.84, .84, .88)))
    m.bump((mid, .22, .06), (v, .20, .035), (fine, .16, .012)); return m.set(Base_Color=c, Metallic=1., Roughness=m.f('ADD', m.range(fine, .3, .7, .20, .42), m.f('MULTIPLY', m.range(mid, .55, .35), .22)))
def stone(n, tone=1., soot=True):
    m = Mat(n); a, b, c = m.noise(.8, 9, .66), m.noise(5, 9, .7), m.noise(42, 4); col = m.ramp(a, (.30, tuple(tone * q for q in (.115, .112, .125))), (.52, tuple(tone * q for q in (.21, .205, .225))), (.72, tuple(tone * q for q in (.30, .295, .315)))); col = m.mul(col, m.ramp(b, (.30, (.55, .54, .56)), (.58, (1.05, 1.05, 1.05))))
    if soot: at_ = m.n('ShaderNodeAttribute', _attribute_name='soot').outputs['Fac']; col = m.mix(m.f('MULTIPLY', at_, m.range(b, .25, .7, 1.15, .60)), col, (.012, .011, .015, 1))
    m.bump((b, .55, .05), (c, .30, .012)); return m.set(Base_Color=col, Roughness=m.range(a, .3, .7, .40, .72))
def tile(i, c):
    """磨旧的方砖：有的地方潮，能映出火"""
    m = Mat('tile%d' % i); a, b, d = m.noise(.55, 6), m.noise(4.5, 9, .7), m.noise(30, 4); g = m.n('ShaderNodeNewGeometry').outputs['Random Per Island']; col = m.mul(m.ramp(b, (.28, tuple(q * .50 for q in c)), (.66, tuple(q * 1.35 for q in c))), m.ramp(g, (0, (.60, .60, .62)), (1, (1.25, 1.22, 1.2)))); wet = m.range(a, .50, .62)
    m.bump((b, .40, .035), (d, .22, .010)); return m.set(Base_Color=m.mix(m.f('MULTIPLY', wet, .55), col, (.02, .02, .026, 1)), Roughness=m.f('SUBTRACT', m.range(b, .3, .7, .46, .74), m.f('MULTIPLY', wet, .30)), Specular_IOR_Level=.55)
STEEL, SLAB, TRIM = steel(), stone('slab'), stone('trim', .72, False); BRONZE = Mat('knot'); BRONZE.bump((BRONZE.noise(9), .4, .04)); BRONZE = BRONZE.set(Base_Color=(.12, .10, .09, 1), Metallic=.7, Roughness=.46); BLACK = Mat('black').set(Base_Color=(.02, .02, .024, 1), Metallic=.6, Roughness=.5); JOINT = Mat('joint').set(Base_Color=(.014, .013, .016, 1), Roughness=.9)
TILES = [tile(i, c) for i, c in enumerate(((.066, .052, .058), (.076, .053, .056), (.066, .066, .080)))]; BONES = []
def mesh(n, v, f, m, smooth=False):
    q = bpy.data.meshes.new(n); q.from_pydata([tuple(i) for i in v], [], f); q.materials.append(m); o = bpy.data.objects.new(n, q); S.collection.objects.link(o); q.validate()
    if smooth: q.shade_smooth()
    return o
def fast(n, v, f, m):
    q = bpy.data.meshes.new(n); q.vertices.add(len(v)); q.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); q.loops.add(len(f) * 3); q.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel()); q.polygons.add(len(f)); q.polygons.foreach_set('loop_start', np.arange(0, len(f) * 3, 3)); q.update(calc_edges=True); q.shade_smooth(); q.materials.append(m); o = bpy.data.objects.new(n, q); S.collection.objects.link(o); return o
def tube(P, r, m, n=6):
    v, f = [], []
    for i, c in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = d.cross(V((0, 0, 1)) if abs(d.z) < .9 else V((1, 0, 0))).normalized(); b = d.cross(a); v += [c + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    for i in range(len(P) - 1): f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    return mesh('tube', v, f + [tuple(range(n))[::-1], tuple(range(len(v) - n, len(v)))], m, True)
for n in ('trunk', 'withers', 'left', 'leftwing', 'right', 'rightwing', 'claw', 'skull'): z = np.load(f'{MESH}/{n}.npz'); BONES.append(fast(n, z['v'], z['f'], STEEL))
# ---- 地 ----
TOP = 1.7; mesh('ground', [(-90, -60, -.03), (90, -60, -.03), (90, 120, -.03), (-90, 120, -.03)], [(0, 1, 2, 3)], JOINT); R_ = random.Random(8); bm = {i: ([], []) for i in range(3)}; W_ = 1.02
for i in range(-34, 34):
    for j in range(-26, 44):
        x, y = i * W_ + (.5 * W_ if j % 2 else 0), j * W_ + 8; a = math.radians(-14); X, Y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); q = R_.random(); v, f = bm[0 if q < .42 else 1 if q < .75 else 2]; h = R_.uniform(-.01, .035); tx, ty = R_.uniform(-.02, .02), R_.uniform(-.02, .02); k = len(v)
        for g, dz in ((.055, 0), (.022, -.022), (.012, -.08)):          # 砖边磨圆了一点
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): u, w = sx * (W_ / 2 - g), sy * (W_ / 2 - g); v.append((X + u * math.cos(a) - w * math.sin(a), Y + u * math.sin(a) + w * math.cos(a), h + dz + (tx * sx + ty * sy if dz > -.05 else 0)))
        f += [(k, k + 1, k + 2, k + 3)] + [(k + l + e, k + l + 4 + e, k + l + 4 + (e + 1) % 4, k + l + (e + 1) % 4) for l in (0, 4) for e in range(4)]
for i, (v, f) in bm.items(): mesh('tiles', v, f, TILES[i])
# ---- 台座：台面是真有起伏的石板，缝、缺角、高低都在；火待的地方熏黑 ----
c = [at(450, 475, TOP), at(1035, 645, TOP), at(1050, 235, TOP), at(655, 235, TOP)]; lo = [V((i.x, i.y, 0)) for i in c]; mid = sum(c, V()) / 4; mesh('plinth', [V((i.x, i.y, TOP - .22)) for i in c] + lo, [(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0), (2, 6, 7, 3)], TRIM)
n_ = 430; st = np.linspace(0, 1, n_); s_, t_ = np.meshgrid(st, st, indexing='ij'); C_ = [np.array(i) for i in c]; P_ = ((1 - s_) * (1 - t_))[..., None] * C_[0] + (s_ * (1 - t_))[..., None] * C_[1] + (s_ * t_)[..., None] * C_[2] + ((1 - s_) * t_)[..., None] * C_[3]; e0 = c[1] - c[0]; ang = math.atan2(e0.y, e0.x); ca, sa = math.cos(ang), math.sin(ang); u_ = (P_[..., 0] - C_[0][0]) * ca + (P_[..., 1] - C_[0][1]) * sa; w_ = -(P_[..., 0] - C_[0][0]) * sa + (P_[..., 1] - C_[0][1]) * ca
def smooth_noise(x, y, k, seed): r = np.random.default_rng(seed); q = 0; [q := q + np.sin(x * k * r.normal() * 1.5 + y * k * r.normal() * 1.5 + r.uniform(0, 6)) for _ in range(7)]; return q / 2.6
wob = .05 * smooth_noise(u_, w_, 2.2, 1); row = np.floor((w_ + wob) / 1.72); fw = (w_ + wob) / 1.72 - row; r1 = np.random.default_rng(5); off = r1.uniform(0, 2.6, 64)[(row.astype(int) + 8) % 64]; col = np.floor((u_ + wob + off) / 2.55); fu = (u_ + wob + off) / 2.55 - col; edge = np.minimum(np.minimum(fw, 1 - fw) * 1.72, np.minimum(fu, 1 - fu) * 2.55); idn = ((row * 7 + col * 13).astype(int)) % 97; lift = r1.uniform(-.03, .03, 97)[idn]; ta, tb = r1.uniform(-.018, .018, 97)[idn], r1.uniform(-.018, .018, 97)[idn]
chip = np.clip(smooth_noise(u_, w_, 5.5, 9) - 1.0, 0, 1) * .10 * np.exp(-(edge / .22) ** 2); hz = lift + ta * (fu - .5) * 2 + tb * (fw - .5) * 2 - .11 * np.exp(-(edge / .035) ** 2) - .03 * np.exp(-(edge / .11) ** 2) - chip + .010 * smooth_noise(u_, w_, 3.5, 3) + .005 * smooth_noise(u_, w_, 11, 4); rim = np.minimum(np.minimum(s_, 1 - s_), np.minimum(t_, 1 - t_)) * 13; hz -= .06 * np.exp(-(rim / .08) ** 2); P_[..., 2] = TOP + hz
soot = np.zeros_like(hz)
for x, y, r in ((690, 400, 70), (640, 330, 60), (765, 325, 66), (770, 420, 46), (600, 420, 44), (555, 470, 30), (960, 365, 78), (1015, 315, 56), (930, 300, 60), (1005, 440, 44), (930, 445, 44), (850, 250, 60)): q = at(x, y, TOP); soot = np.maximum(soot, np.exp(-(np.hypot(P_[..., 0] - q.x, P_[..., 1] - q.y) / (r * px(TOP)) * (1 + .35 * smooth_noise(u_, w_, 1.6, int(x)))) ** 2))
soot = np.clip(soot * .95 + .55 * np.exp(-(edge / .06) ** 2), 0, 1); ix = np.arange(n_ * n_).reshape(n_, n_); a_, b_, c_, d_ = ix[:-1, :-1].ravel(), ix[1:, :-1].ravel(), ix[1:, 1:].ravel(), ix[:-1, 1:].ravel(); top = fast('top', P_.reshape(-1, 3), np.concatenate([np.stack([a_, b_, c_], 1), np.stack([a_, c_, d_], 1)]), SLAB); at_ = top.data.attributes.new('soot', 'FLOAT', 'POINT'); at_.data.foreach_set('value', soot.ravel().astype(np.float32))
for a, b in ((0, 1), (3, 0), (1, 2)):          # 沿口、底座各一道线脚，中间一圈编织纹：几股绳上下穿着走
    A_, B_ = c[a], c[b]; d = B_ - A_; L_ = d.length; d.normalize(); out = V((d.y, -d.x, 0)); out = out if out.dot(mid - A_) < 0 else -out
    def slab(t0, t1, z0, z1, o, m): q = [A_ + d * t + out * e for t, e in ((t0, -.05), (t1, -.05), (t1, o), (t0, o))]; w = mesh('slab', [V((i.x, i.y, z)) for z in (z0, z1) for i in q], [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); e = w.modifiers.new('b', 'BEVEL'); e.width = .035; e.segments = 2
    n = max(3, round(L_ / 1.9)); [slab(L_ * i / n + (-.12 if i == 0 else .012), L_ * (i + 1) / n + (.12 if i == n - 1 else -.012), TOP - .22, TOP - .015, .14, TRIM) for i in range(n)]; slab(-.2, L_ + .2, 0, .26, .22, TRIM); slab(0, L_, .26, TOP - .22, .012, BLACK)
    zl, zh, step = .40, TOP - .36, .40; H_ = zh - zl; n = int(L_ / step)
    for lane in range(6):
        pts, k = [], 0; phase = lane * 2 * H_ / 6 * 1.0
        for q in np.arange(0, L_, .05): y = (q * 1.05 + phase) % (2 * H_); y = y if y < H_ else 2 * H_ - y; pts.append(A_ + d * q + out * (.075 + .045 * math.sin(q * 1.05 / H_ * math.pi * 3 + lane * math.pi)) + V((0, 0, zl + y - A_.z)))
        tube(pts, .050, BRONZE, 5)
for x, y, h in ((446, 470, 1.15), (1040, 650, 1.15), (1056, 232, 1.0)):          # 角上的铁桩，绳缆拉着像
    q = at(x, y, TOP); [tube([V((q.x, q.y, TOP - .1)), V((q.x, q.y, TOP + h))], .13, BLACK, 8), tube([V((q.x, q.y, TOP + h - .02)), V((q.x, q.y, TOP + h + .12))], .19, BLACK, 8)]
def cable(a, b, sag=.25): P = [a.lerp(b, i / 24) - V((0, 0, sag * math.sin(i / 24 * math.pi))) for i in range(25)]; tube(P, .022, BLACK, 5)
q = [at(x, y, TOP) + V((0, 0, .95)) for x, y in ((446, 470), (1040, 650), (1056, 232))]; cable(q[0], at(700, 256, 7.8)); cable(q[1], at(884, 300, 7.7)); cable(q[2], at(866, 236, 8.1))
# ---- 摆在雕像旁边的灯：还火那夜，人们把手头的火摆过来（EA-8）。只有小小的灯，不画人 ----
GLASS = [Mat('lamp%d' % i).set(Base_Color=(0, 0, 0, 1), Emission_Color=(*q, 1), Emission_Strength=0.) for i, q in enumerate(((.50, .36, 1), (.66, .54, 1), (.84, .74, 1)))]; SHINE = (.8, 1.7, 3.0); rl = random.Random(21); LAMPS = []
for X, Y, sx, sy, n in ((456, 500, 40, 18, 15), (548, 560, 60, 12, 12), (900, 606, 36, 18, 18), (952, 560, 16, 26, 14), (956, 440, 14, 40, 12), (430, 372, 16, 30, 6)):
    for _ in range(n):
        q = cv(X + rl.gauss(0, sx * .6), Y + rl.gauss(0, sy * .6), 0); h, w = rl.uniform(.09, .14), rl.uniform(.032, .046); a = rl.uniform(0, 1.5); B = [V((w * math.cos(a + k * math.pi / 2), w * math.sin(a + k * math.pi / 2), 0)) for k in range(4)]; box = lambda z0, z1, g, m: mesh('lamp', [q + b * g + V((0, 0, z)) for z in (z0, z1) for b in B], [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m); box(.0, .03, 1.2, BLACK); LAMPS.append(box(.03, .03 + h, 1, GLASS[rl.choice((0, 0, 0, 1, 1, 2))]))
# ---- 光 ----
Lamps = {}
def light(k, P, e, c, r): q = bpy.data.lights.new(k, 'POINT'); q.energy = e; q.color = c; q.shadow_soft_size = r; o = bpy.data.objects.new(k, q); o.location = P; S.collection.objects.link(o); Lamps.setdefault(k, []).append(o)
P1, P2, YE = (.46, .35, 1), (.28, .19, .98), (1, .60, .16)
for k, x, y, z, e, c_, r in (('zL', 690, 395, 3.2, 300, P1, .95), ('zL', 760, 320, 3.0, 200, P1, .8), ('zL', 590, 440, 3.2, 120, P1, .7), ('zL', 640, 250, 6.5, 150, P2, 1.1), ('zR', 960, 365, 3.2, 320, P1, .95), ('zR', 1010, 430, 3.2, 130, P1, .8), ('zR', 1010, 280, 6.0, 170, P2, 1.1), ('zR', 940, 470, 3.0, 100, P1, .6), ('zT', 846, 170, 7.6, 330, P1, 1.2), ('zT', 820, 90, 10.5, 150, P2, 1.2), ('zT', 890, 90, 10.5, 150, P2, 1.2), ('zH', 1000, 560, 6.6, 95, P1, .7), ('zH', 776, 600, 5.0, 46, P1, .5), ('zH', 880, 600, 5.3, 16, P1, .25), ('zH', 520, 520, 4.4, 40, P1, .5)): light(k, at(x, y, z), e, c_, r)
BONEBOX = bpy.data.collections.new('bones'); [BONEBOX.objects.link(o) for o in BONES]
def rim(k, x, y, z, e, c_, r): light(k, at(x, y, z), e * .80, c_, r * .75); Lamps[k][-1].light_linking.receiver_collection = BONEBOX          # 只照骨架：火在身后，棱上一道亮
RL, RW = (.62, .50, 1), (.80, .72, 1)
FLOOR = bpy.data.collections.new('floor'); [FLOOR.objects.link(o) for o in S.objects if o.type == 'MESH' and o not in BONES]
for q in (('zL', 380, 400, 4.0, 170, 1.6), ('zL', 470, 610, 4.2, 150, 1.6), ('zR', 1120, 400, 4.0, 190, 1.6), ('zR', 1090, 620, 4.2, 150, 1.6), ('zH', 760, 740, 4.4, 120, 1.6), ('zT', 640, 120, 6.0, 230, 2.), ('zT', 1010, 120, 6.0, 230, 2.)): light(q[0], at(*q[1:4]), q[4] * .5, (.30, .24, .95), q[5]); Lamps[q[0]][-1].light_linking.receiver_collection = FLOOR          # 火照到四周地上的光
for q in (('zR', 960, 300, 6.4, 520, RW, .9), ('zR', 1000, 420, 5.2, 300, RL, .8), ('zR', 940, 230, 8.6, 300, RW, .7), ('zL', 740, 300, 6.2, 420, RL, .9), ('zL', 690, 420, 4.2, 260, RL, .8), ('zL', 540, 380, 5.0, 240, RL, .8), ('zL', 430, 250, 7.4, 120, RL, .8), ('zT', 846, 120, 9.4, 420, RW, 1.), ('zT', 780, 150, 8.6, 200, RL, .8), ('zT', 930, 150, 8.6, 200, RL, .8), ('zR', 1180, 270, 8.4, 150, RL, .8), ('zR', 1080, 160, 9.6, 120, RL, .8), ('zH', 1010, 600, 6.2, 260, RW, .5), ('zH', 960, 540, 8.2, 220, RW, .5), ('zH', 780, 640, 4.6, 70, RL, .5)): rim(*q)
def area(k, P, aim, e, c_, r): q = bpy.data.lights.new(k, 'AREA'); q.energy = e; q.size = r; q.color = c_; o = bpy.data.objects.new(k, q); o.location = P; o.rotation_euler = (V(aim) - V(P)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o); Lamps.setdefault(k, []).append(o)
for q in (((-12, 8, 20), (0, 15, 4), 150, (.50, .60, 1), 7), ((13, 27, 15), (0, 15, 5), 150, (.42, .50, 1), 5)): area('amb', *q)
for q in (((-10, 20, 15), (0, 15, 6), 420, (.50, .60, 1), 4), ((12, 24, 13), (0, 15, 6), 420, (.46, .54, 1), 4), ((3, -2, 15), (1, 13, 4), 90, (.62, .68, .9), 5)): area('amb', *q); Lamps['amb'][-1].light_linking.receiver_collection = BONEBOX          # 冷月光：左上一片、右后一片勾边，前面补一点，看得清牙
area('front', (4, 1, 13), (1.2, 12.5, 4.5), 150, (.60, .52, .95), 4); Lamps['front'][-1].light_linking.receiver_collection = BONEBOX          # 有火时头前面的一点补光
for k, (X, Y, c_) in LIGHTS.items(): col_ = P1 if c_ == 'pool' else YE; light('p_' + k, cv(X, Y, .9), 210 if c_ == 'pool' else 170, col_, .35); light('p_' + k, cv(X, Y, 3.6), 260 if c_ == 'pool' else 210, col_, .8); light('p_' + k, cv(X, Y, 4.6).lerp(at(846, 420, 5), .22), 420 if c_ == 'pool' else 340, col_, .9); Lamps['p_' + k][-1].light_linking.receiver_collection = BONEBOX          # 骨架朝着他的那一侧被照亮
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; BG = w.node_tree.nodes['Background']; BG.inputs[0].default_value = (.30, .36, .60, 1)
# ---- 火：从 burn.py 的结果里拿进来 ----
FIRES = []; HC = V(np.load(f'{MESH}/skull.npz')['v'].mean(0).tolist())
for path, head in ((FIRE, False), (HEADFIRE, True)):
    if not path: continue
    with bpy.data.libraries.load(os.path.abspath(path) + '/dom.blend') as (a, b): b.objects = ['dom']
    D = b.objects[0]; S.collection.objects.link(D); D.modifiers[0].domain_settings.cache_directory = os.path.abspath(path); FIRES.append(D); M = bpy.data.materials.new('flame'); M.use_nodes = True; t = M.node_tree; t.nodes.clear(); L = t.links.new; N = t.nodes.new; g = N('ShaderNodeAttribute'); g.attribute_name = 'flame'
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (.07, .02, .60, 1); e[1].color = (.95, .82, 1, 1)
    for a, q in ((.35, (.16, .06, 1.)), (.70, (.36, .19, 1.)), (.90, (.62, .46, 1.))): k = e.new(a); k.color = (*q, 1)          # 外缘深紫、里面亮紫、芯子发白
    a, b, k, ou = N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'); a.operation = 'POWER'; a.inputs[1].default_value = 2.8; b.operation = 'MULTIPLY'; b.inputs[1].default_value = float(opt('--burn', '3.4')) * 1.; L(g.outputs['Fac'], r.inputs[0]); L(g.outputs['Fac'], a.inputs[0]); L(a.outputs[0], b.inputs[0]); L(r.outputs[0], k.inputs[0]); out_ = b.outputs[0]
    if not head and HEADFIRE:          # 主火在头附近让开，换成头自己那一份
        q, d, w_ = N('ShaderNodeNewGeometry'), N('ShaderNodeVectorMath'), N('ShaderNodeMapRange'); d.operation = 'DISTANCE'; d.inputs[1].default_value = HC; w_.inputs[1].default_value = 1.5; w_.inputs[2].default_value = 2.3; c2 = N('ShaderNodeMath'); c2.operation = 'MULTIPLY'; L(q.outputs['Position'], d.inputs[0]); L(d.outputs['Value'], w_.inputs[0]); L(w_.outputs[0], c2.inputs[0]); L(out_, c2.inputs[1]); out_ = c2.outputs[0]
    L(out_, k.inputs[1]); L(k.outputs[0], ou.inputs['Volume']); D.data.materials.clear(); D.data.materials.append(M)
k = bpy.data.cameras.new('k'); x0, y0, x1, y1 = VX; Wc, Hc = x1 - x0, y1 - y0; k.sensor_fit = 'HORIZONTAL'; k.sensor_width = 36; k.lens = 36 * F / Wc; k.shift_x = ((x0 + x1) / 2 - 720) / Wc; k.shift_y = -((y0 + y1) / 2 - 450) / Wc; o = bpy.data.objects.new('k', k); o.location = eye; o.rotation_euler = (math.radians(90 - PITCH), 0, 0); S.collection.objects.link(o); S.camera = o; k.clip_end = 400
S.render.engine = 'CYCLES'; S.cycles.use_denoising = True; S.cycles.max_bounces = 4; S.cycles.volume_bounces = 0; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', True) for d in pr.devices]; S.cycles.device = 'GPU'; S.cycles.denoising_use_gpu = True
for q in opt('--set', '').split(','):          # 临时改渲染设置，如 volume_biased=1
    if q: i, v = q.split('='); setattr(S.cycles, i, type(getattr(S.cycles, i))(float(v)))
S.render.resolution_x, S.render.resolution_y = round(Wc * SCALE), round(Hc * SCALE); S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '16'; S.render.image_settings.color_mode = 'RGB'; os.makedirs(OUT, exist_ok=True); S.render.use_persistent_data = True
def shoot(name): S.render.filepath = os.path.join(OUT, name + '.exr'); bpy.ops.render.render(write_still=True)
for name in [q for q in ONLY if q not in ('pos', 'mask')]:
    on = {'fire': ('zL', 'zR', 'zT', 'zH', 'front')}.get(name, (name,) if name != 'zH' else ('zH', 'front'))
    for g, L in Lamps.items():
        for o in L: o.hide_render = g not in on
    BG.inputs[1].default_value = .020 if name == 'amb' else 0; [setattr(q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', e if name == 'lamps' else 0) for q, e in zip(GLASS, SHINE)]
    for D in FIRES: D.hide_render = name != 'fire'; D.visible_camera = False          # 火本身由 march.py 画，这里只借它的光
    if FIRES: S.frame_set(FRAME)
    S.cycles.samples = int(opt('--samples', 24 if name.startswith(('p_', 'z')) else 96)); shoot(name)
if 'pos' in ONLY:          # 每个像素看到的东西在哪（三维坐标加 100）：march.py 靠它知道火该被骨头挡在哪
    H = bpy.data.materials.new('where'); H.use_nodes = True; t = H.node_tree; t.nodes.clear(); q, g, v = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeNewGeometry'), t.nodes.new('ShaderNodeVectorMath'); v.inputs[1].default_value = (100, 100, 100); t.links.new(g.outputs['Position'], v.inputs[0]); t.links.new(v.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); kept = [(o, o.data.materials[0]) for o in S.objects if o.type == 'MESH']
    for o, _ in kept: o.data.materials[0] = H
    for L in Lamps.values():
        for o in L: o.hide_render = True
    BG.inputs[1].default_value = 0; S.cycles.samples = 1; S.cycles.use_denoising = False; S.cycles.pixel_filter_type = 'BOX'; S.cycles.filter_width = .01; S.render.image_settings.color_depth = '32'; shoot('pos'); S.render.image_settings.color_depth = '16'; S.cycles.use_denoising = True
    for o, m in kept: o.data.materials[0] = m
if 'mask' in ONLY:          # 骨架的遮罩：白的是骨头
    H = bpy.data.materials.new('w1'); H.use_nodes = True; H.node_tree.nodes.clear(); q = H.node_tree.nodes.new('ShaderNodeEmission'); H.node_tree.links.new(q.outputs[0], H.node_tree.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for o in S.objects:
        if o.type == 'MESH' and o not in BONES: o.hide_render = True
        elif o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(H)
    BG.inputs[1].default_value = 0; S.cycles.samples = 16; shoot('mask')
