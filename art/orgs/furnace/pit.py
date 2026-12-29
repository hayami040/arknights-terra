"""首屏的底：从上往下看魂灵熔炉的炉口。照巴别塔 PV 0:06.3（白热的炉心、肋条圈、金边、断续短格、刺进来的黑刺、冷铁）和还魂记 PV 0:28.9（斜俯、看得见炉壁、两道栏杆）。
用法（经 pit.sh 排队）：pit.py -- 横|竖 [倍数 2] [采样 96] [哪几遍 火,冷,窗]
整座炉子只搭一遍，三种光各渲一遍（火、冷光、窗缝），亮和暗两张由 pit_paint.py 按比例合，不用重渲。
透视镜头。人的座位（seats.json）是在画面上定的，这里反过来找它在铁台上的哪一点，所以网页里的头像正好嵌进铁座。1 个单位 = 设计稿 100 像素（在里圈铁台那个高度上）。"""
import bpy, bmesh, sys, math, random, pathlib, json
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; HERE = ROOT / 'art/orgs/furnace'
A = sys.argv[sys.argv.index('--') + 1:]; WAY = A[0]; ZOOM = float(A[1]) if len(A) > 1 else 1.; SPP = int(A[2]) if len(A) > 2 else 64; PASS = A[3].split(',') if len(A) > 3 else ['火', '冷', '窗']
WIDE = WAY == '横'; SEATS = json.load(open(HERE / 'seats.json'))[WAY]
# 画面上的半径：炉心、肋条里外、金边、里圈铁台外沿、短格里外、外圈的人、冷铁外沿
P = dict(core=.96, rib0=1.80, rib=2.54, rim=2.73, deck=4.13, cell0=4.20, cell=4.46, seat=5.45, cold=6.02, W=2320, H=1300, pitch=43.5, S=1.) if WIDE else dict(core=.64, rib0=1.19, rib=1.67, rim=1.80, deck=2.86, cell0=2.91, cell=3.07, seat=3.46, cold=3.90, W=1400, H=1500, pitch=90., S=.66)
S, D = P['S'], 28.; p_ = math.radians(P['pitch']); s_, c_ = math.sin(p_), math.cos(p_); K = .688 if WIDE else 1.
F, U = np.array([0, c_, -s_]), np.array([0, s_, c_])          # 镜头朝哪、画面的上边是哪
r = random.Random(11); rng = np.random.default_rng(11); s = bpy.context.scene; TAU = 2 * math.pi
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete()
lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))

# ---------- 画面和炉子的对应 ----------
CAM = np.zeros(3)
def aim(ty): global CAM; CAM = np.array([0, ty, 0]) - F * D
def proj(q): v = np.asarray(q, float) - CAM; d = v @ F; return np.array([D * v[0] / d, D * (v @ U) / d]), d
def unproj(x, y, z): d = F + np.array([1., 0, 0]) * x / D + U * y / D; return CAM + d * (z - CAM[2]) / d[2]
def rw(R, z): return R * (D - z * s_) / D / math.sqrt(1 + (R * c_ / D) ** 2)          # 画面上这么宽的一圈，在高 z 的地方真半径是多少
def middle(R, z): q = rw(R, z); return (proj((0, q, z))[0][1] + proj((0, -q, z))[0][1]) / 2
def solve(f, a, b):
    for _ in range(60): m = (a + b) / 2; a, b = (m, b) if (f(a) > 0) == (f(m) > 0) else (a, m)
    return (a + b) / 2
SEAT0 = 3.62 if WIDE else 2.52
def go(ty): aim(ty); return middle(SEAT0, 0.)
aim(solve(go, -2, 2)); ZOUT = solve(lambda z: middle(P['seat'], z), -.5, 1.5) if WIDE else .34; ZC = solve(lambda z: middle(P['core'], z) - SEATS['core'][1], -3., .5) if WIDE else -.92
print('外圈高', round(ZOUT, 3), '炉心低', round(ZC, 3))
# 铁台的高：里圈平的，过了短格是一圈往外抬的坡（像看台），人坐在坡上
STEP = .16 * S; R1, R2, R3 = rw(P['cell'], STEP), rw(P['seat'], ZOUT), rw(P['cold'], ZOUT * 1.2); SLOPE = (ZOUT - STEP) / (R2 - R1)
def zd(R): return 0. if R < R1 - .28 * S else STEP * min(1, (R - R1 + .28 * S) / (.28 * S)) if R < R1 else STEP + (R - R1) * SLOPE
def ground(x, y, up=0.):
    z = 0.
    for _ in range(12): q = unproj(x, y, z); z = zd(math.hypot(q[0], q[1])) + up
    return q

# ---------- 料子 ----------
class Mat:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True; self.t = self.m.node_tree; self.b = self.t.nodes['Principled BSDF']; g = self.n('ShaderNodeNewGeometry'); self.isle = g.outputs['Random Per Island']; self.normal = g.outputs['Normal']
        self.p = self.n('ShaderNodeTexCoord').outputs['Object']; q = self.n('ShaderNodeSeparateXYZ', Vector=self.p); self.x, self.y, self.z = q.outputs; self.R = self.f('SQRT', self.f('ADD', self.f('MULTIPLY', self.x, self.x), self.f('MULTIPLY', self.y, self.y))); self.a = self.f('ARCTAN2', self.x, self.y)
    def n(self, kind, **kw):
        q = self.t.nodes.new(kind)
        for k, v in kw.items():
            k = k.replace('_', ' ')
            if k in q.inputs: self.put(q.inputs[k], v)
            else: setattr(q, k.replace(' ', '_'), v)
        return q
    def put(self, i, v): self.t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def f(self, op, a, b=0., c=0.): q = self.n('ShaderNodeMath', operation=op); [self.put(q.inputs[i], v) for i, v in enumerate((a, b, c)[:len(q.inputs)])]; return q.outputs[0]
    def step(self, v, a, b, lo=0., hi=1.): q = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [self.put(q.inputs[i], x) for i, x in enumerate((v, a, b, lo, hi))]; return q.outputs[0]
    def noise(self, v, scale, detail=6, rough=.6, warp=0.): return self.n('ShaderNodeTexNoise', Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=warp).outputs[0]
    def mix(self, k, a, b, blend='MIX'):
        q = self.n('ShaderNodeMix', data_type='RGBA', blend_type=blend); self.put(q.inputs[0], k); [self.put(q.inputs[i], v if isinstance(v, bpy.types.NodeSocket) else (*lin(v), 1)) for i, v in ((6, a), (7, b))]; return q.outputs[2]
    def vec(self, a, b, c): q = self.n('ShaderNodeCombineXYZ'); [self.put(q.inputs[i], v) for i, v in enumerate((a, b, c))]; return q.outputs[0]

