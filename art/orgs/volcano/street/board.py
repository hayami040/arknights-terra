"""档案：这个人的路牌走近了看。照活动大厅那枚圆章里的路牌（logos.js 的 street）：斜着的头牌、弯过去的箭头、底下一格一格的字板，加上灯泡和霓虹管。
正投影，一个单位是画面上 100 像素（1440×900）。用法：board.sh 输出.png <house|city|volcano|street> <家里几行> <外面几行> [--w 1440] [--spp 64]
字板有几行就多高；同名 .json 写着每样东西在画面哪里，静帧照它摆字。
网页用的拆成几件渲（--part）：head 头牌连箭头，headtall 竖窗的头牌，board 一块小字板（网页按九宫格拉到要的大小），pole 一截柱子。"""
import bpy, sys, math, random, pathlib, json
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]
A = sys.argv[sys.argv.index('--') + 1:]; OUT = pathlib.Path(A[0]).resolve(); GROUP, HOME, AWAY = A[1], int(A[2]), int(A[3]); opt = lambda k, d: A[A.index(k) + 1] if k in A else d; W, SPP = int(opt('--w', 1440)), int(opt('--spp', 64)); PI = math.pi
PART = opt('--part', None); TALL = PART == 'headtall'
import kit; kit.HAZE.update(near=1e6, far=1e6)
from kit import G, N, rr, along, grow, lin, paint, chrome, plain, glow
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = True; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 4
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = W, round(W * .625); s.view_settings.view_transform = 'Khronos PBR Neutral'
X = lambda x: (x - 720) / 100; Z = lambda y: (450 - y) / 100                          # 画面像素 → 场景

# ── 尺寸 ──
rows = HOME + AWAY; ROW = min(52, max(35.5, (640 - (20 if HOME and AWAY else 0)) / max(rows, 1))) if rows > 6 else 52; GAP = 20 if HOME and AWAY else 0; PAD = 22; H = rows * ROW + GAP + PAD * 2; L, RT = 478, 1362; TOP = max(112, min(230, 470 - H / 2)); BOT = TOP + H; HEAD = [(84, 176), (506, 128), (506, 610), (84, 566)]; HX, HY, HR = 296, 288, 94
if PART in ('head', 'headtall'): TOP = 372 if TALL else 132
if TALL: HEAD = [(40, 86), (704, 58), (704, 322), (40, 298)]; HX, HY, HR = 160, 191, 68
if PART == 'board': rows = 0; L, RT, TOP, BOT = 420, 1020, 300, 600
if PART == 'pole': rows = 0; TOP, BOT = 200, 300
CROP = {'head': (56, 8, 976, 632), 'headtall': (8, 24, 812, 418), 'board': (380, 260, 1060, 640), 'pole': (374, 316, 434, 456)}.get(PART)

# ── 料子 ──
def enamel(name, c, deep, grime=.5):
    """搪瓷铁皮：亮，边上磕掉的地方露铁锈，螺丝底下淌锈水，整面有细细的橘皮"""
    n = N(name); x, y, z = n.split(n.pos); a, f = n.noise(1.6, 5, .6), n.noise(.09, 5, .75); q = n.mix(.35, c, n.ramp(a, (.3, .70), (.7, 1.12)), 'MULTIPLY'); bev = n.new('ShaderNodeBevel', samples=6); bev.inputs[0].default_value = .045; d = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.set(d.inputs[0], bev.outputs[0]); n.set(d.inputs[1], n.nor); e = n.add(d.outputs['Value'], n.mul(n.sub(f, .5), .9)); chip = n.ramp(e, (.62, 1.), (.72, 0.)); drip = n.mul(n.ramp(n.noise(.22, 5, .65, None, (1, 1, .06)), (.58, 0.), (.76, 1.)), n.ramp(n.noise(1.1, 3), (.45, 0.), (.6, 1.))); q = n.mix(n.mul(drip, grime), q, deep); q = n.mix(n.ramp(n.noise(.05, 2, .9), (.70, 0.), (.76, .5)), q, deep); q = n.mix(chip, q, n.ramp(f, (.35, '#3b2018'), (.6, '#7d452a'))); q = n.mix(.5, q, n.ramp(n.ao(.35), (.1, .35), (.8, 1.)), 'MULTIPLY')
    return n.done(q, n.add(.16, n.mul(chip, .5), n.mul(drip, .22), n.mul(f, .06)), n.bump(n.add(n.mul(n.noise(.05, 2), .25), n.mul(chip, -1.4)), .006), 0, .6)