def iron(name, base, rust, wear, rough=.42, metal=.9, eaten=.50, bump=.5, vary=.30, edge=.010, scale=1., glow=None, grain=.5):
    """旧铁：底色上咬着锈，圆周方向有磨痕，棱边磨亮，缝里积黑，一块块深浅不一；有几片是油润的，会反一道光"""
    q = Mat(name); sh = q.f('MULTIPLY', q.isle, 37.); place = q.n('ShaderNodeVectorMath', operation='ADD'); q.put(place.inputs[0], q.p); q.put(place.inputs[1], q.vec(sh, 0., sh)); v = place.outputs[0]
    big = q.noise(v, 1.9 * scale, 9, .66, .6); fine = q.noise(v, 24 * scale, 7, .62); pit = q.noise(v, 70 * scale, 3, .5); streak = q.noise(q.vec(q.f('MULTIPLY', q.R, 34. * scale), q.f('MULTIPLY', q.a, 9.), q.f('MULTIPLY', q.z, 34.)), 1., 6, .78, .8); streak = q.f('ADD', .5, q.f('MULTIPLY', q.f('SUBTRACT', streak, .5), grain))
    bit = q.f('ADD', big, q.f('MULTIPLY', q.f('SUBTRACT', fine, .5), .55)); rusty = q.step(bit, eaten, eaten + .16)
    bev = q.n('ShaderNodeBevel', Radius=edge, samples=4); dot = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.put(dot.inputs[0], bev.outputs[0]); q.put(dot.inputs[1], q.normal); worn = q.f('MULTIPLY', q.step(q.f('SUBTRACT', 1., dot.outputs['Value']), .015, .16), q.step(fine, .36, .56))
    ao = q.step(q.n('ShaderNodeAmbientOcclusion', Distance=.16, samples=4).outputs['AO'], .15, .95, .22, 1.)
    c = q.mix(q.step(streak, .3, .75), base, q.mix(.35, base, wear)); c = q.mix(rusty, c, q.mix(fine, rust, q.mix(.6, rust, '#120b08'))); c = q.mix(q.f('MULTIPLY', worn, .85), c, wear); tone = q.f('MULTIPLY', ao, q.step(q.isle, 0., 1., 1 - vary, 1 + vary)); c = q.mix(1., c, q.vec(tone, tone, tone), 'MULTIPLY'); q.put(q.b.inputs['Base Color'], c)
    oily = q.step(q.noise(v, 1.1 * scale, 4, .5), .52, .66); ro = q.f('ADD', rough, q.f('MULTIPLY', q.f('SUBTRACT', streak, .5), .30)); ro = q.f('ADD', ro, q.f('MULTIPLY', rusty, .30)); ro = q.f('SUBTRACT', ro, q.f('MULTIPLY', oily, .15)); q.put(q.b.inputs['Roughness'], q.n('ShaderNodeClamp', Value=ro, Min=.16, Max=.95).outputs[0]); q.put(q.b.inputs['Metallic'], q.f('MULTIPLY', metal, q.f('SUBTRACT', 1., q.f('MULTIPLY', rusty, .75))))
    h = q.f('ADD', q.f('MULTIPLY', fine, .6), q.f('ADD', q.f('MULTIPLY', pit, .35), q.f('ADD', q.f('MULTIPLY', streak, .30), q.f('MULTIPLY', rusty, .5)))); q.put(q.b.inputs['Normal'], q.n('ShaderNodeBump', Strength=bump, Distance=.010, Height=h).outputs[0])
    if glow: q.put(q.b.inputs['Emission Color'], (*lin(glow[0]), 1)); q.b.inputs['Emission Strength'].default_value = glow[1]
    return q.m
def under(q, pad=.05): x, y = proj(q)[0]; return any(a - pad < x < c + pad and b - pad < y < d + pad for a, b, c, d in SEATS['labels'] + SEATS['groups'])          # 这一点在画面上是不是被名字压着
LAMPS = []          # (料子的插口, 多亮, 哪一遍)
def shine(name, c, e, which, dirt=0.):
    q = Mat(name); q.b.inputs['Base Color'].default_value = (.01, .01, .01, 1)
    if dirt: sh = q.f('MULTIPLY', q.isle, 91.); k = q.noise(q.n('ShaderNodeVectorMath', operation='ADD').outputs[0], 1.); g = q.step(q.noise(q.p, 9., 6, .7), .30, .66, 1 - dirt, 1.); c1 = q.mix(q.step(q.noise(q.p, 5., 3, .5), .35, .65), c[0], c[1]); e_ = q.f('MULTIPLY', g, q.step(q.isle, 0., 1., .35, 1.)); c1 = q.mix(1., c1, q.vec(e_, e_, e_), 'MULTIPLY'); q.put(q.b.inputs['Emission Color'], c1)
    else: q.b.inputs['Emission Color'].default_value = (*lin(c), 1)
    q.b.inputs['Emission Strength'].default_value = e; LAMPS.append((q.b.inputs['Emission Strength'], e, which)); return q.m
MT = dict(
    collar=iron('炉唇', '#2a1a12', '#5e2c12', '#d89a58', .38, .9, .56), step=iron('炉阶', '#2c211a', '#5a2f18', '#cf9a62', .36, .95, .52), step2=iron('炉阶2', '#1a1411', '#40210f', '#a8764a', .44, .9, .50), tube=iron('环管', '#3a2a1f', '#5c321a', '#e0aa6c', .26, 1., .60, .3),
    rib=iron('肋', '#83592f', '#7a401b', '#f2c384', .34, .95, .58, grain=.3), web=iron('肋腹', '#2a1d14', '#4c2712', '#a8744a', .45, .9, .5), rim=iron('金边', '#b07a34', '#8a4a1c', '#ffd592', .32, .95, .60, .4, .2, .012, grain=.3, glow=('#ff9a2e', .035)), slat=iron('百叶', '#1f1814', '#3c2010', '#8a6242', .5, .85, .5), hole=iron('缝', '#060505', '#0a0706', '#120c0a', .9, .1, .5),
    deck=iron('台', '#231c18', '#3d2417', '#8c6c50', .44, .88, .53, .5, .26, grain=.35), deck2=iron('台2', '#1a1614', '#331e14', '#77593f', .50, .84, .50, .5, .26, grain=.35), grate=iron('格栅', '#2e241c', '#4a2a18', '#c69560', .34, .95, .58),
    cold=iron('冷铁', '#232c30', '#2c2826', '#93a8b0', .40, .9, .53, .55, .34, grain=.28), cold2=iron('冷铁2', '#171d20', '#26201d', '#74878e', .48, .85, .50, .55, .34, grain=.28), beam=iron('梁', '#1b1f21', '#3a2519', '#90999a', .46, .85, .47, .55, .34, grain=.25), pipe=iron('管', '#2a2725', '#43291b', '#a59a8c', .30, .95, .56, .3),
    seat=iron('铁座', '#5b4a3a', '#5a3520', '#e8c79c', .38, .92, .60, .3, .1, .014, grain=.3), rock=iron('源石', '#050506', '#170c07', '#6a4128', .50, .2, .60, 1.4, .5, .02, 1.6, grain=.2), crumb=iron('碎铁', '#1d1c1c', '#4a2512', '#9a7a5c', .5, .7, .42),
    win=shine('窗', ('#ffb23c', '#ffdf96'), 5.0, '窗', .75), slit=shine('短格', ('#e87a1e', '#ffb245'), 1.5, '窗', .8), ember=shine('余烬', ('#ff6a14', '#ffb04a'), 3.2, '窗', .6), hot=shine('肋下的火', ('#ff6a18', '#ffa63c'), 2.2, '火', .6))
SOFT = ('win', 'slit', 'ember', 'hot', 'hole', 'crumb', 'rock')

# ---------- 造型 ----------
M = {k: ([], []) for k in MT}
def add(k, v, f): V, Q = M[k]; o = len(V); V.extend(tuple(map(float, q)) for q in v); Q.extend(tuple(i + o for i in q) for q in f)
def at(R, t, z=0.): return (R * math.sin(t), R * math.cos(t), z)
def seg(k, r0, r1, z0, z1, a0=0., a1=TAU, step=.03, top=None, low=None):
    """一段弧形的块：半径 r0 到 r1，底 z0，里沿顶 z1，外沿顶 top（斜面），外沿底 low"""
    full = a1 - a0 > 6.28; n = max(1, math.ceil((a1 - a0) / step)); v = []; zt = z1 if top is None else top; zl = z0 if low is None else low
    for i in range(n + 1): t = a0 + (a1 - a0) * i / n; v += [at(r0, t, z0), at(r1, t, zl), at(r1, t, zt), at(r0, t, z1)]
    f = []
    for i in range(n): b = 4 * i; f += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    if not full: f += [(3, 2, 1, 0), (4 * n, 4 * n + 1, 4 * n + 2, 4 * n + 3)]
    add(k, v, f)
def bar(k, p, q, w, h=None, roll=0.):
    """两点之间一根方料"""
    h = h or w; p, q = np.asarray(p, float), np.asarray(q, float); d = q - p; d /= np.linalg.norm(d) or 1; u = np.cross((0, 0, 1.), d); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1., 0, 0]); c = np.cross(d, u); u, c = u * math.cos(roll) + c * math.sin(roll), c * math.cos(roll) - u * math.sin(roll)
    add(k, [o + (x * u * w + y * c * h) / 2 for o in (p, q) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)])
def tube(k, pts, w, n=8):
    pts = [np.asarray(q, float) for q in pts]; v = []
    for i, q in enumerate(pts): d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d) or 1; u = np.cross((0, 0, 1.), d); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1., 0, 0]); c = np.cross(d, u); v += [q + w * (u * math.cos(j * TAU / n) + c * math.sin(j * TAU / n)) for j in range(n)]
    add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(pts) - 1) for j in range(n)])
def ring(k, R, z, w, n=8, a0=0., a1=TAU, step=.022): c = max(2, math.ceil((a1 - a0) / step)); tube(k, [at(R, a0 + (a1 - a0) * i / c, z) for i in range(c + 1)], w, n)
def cut(lo, hi, least=.08, gap=.004, a=0.):
    """一圈切成长短不一的几段，给出每段的起止"""
    t = a + r.uniform(0, hi); e = t + TAU - 1e-6
    while t < e:
        w = min(r.uniform(lo, hi), e - t); w = e - t if e - t - w < least else w; yield t + gap, t + w - gap; t += w
def bolt(k, R, t, z, w): seg(k, R - w, R + w, z - .01, z + w * .9, t - w / R, t + w / R, .5)
def crystal(k, pts, w, n=6, rough=.16, seed=0):
    """源石刺：棱面分明，粗细不匀，头上收成尖"""
    g = random.Random(seed); pts = [np.asarray(q, float) for q in pts]; N = len(pts); base = [g.uniform(.72, 1.25) for _ in range(n)]; turn = g.uniform(0, 6); v = []
    for i, q in enumerate(pts):
        t = i / (N - 1); d = pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]; d /= np.linalg.norm(d); u = np.cross((0, 0, 1.), d); u /= np.linalg.norm(u); c = np.cross(d, u); m = w * t ** .72 * (1 + g.uniform(-rough, rough))
        v += [q + m * base[j] * (1 + g.uniform(-rough, rough) * .6) * (u * math.cos(turn + j * TAU / n) + c * math.sin(turn + j * TAU / n)) for j in range(n)]
    add(k, v, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(N - 1) for j in range(n)] + [tuple(range(n))])