def lightboard(name):
    """字板：后面三根灯管，靠近灯管的地方亮，边角暗一点；面上有积的灰和几道划痕"""
    n = N(name); x, y, z = n.split(n.pos); mid = (Z(TOP) + Z(BOT)) / 2; h = (Z(TOP) - Z(BOT)); k = max(1, round(h / 1.9)); w = n.op('COSINE', n.mul(n.sub(z, mid), 2 * PI * k / h)); w = n.mul(w, -1 if k % 2 == 0 else 1); ex = n.op('DIVIDE', n.op('ABSOLUTE', n.sub(x, (X(L) + X(RT)) / 2)), (X(RT) - X(L)) / 2); b = n.sub(n.add(.985, n.mul(w, .030)), n.mul(n.op('POWER', ex, 8.), .16)); dirt = n.ramp(n.noise(1.3, 6, .7), (.35, .945), (.65, 1.01)); g = n.ramp(n.noise(.35, 6, .75, None, (1, 1, .25)), (.62, 1.), (.80, .93)); c = n.ramp(n.noise(3, 2), (.3, '#ffeccb'), (.7, '#fff3da')); e = n.new('ShaderNodeEmission'); n.set(e.inputs[0], n.mix(1., n.mix(1., c, dirt, 'MULTIPLY'), g, 'MULTIPLY')); lp = n.new('ShaderNodeLightPath').outputs['Is Camera Ray']; n.set(e.inputs[1], n.mul(b, n.add(n.mul(lp, .97), n.mul(n.sub(1, lp), 2.4)))); return n.fog(e.outputs[0])
TONE = {'house': ('#2b2730', '#0f0d12', 'neont'), 'city': ('#efe2c9', '#8a5a3c', 'neont'), 'volcano': ('#c22f2b', '#4d1210', 'neony'), 'street': ('#e9ad3c', '#7a4413', 'neonr')}[GROUP]; ACC = {'house': '#3fa9a3', 'city': '#c22f2b', 'volcano': '#f0b545', 'street': '#c8342c'}[GROUP]
MAT = dict(face=enamel('牌面', TONE[0], TONE[1]), accent=enamel('箭头', ACC, '#4a2016', .6), frame=enamel('牌框', '#2f8f8b' if GROUP != 'house' else '#c9bda8', '#123b3b', .6), side=enamel('牌侧', '#d9cbb2', '#6a3c24', .8), pole=enamel('柱子', '#3a9c97', '#173f3f', .7), board=lightboard('字板'), chrome=chrome('镀铬', '#d5dbde', .14), dark=plain('暗铁', '#1d1a20', .5, .3), groove=plain('槽', '#b7996d', .6), lip=plain('槽口', '#fff4dc', .35), screw=chrome('螺丝', '#b9b4a8', .3), socket=plain('灯座', '#d8d2c6', .35, .6),
    bulb=glow('灯泡', '#ffdf9c', 20, 3.2), neont=glow('青', '#6ff5e4', 3.2 if GROUP == 'city' else 12, 2.2), neony=glow('黄', '#ffcf66', 12, 2.4), neonr=glow('红', '#ff5a45', 5 if GROUP == 'street' else 14, 2.6), hexin=plain('头像底', '#3b1418', .4))
def slab(g, m, P, y0, y1, cap=True): g.loft(m, [[(X(a), y1, Z(b)) for a, b in P], [(X(a), y0, Z(b)) for a, b in P]])
def roundp(P, r, n=9):
    """多边形磨圆角（画面坐标，顺时针）"""
    out = []; m = len(P)
    for i in range(m):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % m]); u, v = (a - b).normalized(), (c - b).normalized(); t = r / math.tan(math.acos(max(-1, min(1, u.dot(v)))) / 2); s0, s1 = b + u * t, b + v * t
        for j in range(n + 1): q = j / n; w = (1 - q) ** 2 * s0 + 2 * q * (1 - q) * b + q * q * s1; out.append((w.x, w.y))
    return out