# ---------- 炉心到肋条：一级一级往上的炉阶 ----------
Zr = -.36 * S if WIDE else -.40 * S; RC = rw(P['core'], ZC); R0 = rw(P['rib0'], Zr); RB = rw(P['rib'], 0); RM = rw(P['rim'], 0)
seg('hole', 0., R0 + .1, ZC - .5, ZC - .45)
marks = [0, .16, .30, .42, .60, .72, 1.]; N0 = len(marks) - 1; prev = ZC - .02
seg('collar', RC, RC + .055 * S, ZC - .3, ZC + .045 * S)
for i in range(N0):
    a, b = [RC + .06 * S + (R0 - RC - .06 * S) * q for q in marks[i:i + 2]]; z = ZC + (Zr - ZC) * (.06 + .94 * ((i + 1) / N0) ** 1.05); kind = ('step', 'step2', 'step', 'step2', 'step', 'step2')[i]
    for t0, t1 in cut(.22, .70, .15, .005 / (i + 1)):
        dz = r.uniform(-.010, .006) * S; seg(kind, a, b - .010 * S, prev - .25, z + dz, t0, t1, .03, z + dz - .012 * S)
        if i in (1, 4): [seg('step2', a + .016 * S, b - .03 * S, z + dz - .012 * S, z + dz + .020 * S, q, q + .010, .02) for q in np.arange(t0 + .02, t1 - .02, .034 if i == 1 else .026)]          # 一圈细齿
        if i in (3, 5): [bolt('tube', b - .036 * S, q, z + dz - .01 * S, .011 * S) for q in np.arange(t0 + .04, t1 - .02, .115)]
        if i in (0, 2, 5) and r.random() < .55: q = r.uniform(t0, max(t0, t1 - .12)); seg('hole', a + .3 * (b - a), a + .8 * (b - a), z - .02 * S, z + dz + .003 * S, q + .01, q + r.uniform(.05, .11), .02)
    if i in (0, 2, 3, 5): ring('tube', b - .004 * S, z + .012 * S, (.017 if i in (2, 5) else .012) * S)
    if i in (2, 5):                                                    # 炉壁上竖着的浅槽
        for g in range(72): t = g / 72 * TAU; seg('step2', a - .014 * S, a + .002, prev, z - .012 * S, t, t + .030, .02)
    prev = z
for i in range(7): t = r.uniform(0, TAU); q = r.choice((.36, .66, .86)); R = RC + (R0 - RC) * q; ring('pipe', R, ZC + (Zr - ZC) * (q + .10) + .02 * S, .016 * S, 7, t, t + r.uniform(.3, 1.1))

# ---------- 肋条圈 ----------
NB = 32; z0, z1 = Zr + .05 * S, -.015 * S; dt = TAU / NB
seg('hole', R0 - .02, RM, Zr - .55 * S, Zr - .50 * S); ring('rim', R0 + .012 * S, Zr + .035 * S, .026 * S); seg('step', R0 - .05 * S, R0 + .02 * S, Zr - .5 * S, Zr + .02 * S)
for i in range(NB):
    t = (i + .5) * dt; lean = r.uniform(-.004, .004)
    bar('rib', at(R0, t, z0), at(RB + .02 * S, t + lean, z1), .068 * S, .026 * S); bar('web', at(R0, t, z0 - .075 * S), at(RB, t + lean, z1 - .075 * S), .022 * S, .14 * S); bar('rib', at(R0, t, z0 - .15 * S), at(RB, t + lean, z1 - .15 * S), .056 * S, .018 * S)
    for q in (.16, .5, .84): R = R0 + (RB - R0) * q; seg('rim', R - .012 * S, R + .012 * S, z0 + (z1 - z0) * q, z0 + (z1 - z0) * q + .020 * S, t - .030 * S / R, t + .030 * S / R, .5)
    k = r.random(); a, b = t + .05 * S, t + dt - .05 * S; a, b = t + .10 * dt, t + .90 * dt
    for g in range(9 if k < .86 else 4): f = (g + .6) / 9.4; R = R0 + (RB - R0) * f; z = z0 + (z1 - z0) * f - .20 * S; seg('slat', R, R + .034 * S, z - .012 * S, z + .008 * S, a, b, .03, z - .030 * S, z - .050 * S)          # 斜着的百叶
    if r.random() < .42: f = r.choice((.02, .13, .30)); R = R0 + (RB - R0) * f; seg('hot', R, R + r.uniform(.03, .10) * S, z0 - .34 * S, z0 - .31 * S, a + .01, b - .01 - r.uniform(0, .05), .03)          # 百叶底下漏上来的火
    if k > .86: bar('pipe', at(R0 + .04, t + .25 * dt, z0), at(RB - .03, t + .72 * dt, z1 - .02), .026 * S); bar('slat', at(R0 + .1, t + .6 * dt, z0 - .02), at(RB - .1, t + .35 * dt, z1 - .06), .05 * S, .012 * S)
seg('rim', RB, RM, -.20 * S, .030 * S, step=.02, top=.046 * S); ring('rim', RB + .006 * S, .034 * S, .017 * S); ring('rim', RM - .004 * S, .050 * S, .014 * S); seg('web', RB - .008 * S, RM + .01 * S, -.6 * S, -.19 * S)
for i in range(NB * 2): bolt('rib', (RB + RM) / 2, (i + .5) * dt / 2, .040 * S, .013 * S)
for a, b in cut(.5, 1.1, .3, .004): seg('web', RB + .022 * S, RM - .022 * S, .03 * S, .044 * S, a, b, .02, .052 * S)

# ---------- 火照得到的铁台 ----------
R4 = rw(P['deck'], 0); g0 = RM + .02 * S; g1 = RM + .22 * S; seg('hole', RM - .01, R1, -.16 * S, -.13 * S); seg('hot', g0 + .02 * S, g1 - .05 * S, -.128 * S, -.120 * S)
for i in range(300): t = i / 300 * TAU; seg('grate', g0, g1, -.05 * S, -.006 * S, t, t + .0085, .5)          # 金边外一圈细格栅，底下透一点火
ring('grate', g1, -.002, .012 * S)
cols = [g1 + .015 * S, g1 + (R4 - g1) * .36, g1 + (R4 - g1) * .70, R4]
for j in range(3):
    for t0, t1 in cut(.20, .52, .1, .0035):
        a, b = cols[j] + .006, cols[j + 1] - .006; z = r.uniform(-.012, .004) * S; k = r.choice(('deck', 'deck', 'deck2')); seg(k, a, b, -.12 * S, z, t0, t1, .025)
        for R in (a + .030 * S, b - .030 * S): [bolt('deck2', R, q, z, .0085 * S) for q in (t0 + .018, (t0 + t1) / 2, t1 - .018)]
        if r.random() < .20: n = 7; [seg('hole', a + (b - a) * (.2 + .6 * g / n), a + (b - a) * (.2 + .6 * (g + .45) / n), z - .02, z + .0025, t0 + .25 * (t1 - t0), t0 + .75 * (t1 - t0), .02) for g in range(n)]
        elif r.random() < .25: q = r.uniform(.2, .5); seg('deck2', a + .12 * (b - a), a + .88 * (b - a), z, z + .012 * S, t0 + q * (t1 - t0), t0 + (q + .3) * (t1 - t0), .02)
for h, w in ((.075, .009), (.155, .012)): ring('tube', R4 + .02 * S, h * S, w * S, 7)          # 两道栏杆
for i in range(90): t = i / 90 * TAU; bar('rib', at(R4 + .02 * S, t, -.05), at(R4 + .02 * S, t, .155 * S), .013 * S)

# 断续的一圈短格：嵌在往外抬的斜面里
seg('web', R4 + .05 * S, R1 + .02, -.12 * S, -.02 * S, top=STEP - .02 * S); C0, C1 = R1 - .235 * S, R1 - .035 * S; zc = lambda R: STEP * (R - R1 + .28 * S) / (.28 * S); NC = 132; phase = [r.uniform(0, 6) for _ in range(3)]
for i in range(NC):
    t = i / NC * TAU; w = TAU / NC; bar('deck2', at(C0 - .02, t, zc(C0) + .006), at(C1 + .02, t, zc(C1) + .006), .042 * S if i % 6 else .085 * S, .045 * S)
    lit = .55 + .30 * math.sin(t * 2 + phase[0]) + .25 * math.sin(t * 5 + phase[1]); seg('slit' if r.random() < lit and not under(at((C0 + C1) / 2, t + .5 * w, zc((C0 + C1) / 2))) else 'hole', C0, C1, zc(C0) - .05, zc(C0) - .012 * S, t + .2 * w, t + .8 * w, .03, zc(C1) - .012 * S, zc(C1) - .05)
for R in (C0 - .02 * S, C1 + .02 * S): ring('grate', R, zc(R) + .010 * S, .012 * S)

# ---------- 冷铁：一圈往外抬的坡 ----------
c0, c1 = R1 + .01, R3; seg('hole', c0, c1 + .6, zd(c0) - .2, zd(c0) - .15, top=zd(c1) - .1, low=zd(c1) - .2); lanes = [0, .20, .56, .80, 1.]
for j in range(4):
    a, b = c0 + (c1 - c0) * lanes[j] + .008, c0 + (c1 - c0) * lanes[j + 1] - .008
    for t0, t1 in cut(.12, .46, .08, .003):
        dz = r.uniform(-.022, .010) * S; k = r.choice(('cold', 'cold', 'cold2')); seg(k, a, b, zd(a) - .16, zd(a) + dz, t0, t1, .025, zd(b) + dz, zd(b) - .16); m = lambda q: a + (b - a) * q; e = lambda q: zd(m(q)) + dz
        for q in (.10, .90): [bolt('cold2', m(q), x, e(q), .009 * S) for x in (t0 + .014, t1 - .014)]
        if r.random() < .30: n = 6; x = r.uniform(.12, .4) * (t1 - t0); [seg('hole', m(.18 + .64 * g / n), m(.18 + .64 * (g + .45) / n), e(.3) - .05, e(.18 + .64 * g / n) + .003, t0 + x, t0 + x + .4 * (t1 - t0), .02, e(.18 + .64 * (g + .45) / n) + .003) for g in range(n)]
        elif r.random() < .35: x = r.uniform(.1, .5) * (t1 - t0); seg('cold2', m(.12), m(.86), e(.12) - .02, e(.12) + .022 * S, t0 + x, t0 + x + .32 * (t1 - t0), .02, e(.86) + .022 * S)
    ring('cold', b + .008, zd(b) + .012 * S, (.014 if j < 3 else .024) * S)
for i in range(9): t = r.uniform(0, TAU); q = r.choice((.22, .55, .79, .97)); R = c0 + (c1 - c0) * q; [ring('pipe', R + g * .055 * S, zd(R) + .03 * S, .019 * S, 7, t + g * .03, t + r.uniform(.5, 1.6)) for g in range(r.choice((1, 2, 3)))]

# ---------- 炉口外面：排水沟、窗缝、一座座铁疙瘩、往上的炉壁 ----------
O = c1 + .10; zo = zd(c1); seg('hole', c1 - .02, O + .5, zo - .8, zo - .7); far = lambda t: max(0., math.cos(t)) ** .8 if WIDE else .35
for i in range(170): t = i / 170 * TAU; bar('cold2', at(c1, t, zo - .02), at(O + .20 * S, t, zo - .02), .020 * S, .05)
W0, W1, zw0, zw1 = O + .20 * S, O + .52 * S, zo - .02, zo + .20 * S; seg('beam', W0, W1, zw0 - .4, zw0 - .02, top=zw1 - .02); w = math.radians(4.4)
for i in range(82):
    t = i * w; deg = math.degrees(t); left = 244 < deg < 308; bar('beam', at(W0 - .01, t, zw0 + .012), at(W1 + .01, t, zw1 + .012), .05 * S, .05)
    if ((left and i % 5 != 2) or (not left and r.random() < .13)) and not under(at((W0 + W1) / 2, t + .5 * w, zw1), .12): n = 3 if left else 1; [seg('win' if left else 'slit', W0 + .03 * S, W1 - .03 * S, zw0, zw0 + .008, t + w * (.10 + g * .29), t + w * (.10 + g * .29 + .25), .03, zw1 + .008) for g in range(n)]
    else: seg('cold2', W0 + .03 * S, W1 - .03 * S, zw0 - .03, zw0 + .002, t + w * .12, t + w * .88, .03, zw1 + .002)