def ball(g, k, x, y, z, r, n=14, m=9): g.add(k, [(x + r * math.sin(PI * i / m) * math.cos(2 * PI * j / n), y + r * math.cos(PI * i / m) * .9, z + r * math.sin(PI * i / m) * math.sin(2 * PI * j / n)) for i in range(m + 1) for j in range(n)], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)])
def bulbs(g, P, step, y, close=False, r=.052):
    for x, z, _ in along(P, step, close): a, b = X(x), Z(z); g.loft('socket', [[(a + q * math.cos(t), h, b + q * math.sin(t)) for t in [2 * PI * j / 14 for j in range(14)]] for q, h in ((.066, y), (.060, y - .035))][::-1]); ball(g, 'bulb', a, y - .055, b, r)
def neon(g, k, P, y, r=.034, close=True): Q = [(X(a), y, Z(b)) for a, b in P]; g.tube(k, Q + Q[:1] if close else Q, r, 10)
g = G()
# 柱子：从牌后面一直落到画外
if PART in (None, 'pole'):
    for x in (404, 1132): slab(g, 'pole@.05', [(x - 19, 300), (x + 19, 300), (x + 19, 960), (x - 19, 960)], .62, 1.0); [slab(g, 'chrome@.02', [(x - 23, q), (x + 23, q), (x + 23, q + 7), (x - 23, q + 7)], .58, 1.04) for q in (BOT + 26, BOT + 40)]
# 字板：外框、镀铬压条、亮着的面、一格一格的槽
B = lambda o, r: roundp([(L - o, TOP - o), (RT + o, TOP - o), (RT + o, BOT + o), (L - o, BOT + o)], r); LINES = []
def ringface(k, out, inn, y0, y1): n = len(out); g.loft(k, [[(X(a), y1, Z(b)) for a, b in out], [(X(a), y0, Z(b)) for a, b in out], [(X(a), y0, Z(b)) for a, b in inn], [(X(a), y1, Z(b)) for a, b in inn]], (False, False))
if PART in (None, 'board'):
    slab(g, 'side@.03', B(22, 26), .14, .60); slab(g, 'frame@.035', B(22, 26), .02, .16)
    ringface('chrome', B(7, 12), B(0, 6), -.035, .03); slab(g, 'board', B(1, 6), .0, .012); y = TOP + PAD
    for i in range(rows):
        if i == HOME and GAP: y += GAP
        LINES.append(y); y += ROW; slab(g, 'groove', [(L + 16, y - 2.2), (RT - 16, y - 2.2), (RT - 16, y - .2), (L + 16, y - .2)], -.006, .0); slab(g, 'lip', [(L + 16, y - .2), (RT - 16, y - .2), (RT - 16, y + .9), (L + 16, y + .9)], -.012, .0)
    for x, q in ((L - 11, TOP - 11), (RT + 11, TOP - 11), (L - 11, BOT + 11), (RT + 11, BOT + 11), ((L + RT) / 2, TOP - 14), ((L + RT) / 2, BOT + 14)): ball(g, 'screw', X(x), .015, Z(q), .035)