for R, z in ((W0 - .01, zw0 + .02), (W1 + .02, zw1 + .03)): ring('cold', R, z, .022 * S)
R = W1 + .05; z = zw1
for tier in range(3):                                                    # 往外一层比一层高；离镜头近的那半边矮下去，不挡人
    deep = (.75, 1.1, 1.6)[tier] * S
    for t0, t1 in cut(.10, .30, .06, .006):
        h = z + (.10 + r.uniform(0, .30) + .55 * far((t0 + t1) / 2) * tier) * S; b = R + deep * r.uniform(.72, 1.); k = r.choice(('cold', 'cold2', 'beam')); ho = h - r.uniform(0, .12) * S; seg(k, R, b, z - .9, h, t0, t1, .03, ho); mid = (t0 + t1) / 2
        top = lambda q, up=0.: h - (h - ho) * q + up; at_ = lambda q: R + (b - R) * q; w = t1 - t0; kind = r.random()
        if kind < .34: [seg('cold2' if g % 2 else 'cold', at_(q), at_(q + .10), top(q) - .04, top(q, .035 * S), t0 + .10 * w, t1 - .10 * w, .02, top(q + .1, .035 * S)) for g, q in enumerate((.14, .32, .50, .68))]
        elif kind < .56:
            n = r.randint(5, 9); seg('hole', at_(.2), at_(.78), top(.2) - .05, top(.2, .002), t0 + .16 * w, t0 + .74 * w, .02, top(.78, .002)); [seg('beam', at_(.18), at_(.80), top(.18) - .02, top(.18, .022 * S), t0 + w * (.16 + .58 * g / n), t0 + w * (.16 + .58 * (g + .42) / n), .02, top(.8, .022 * S)) for g in range(n + 1)]
        elif kind < .76: [tube('pipe', [at(at_(q), t0 + w * (.04 + .92 * j / 8), top(q, .035 * S)) for j in range(9)], .028 * S, 8) for q in (.22, .34, .72)[:r.randint(1, 3)]]
        else: c = at(at_(.5), mid, top(.5, .0)); q = min(b - R, w * R) * .30; [tube('cold2', [np.array(c) + np.array([math.cos(j * TAU / 20) * x, math.sin(j * TAU / 20) * x, .02]) for j in range(21)], .020 * S, 6) for x in (q, q * .62)]; [bar('beam', np.array(c) + np.array([math.cos(j) * q * .2, math.sin(j) * q * .2, .02]), np.array(c) + np.array([math.cos(j) * q, math.sin(j) * q, .02]), .03 * S, .03 * S) for j in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]
        for x in (t0 + .05 * w, t1 - .05 * w): [bolt('cold2', at_(q), x, top(q), .016 * S) for q in (.06, .5, .94)]
        if r.random() < .5: n = r.randint(3, 6); [seg('hole', R - .004, R + .02, z + .03, h - .04, t0 + (t1 - t0) * (.15 + .7 * g / n), t0 + (t1 - t0) * (.15 + .7 * (g + .5) / n), .02) for g in range(n)]
    R += deep * 1.02; z += (.22 + .10 * tier) * S; ring('beam', R - .02, z - .02, .045 * S)
for i in range(7):                                                       # 再往外只剩一道道大环和斜撑
    R += .62 * S; z += .34 * S; seg('beam', R, R + .15 * S, z - .12, z, step=.03); ring('pipe', R - .06, z - .02, .025 * S); n = r.randint(9, 15); q = r.uniform(0, 1)
    for g in range(n): t = (g + q) / n * TAU; bar('beam', at(R + .1, t, z), at(R + .62 * S, t + r.choice((-.05, .05)), z + .34 * S), .07 * S); (g % 3 == 0) and bar('cold2', at(R + .1, t, z), at(R + .62 * S, t + .12, z + .34 * S), .03 * S)
for i in range(10):                                                      # 垂着的缆
    t = r.uniform(0, TAU); d = r.uniform(.12, .5) * r.choice((-1, 1)); a, b = np.array(at(W1 + .2, t, zw1 + .3 * S)), np.array(at(W1 + 3.4 * S, t + d, zw1 + 2. * S)); tube('pipe', [a + (b - a) * q / 16 - np.array([0, 0, 1.]) * math.sin(q / 16 * math.pi) * .5 * S for q in range(17)], .018 * S, 6)

# ---------- 刺进来的源石刺。五道落在段与段之间的空当上，把人分成几段 ----------
def ray(turn, a, b, lift, rise, n, wob=.0, seed=0):
    """沿画面上从炉心出去的一条线走：a、b 是画面上的半径，lift 是离铁台多高。从尖到根"""
    g = random.Random(seed); out = []; bend = g.uniform(-1, 1) * wob
    for i in range(n): q = i / (n - 1); R = a + (b - a) * q; t = (turn + bend * math.sin(q * 3.1) / max(R, 1)) * TAU; x, y = R * math.sin(t), K * R * math.cos(t); out.append(ground(x, y, lift + rise * (R - a)))
    return out
G = SEATS['gaps']; tip = P['rim'] + .16 * S
for i, (g, a, w) in enumerate(((G[0], tip, .13), (G[1], P['cell'] + .10 * S, .11), (G[2], P['cell'] + .10 * S, .10), (G[3], tip + .05 * S, .13), (G[4], tip, .14))):
    crystal('rock', ray(g, a, 13.5 * S + 1, .05 * S, .20, 40, .02, i), w * S * (2.5, 2.6, 2.6, 1.7, 2.3)[i], 7, .30, i)
    for j in range(3): b = a + (.5 + j * .85 + r.uniform(0, .3)) * S; crystal('rock', ray(g + r.choice((-1, 1)) * r.uniform(.003, .007), b, b + r.uniform(1.6, 3.2) * S, .02, .12, 9, .03, 40 + i * 5 + j), w * S * r.uniform(.45, .7), 5, .22, 60 + i * 5 + j)
for i, (g, a, w) in enumerate(((.155, 6.0, .36), (.118, 7.2, .22), (.330, 6.35, .26), (.415, 6.5, .30), (.455, 7.6, .2), (.545, 6.3, .24), (.685, 6.5, .20), (.735, 7.3, .26), (.848, 6.3, .22), (.925, 6.6, .28), (.965, 7.4, .2), (.055, 6.7, .24), (.245, 6.9, .30))):
    a = P['cold'] + (a - 6.02) * S + .12 * S; crystal('rock', ray(g, a, a + 7.5 * S, .10 * S, .26, 20, .05, 100 + i), w * S * 1.7, 6, .22, 100 + i)
    for j in range(2): b = a + r.uniform(.2, 1.4) * S; crystal('rock', ray(g + r.uniform(-.018, .018), b, b + r.uniform(1.5, 3.4) * S, .04, .20, 9, .05, 140 + i * 3 + j), w * S * r.uniform(.4, .8), 5, .24, 180 + i * 3 + j)
# 右上斜插进来的一根断梁：桁架，头上断开
def girder(turn, a, b, w):
    q = ray(turn, a, b, .16 * S, .22, 15, 0, 5); e = [np.array([math.cos(turn * TAU), -math.sin(turn * TAU), 0]) * w / 2 * x for x in (-1, 1)]; up = np.array([0, 0, w * .8])
    for x in e: [bar('beam', q[i] + x + h, q[i + 1] + x + h, .05 * S) for i in range(len(q) - 1) for h in (0, up)]
    for i in range(len(q) - 1): bar('beam', q[i] + e[i % 2], q[i + 1] + e[1 - i % 2], .03 * S); bar('beam', q[i] + e[i % 2] + up, q[i + 1] + e[1 - i % 2] + up, .03 * S); bar('beam', q[i] + e[0] + up, q[i] + e[1] + up, .035 * S); [bar('beam', q[i] + x, q[i] + x + up, .03 * S) for x in e]
    [bar('beam', q[0] + x + up * h, q[0] + x + up * h + np.array([r.uniform(-.1, .1), -.18, r.uniform(-.1, .1)]) * S, .035 * S) for x in e for h in (0, 1)]
girder(.176, P['cold'] + .30 * S, 15 * S, .30 * S); girder(.60, P['cold'] + .75 * S, 14 * S, .24 * S)