if PART not in ('board', 'pole'):
    # 箭头：从头牌顶上翻过来，指到字板上
    TIP = TOP - 20; C = [(684, 118), (742, 112), (768, 150), (768, 220), (768, max(100, TIP - 46))] if TALL else [(330, 150), (340, 92), (410, 52), (540, 42), (700, 42), (812, 46), (872, 70), (896, max(100, TIP - 46))]; ST = []
    for i in range(len(C) - 1):
        a, b, c, d = (Vector(C[max(0, min(len(C) - 1, i + k))]) for k in (-1, 0, 1, 2)); ST += [.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for t in [j / 10 for j in range(10)]]
    ST.append(Vector(C[-1])); up, dn = [], []
    for i, q in enumerate(ST): t = (ST[min(i + 1, len(ST) - 1)] - ST[max(i - 1, 0)]).normalized(); w = 15 + 6 * i / len(ST); up.append((q.x + t.y * w, q.y - t.x * w)); dn.append((q.x - t.y * w, q.y + t.x * w))
    e = ST[-1]; t = Vector((0 if TALL else .10, 1)).normalized(); side = Vector((t.y, -t.x)); hd = [tuple(e + side * 44), tuple(e + t * 58), tuple(e - side * 44)]; ARROW = up + hd + dn[::-1]; slab(g, 'accent@.03', ARROW, -.16, .10); neon(g, TONE[2], [(a + (720 - a) * 0, b) for a, b in [(q.x, q.y) for q in ST]][2:], -.40, .0001, False); bulbs(g, [(q.x, q.y) for q in ST][3:] + [tuple(e + t * 22)], .27 * 100, -.16)
    # 头牌：斜的，双层，外圈一道霓虹，螺丝，头像座
    P = roundp(HEAD, 42, 12); slab(g, 'side@.04', P, -.18, .52); big = [(720 + (a - 720), b) for a, b in P]; cx, cy = sum(q[0] for q in P) / len(P), sum(q[1] for q in P) / len(P); inset = lambda o: roundp([(a + (o if a < cx else -o), b + (o * 1.05 if b < cy else -o * 1.05)) for a, b in HEAD], max(8, 42 - o), 12); slab(g, 'face@.03', inset(-3), -.30, -.17); ringface('chrome', inset(9), inset(13), -.325, -.29); neon(g, TONE[2], inset(23), -.40)
    for i, q in enumerate(inset(23)):
        if i % 13 == 6: g.tube('chrome', [(X(q[0]), -.30, Z(q[1])), (X(q[0]), -.40, Z(q[1]))], .018, 7)
    for a, b in (((62, 110), (682, 84), (682, 298), (62, 276)) if TALL else ((112, 208), (478, 168), (478, 574), (112, 534))): ball(g, 'screw', X(a), -.30, Z(b), .04)
    hexa = lambda r: [(HX + r * math.sin(PI * i / 3), HY - r * math.cos(PI * i / 3)) for i in range(6)]; slab(g, 'chrome@.03', hexa(HR + 13), -.42, -.28); slab(g, 'hexin', hexa(HR + 1), -.425, -.40); neon(g, TONE[2], hexa(HR + 5), -.47, .036)
o = g.put(MAT, '牌', smooth=('chrome', 'screw', 'bulb', 'neon', 'socket', 'pole'))

# ── 光：傍晚的天从上面、后面来，自己的灯照亮自己 ──
def light(kind, at, to, e, col, **k):
    l = bpy.data.lights.new('灯', kind); l.energy = e; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new('灯', l); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
light('AREA', (-3, -9, 7), (-2, 0, 0), 620, (1, .72, .80), size=7); light('AREA', (9, -4, 2), (0, 0, 0), 260, (.72, .55, 1), size=5); light('SUN', (-3, 5, 2.6), (0, 0, 0), 2.6, (1, .56, .52), angle=.1); light('AREA', (0, -6, -5.5), (0, 0, -1), 160, (.35, 1, .95), size=8)
wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; co = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(co.outputs['Generated'], sp.inputs[0]); mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['From Min'].default_value = -1; nt.links.new(sp.outputs[2], mp.inputs[0]); nt.links.new(mp.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; [e.new(.5) for _ in range(2)]
for q, (a, c) in zip(e, ((0, '#1c4a58'), (.46, '#5a2a5c'), (.52, '#ff9db4'), (1, '#4b3596'))): q.position = a; q.color = (*lin(c), 1)
nt.links.new(rp.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .62
cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); s.collection.objects.link(co); s.camera = co; co.location = (0, -30, 0); co.rotation_euler = (PI / 2, 0, 0); cam.type = 'ORTHO'; cam.ortho_scale = 14.4
if CROP: s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = CROP[0] / 1440, CROP[2] / 1440, 1 - CROP[3] / 900, 1 - CROP[1] / 900
json.dump(dict(crop=CROP, board=[L, TOP, RT, BOT], row=ROW, lines=LINES, head=HEAD, hex=[HX, HY, HR]), open(OUT.with_suffix('.json'), 'w'))
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.filepath = str(OUT); bpy.ops.render.render(write_still=True); print('出图', OUT)