# ---------- 碎铁和余烬 ----------
def crumbs(k, n, centre, spread, r0, r1, size):
    for _ in range(n):
        t = rng.normal(centre, spread) * TAU; R = r0 + (r1 - r0) * rng.random() ** 1.4; q = at(R, t); z = zd(R) if R < R3 else zo + (R - R3) * .30; w = size * rng.uniform(.3, 1.) ** 2 * S
        if k == 'ember' and under((q[0], q[1], z), .08): continue
        v = (rng.normal(size=(6, 3)) * .32 + np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, .7), (0, 0, -.5)])) * w; add(k, v + np.array([q[0], q[1], z + w * .3]), [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
for g, n, w in ((.665, 520, .020), (.725, 420, .014), (.80, 260, .02), (.215, 420, .018), (.26, 300, .015), (.34, 420, .022), (.43, 300, .02), (.56, 320, .02), (.90, 220, .02), (.09, 260, .02), (.155, 260, .012)): crumbs('crumb', n, g, w, R3 - .06, R3 + 2.6 * S, .055); crumbs('ember', n // 6, g, w * .8, R3 + .15 * S, R3 + 2.1 * S, .030)
crumbs('crumb', 900, .5, .5, R1 + .05, R3, .014); crumbs('crumb', 500, .5, .5, g1, R4, .011)
[crumbs('crumb', 90, g, .008, tip, R3, .045) for g in (G[0], G[3], G[4])]

# ---------- 铁座：一圈六角铁框，正对着镜头，下沿落在铁台上，两条腿撑住 ----------
for q in SEATS['seats']:
    x, y = q['at']; ro = q['r'] + .066 * S; ri = q['r'] + .004; z = 0.
    if WIDE:
        for _ in range(20): C = unproj(x, y, z); foot = C - U * ro; z = zd(math.hypot(foot[0], foot[1])) + .012 + ro * U[2]
    else: C = ground(x, y, .055 * S)
    m = proj(C)[1] / D; e, u, n = np.array([1., 0, 0]) * m, U * m, -F
    hexa = lambda rad, d: [C + e * rad * math.sin(j * TAU / 6) + u * rad * math.cos(j * TAU / 6) + n * d for j in range(6)]
    th, back = .035 * S, -.065 * S; rings = [hexa(ro, back), hexa(ro, th * .4), hexa(ro - .016 * S, th), hexa(ri + .010 * S, th), hexa(ri, th * .3), hexa(ri, back)]
    add('seat', [v for a in rings for v in a], [(i * 6 + j, i * 6 + (j + 1) % 6, ((i + 1) % 6) * 6 + (j + 1) % 6, ((i + 1) % 6) * 6 + j) for i in range(6) for j in range(6)]); add('hole', hexa(ri + .01, back * .6), [tuple(range(6))])
    for j in range(6): v = C + (e * math.sin(j * TAU / 6) + u * math.cos(j * TAU / 6)) * (ro - .029 * S) + n * th; bar('tube', v - n * .01, v + n * .010 * S, .020 * S)
    if WIDE:
        for j in (2, 4): v = np.array(rings[0][j]); b = v + np.array([0, .10, 0]); b[2] = zd(math.hypot(b[0], b[1])); bar('beam', v, b, .035); bar('beam', v + U * .30, b + np.array([0, .16, 0]), .026)
        f = C - u * ro; bar('seat', (f[0] - .15, f[1] + .03, f[2] + .004), (f[0] + .15, f[1] + .03, f[2] + .004), .10, .024)
    else: seg_ = hexa(ro + .03 * S, -.10 * S), hexa(ro + .03 * S, back); add('beam', [v for a in seg_ for v in a], [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] + [tuple(range(6, 12))])

for k, (v, f) in M.items():
    if not v: continue
    me = bpy.data.meshes.new(k); me.from_pydata(v, [], f); me.validate(); me.update(); o = bpy.data.objects.new(k, me); me.materials.append(MT[k]); s.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if k in ('tube', 'pipe'): me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50))
print('面', sum(len(f) for _, f in M.values()))

# ---------- 火和光 ----------
bpy.ops.mesh.primitive_circle_add(vertices=128, radius=RC + .02, fill_type='NGON', location=(0, 0, ZC)); disc = bpy.context.object; q = Mat('火'); disc.data.materials.append(q.m)
a = q.noise(q.p, 2.6 / S, 6, .62, 1.4); b = q.noise(q.p, 7.5 / S, 5, .6, .8); ramp = q.n('ShaderNodeValToRGB', Fac=q.f('ADD', q.f('MULTIPLY', a, .68), q.f('MULTIPLY', b, .32))); C = ramp.color_ramp
for i, (x, c, e) in enumerate(((.34, '#c4470c', .5), (.44, '#ff8a1e', 1.), (.53, '#ffc65a', 1.8), (.62, '#fff0c4', 3.2))): el = C.elements[i] if i < 2 else C.elements.new(x); el.position = x; el.color = (*[v * e for v in lin(c)], 1)
e = q.n('ShaderNodeEmission', Color=ramp.outputs[0], Strength=5.5); LAMPS.append((e.inputs['Strength'], 5.5, '火')); q.t.links.new(e.outputs[0], q.t.nodes['Material Output'].inputs[0])
SUNS = []
def lamp(kind, where, power, col, size, which, look=None, wide=None):
    l = bpy.data.lights.new('光', kind); l.energy = power; l.color = lin(col); o = bpy.data.objects.new('光', l); o.location = where; s.collection.objects.link(o); SUNS.append((l, power, which))
    if kind == 'AREA': l.shape = 'RECTANGLE'; l.size, l.size_y = size
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if look is not None: from mathutils import Vector; o.rotation_euler = (Vector(look) - Vector(where)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; return o
K2 = S * S
lamp('POINT', (0, 0, ZC + .38 * S), 190 * K2, '#ff9136', .42 * S, '火'); lamp('POINT', (0, 0, .42 * S), 400 * K2, '#ff8a30', .38 * S, '火'); lamp('POINT', (0, 0, 1.7 * S), 560 * K2, '#ff8128', .60 * S, '火')
# 冷光：上方几条长窗，方向取在铁面正好反进镜头的那一边，冷铁上才有一道道白的反光；左上最多
m = np.array([0, c_, s_]) if WIDE else np.array([.25, .30, .92])
for x, y, w, h, e in ((-9, 1.5, 1.0, 9., 900), (-6.4, 3., .5, 7., 420), (-13, 0, 1.4, 9., 900), (7.5, 2., .5, 8., 360), (11.5, 0, 1., 8., 420)): lamp('AREA', tuple(np.array([x * S * 1.35, y, 0]) + m * 17), e * K2 * 1.6, '#a9d0e2', (w, h), '冷', (x * S * .55, 0, 0))
lamp('SUN', (0, 0, 10), .55, '#8fb6c6', .35, '冷', tuple(np.array([.55, -.32, 10 - 1.])))
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*lin('#4a6470'), 1)

# ---------- 镜头 ----------
c = bpy.data.cameras.new('镜头'); o = bpy.data.objects.new('镜头', c); o.location = CAM; o.rotation_euler = (math.radians(90) - p_, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * D / (P['W'] / 100); c.clip_end = 300; s.collection.objects.link(o); s.camera = o
c.dof.use_dof = True; c.dof.focus_distance = D - .2; c.dof.aperture_fstop = 1.; c.dof.aperture_fstop = (c.lens / 1000) / (2 * .16 * S)          # 光圈半径约 .16：高高翘到镜头前的刺和大梁才虚
v = s.view_layers[0]; v.use_pass_z = True; v.use_pass_position = True; R = s.render; R.engine = 'CYCLES'; R.use_persistent_data = True; R.resolution_x, R.resolution_y = round(P['W'] * ZOOM), round(P['H'] * ZOOM); y = s.cycles; y.samples = SPP; y.use_denoising = True; y.max_bounces = 6; y.sample_clamp_indirect = 6; y.use_light_tree = True; y.caustics_reflective = y.caustics_refractive = False; s.view_settings.view_transform = 'Raw'
try: g = bpy.context.preferences.addons['cycles'].preferences; g.compute_device_type = 'METAL'; g.get_devices(); [setattr(d, 'use', True) for d in g.devices]; y.device = 'GPU'
except Exception as x: print('用处理器', x)
import OpenImageIO as oiio
for name in PASS:
    for i, e, which in LAMPS: i.default_value = e if which == name else 0
    for l, e, which in SUNS: l.energy = e if which == name else 0
    w.node_tree.nodes['Background'].inputs[1].default_value = .055 if name == '冷' else 0
    f = ROOT / f'out/orgs/furnace/pit_{WAY}_{name}'; im = R.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; R.filepath = str(f) + '.exr'; bpy.ops.render.render(write_still=True)
    h = oiio.ImageInput.open(str(f) + '.exr'); L = {}; k = 0
    while h.seek_subimage(k, 0):
        q = h.spec(); a = h.read_image(k, 0, 0, q.nchannels, 'float'); L.update({nm: a[..., i] for i, nm in enumerate(q.channelnames)}); k += 1
    h.close(); pick = lambda t, ch: np.stack([next(v for nm, v in L.items() if t in nm and nm.endswith('.' + c)) for c in ch], -1)
    np.savez(str(f) + '.npz', rgb=pick('Combined', 'RGB').astype(np.float16), pos=pick('Position', 'XYZ').astype(np.float16)); pathlib.Path(str(f) + '.exr').unlink(); print('出图', f.name, flush=True)
