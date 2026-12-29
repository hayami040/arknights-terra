"""金石会那面电视墙：照 scene.json 在 Blender 里把机器真的摞起来，打光，正面平拍。
对照：references/orgs/kinseki/Avg_bg_64_g8_tessaihome.png（铁斋家）、references/orgs/kinseki/pv/大图_宣传_电视墙.jpg（宣传片 0:41.9）。只对照，不取像素。
用法：art/orgs/kinseki/wall.sh wide|tall|file|fileTall off|on [缩放，1 = 一倍] [采样]      产物 out/orgs/kinseki/<哪张>_<off|on>.png（off 屏幕全关，on 屏幕全亮；网页按台把两张掺起来）
每台机器的正面离镜头远近不同，先把位置按远近放大缩小，正面投到画面上仍正好是 scene.json 里的框，网页里的字和线才对得上。"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; A = sys.argv[sys.argv.index('--') + 1:]
which, light, zoom, samples = A[0], A[1], float(A[2]) if len(A) > 2 else 1, int(A[3]) if len(A) > 3 else 64; CROP = [float(v) for v in A[4].split(',')] if len(A) > 4 else None          # CROP：试的时候只渲一块，画面像素 左,上,右,下，另存成 _试.png
D = json.load(open(HERE / 'scene.json'))[which]; W, H, K = D['W'], D['H'], D['k']; FAR = 26.0; PAD = D.get('pad', [0, 0]); ON = light == 'on'; FILE = which.startswith('file')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection; R = np.random.default_rng(11)
def P(x, y, f=0): s = (FAR + f) / FAR / 100; return Vector(((x - W / 2) * s, f, (H / 2 - y) * s))          # 画面像素 → 世界；f 往后为正
def rgb(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return (*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1)

# ---------- 料子 ----------
MATS = {}
def mat(name, base, rough=.5, metal=0, spec=.5, wear=None, bump=.12, dirt=.35, emit=None, coat=0, fine=60, grain=None, rim=None):
    """一种料子：底色上有脏、有深浅；wear 给了就在斑驳处露出那个颜色"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n = t.nodes; L = t.links.new; b = n['Principled BSDF']; g = n.new('ShaderNodeNewGeometry'); o = n.new('ShaderNodeObjectInfo')
    def noise(scale, detail=6, rough_=.6, stretch=None):
        q = n.new('ShaderNodeTexNoise'); v = g.outputs['Position']
        if stretch: mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(v, mp.inputs[0]); v = mp.outputs[0]
        q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; q.inputs['Roughness'].default_value = rough_; L(v, q.inputs['Vector']); return q.outputs[0]
    def ramp(v, a, b_, c0, c1): q = n.new('ShaderNodeValToRGB'); L(v, q.inputs[0]); e = q.color_ramp.elements; e[0].position, e[1].position = a, b_; e[0].color, e[1].color = c0, c1; return q.outputs[0]
    def mix(f, a, b_, mode='MIX'):
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b_)): L(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[2]
    c = rgb(base); cloud = noise(1.7); grit = noise(fine, 3)
    colour = mix(ramp(cloud, .35, .7, (0, 0, 0, 1), (dirt, dirt, dirt, 1)), c, (c[0] * .42, c[1] * .38, c[2] * .33, 1))
    tint = n.new('ShaderNodeMapRange'); L(o.outputs['Random'], tint.inputs[0]); tint.inputs[3].default_value = .78; tint.inputs[4].default_value = 1.12; colour = mix(1.0, colour, tint.outputs[0], 'MULTIPLY')
    if grain:                                                                      # 顺着一个方向的细纹：木纹、拉丝
        a, k_ = grain; lines = noise(6, 7, .7, (.35, 6, k_) if a == 'x' else (k_, 6, .35)); colour = mix(ramp(lines, .38, .66, (0, 0, 0, 1), (.75, .75, .75, 1)), colour, (c[0] * .38, c[1] * .33, c[2] * .28, 1)); grit = noise(9, 6, .7, (.35, 9, k_) if a == 'x' else (k_, 9, .35))
    if wear: colour = mix(ramp(noise(16, 9, .8), .57, .70, (0, 0, 0, 1), (.55, .55, .55, 1)), colour, rgb(wear))
    if rim:                                                                        # 磨亮的只在棱上，断断续续
        bv = n.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = .020; dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(g.outputs['Normal'], dt.inputs[1]); ed = ramp(dt.outputs['Value'], .90, .99, (1, 1, 1, 1), (0, 0, 0, 1)); mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(ed, mu.inputs[0]); L(ramp(noise(5, 5, .7), .40, .62, (.08,) * 3 + (1,), (.75,) * 3 + (1,)), mu.inputs[1]); colour = mix(mu.outputs[0], colour, rgb(rim))
    L(colour, b.inputs['Base Color']); L(ramp(cloud, .3, .75, (rough * .78,) * 3 + (1,), (min(1, rough * 1.3),) * 3 + (1,)), b.inputs['Roughness']); b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08
    q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .01; L(grit, q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value = rgb(emit[0]); b.inputs['Emission Strength'].default_value = emit[1]
    MATS[name] = m; return m
SHELL = {'black': ('#2a211c', '#7a6a5a'), 'beige': ('#a08d6b', '#d2c19c'), 'brown': ('#46291a', '#94623c')}
def shell(kind): return mat('壳' + kind, SHELL[kind][0], .5 if kind != 'brown' else .38, bump=.14 if kind != 'brown' else .1, grain=('x', 5) if kind == 'brown' else None, rim=SHELL[kind][1]), mat('边' + kind, SHELL[kind][0], .42, wear=SHELL[kind][1], bump=.1, rim=SHELL[kind][1])
DARK = lambda: mat('暗缝', '#090606', .6, bump=0); METAL = lambda: mat('旧金属', '#8d8374', .36, .8, bump=.05); IVORY = lambda: mat('象牙钮', '#d8cfb4', .4)
GLASS = lambda: mat('玻璃亮', '#101314', .10, spec=.6, dirt=.2, bump=0, coat=1, emit=('#9db6b8', 2.1)) if ON else mat('玻璃', '#0d0b0a', .10, spec=.6, dirt=.2, bump=0, coat=1)
WOOD = lambda c='#4a2c15', n='木', way='x': mat(n + c, c, .40, bump=.12, dirt=.5, grain=(way, 4))

# ---------- 造东西 ----------
def add(name, verts, faces, mats, index=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in mats: me.materials.append(m)
    if index is not None: me.polygons.foreach_set('material_index', index)
    me.polygons.foreach_set('use_smooth', [smooth] * len(faces)); me.update(); o = bpy.data.objects.new(name, me); col.objects.link(o)
    if smooth:
        try: me.set_sharp_from_angle(angle=math.radians(32))
        except AttributeError: pass
    return o
N = 72
def outline(b, r):
    """圆角矩形一圈 N 个点，画面像素，从右上角顺时针"""
    x0, y0, x1, y1 = b; r = min(r, (x1 - x0) / 2 - .1, (y1 - y0) / 2 - .1); q = N // 4; out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for i in range(q): t = math.radians(a + 90 * i / (q - 1)); out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out
def grow(b, d): return (b[0] - d, b[1] - d, b[2] + d, b[3] + d)
def loft(name, rings, mats, index, cap=(True, True)):
    """一圈一圈蒙皮。rings: [(像素框, 圆角, f)]，从后往前；index 是每两圈之间用第几种料"""
    V = [P(x, y, f) for b, r, f in rings for x, y in outline(b, r)]; F, I = [], []
    for j in range(len(rings) - 1):
        for i in range(N): a, c = j * N + i, j * N + (i + 1) % N; F.append((a, a + N, c + N, c)); I.append(index[j])
    if cap[0]: F.append(tuple(range(N))); I.append(index[0])
    if cap[1]: F.append(tuple(range((len(rings) - 1) * N, len(rings) * N))[::-1]); I.append(index[-1])
    return add(name, V, F, mats, I)
def slab(name, b, f, depth, kind, r=4, edge=1.6, mats=None):
    """一只方机器：正面在 f，往后 depth"""
    a, w = mats or shell(kind); return loft(name, [(grow(b, -1), r, f + depth), (b, r, f + depth - .02), (b, r, f + edge / 100), (grow(b, -edge * .35), r, f + edge / 300), (grow(b, -edge), r, f), (grow(b, -edge - 2), max(.5, r - 1), f)], [a, w], [0, 0, 1, 1, 0])
def plate(b, f, m, r=2, lift=.012): return loft('片', [(b, r, f + .01), (b, r, f - lift * .6), (grow(b, -.7), r, f - lift)], [m], [0, 0], (False, True))
def disc(x, y, r, f, long, m, side=None, ribs=0, segs=40):
    """圆的：旋钮。正面在 f - long"""
    V, F, I = [], [], []; prof = ((1, f + .01), (1, f - long * .75), (.93, f - long * .96), (.80, f - long), (.0, f - long * .97))
    for k, (q, y_) in enumerate(prof):
        for i in range(segs): t = 2 * math.pi * i / segs; rr = r * q * (1 - (.06 if ribs and k in (0, 1) and i % 2 else 0)); V.append(P(x + rr * math.cos(t), y + rr * math.sin(t), y_))
    for k in range(len(prof) - 1):
        for i in range(segs): j = (i + 1) % segs; F.append((k * segs + i, (k + 1) * segs + i, (k + 1) * segs + j, k * segs + j)); I.append(1 if k == 0 and side else 0)
    return add('圆', V, F, [m, side or m], I)
def knob(x, y, r, f, m=None, turn=0, mark=True):
    m = m or mat('胶木', '#1f1612', .32, rim='#8a745c', bump=.04, coat=.25); disc(x, y, r * 1.16, f, .018 * r / 8, METAL()); disc(x, y, r, f - .015, .055 * r / 8 + .05, m, ribs=1)
    if not mark: return
    t = math.radians(-90 + turn); ff = f - .015 - .055 * r / 8 - .05; p = [(x + a * math.cos(t) - b * math.sin(t), y + a * math.sin(t) + b * math.cos(t)) for a, b in ((r * .28, -r * .07), (r * .80, -r * .07), (r * .80, r * .07), (r * .28, r * .07))]; add('刻线', [P(*q, ff - .006) for q in p], [(0, 1, 2, 3)], [IVORY()], smooth=False)
def screw(x, y, r, f): disc(x, y, r, f, .02, METAL(), segs=20); plate((x - r * .7, y - r * .12, x + r * .7, y + r * .12), f - .02, DARK(), .3, .002)
def tv(q, f):
    b, s, k = q['box'], q['screen'], K; a, w = shell(q['body']); r = 7 * k; sr = 13 * k; deep = 1.5 * min(1.6, (b[2] - b[0]) / 170); bz = mat('屏框', '#120d0b', .38, wear='#3a2c22', bump=.05); tight = grow(b, -8 * k)
    # 壳：后半截往里收
    loft('电视_' + q['name'], [(grow(b, -16 * k), r, f + deep), (tight, r, f + deep * .55), (grow(b, -2 * k), r, f + deep * .5), (b, r, f + deep * .42), (b, r, f + .035 * k), (grow(b, -.7 * k), r, f + .010 * k), (grow(b, -2.2 * k), r, f), (grow(s, 5.4 * k), sr + 4 * k, f), (grow(s, 4.6 * k), sr + 3 * k, f - .012 * k)], [a, w], [0, 0, 0, 0, 1, 1, 0, 1], (True, False))
    # 屏框斜着往里，再到玻璃
    loft('屏框', [(grow(s, 4.6 * k), sr + 3 * k, f - .012 * k), (grow(s, 3.0 * k), sr + 2 * k, f - .014 * k), (grow(s, 0.2), sr, f + .075 * k), (grow(s, -.4), sr, f + .080 * k)], [bz], [0, 0, 0], (False, False))
    o = outline(grow(s, -.2), sr); cx, cy = (s[0] + s[2]) / 2, (s[1] + s[3]) / 2; V, F = [], []; M = 14
    for j in range(M):
        t = 1 - j / M; V += [P(cx + (x - cx) * t, cy + (y - cy) * t, f + .078 * k - .070 * k * (1 - t ** 2.2)) for x, y in o]
    V.append(P(cx, cy, f + .008 * k))
    for j in range(M - 1):
        for i in range(N): i2 = (i + 1) % N; F.append((j * N + i, (j + 1) * N + i, (j + 1) * N + i2, j * N + i2))
    F += [((M - 1) * N + i, len(V) - 1, (M - 1) * N + (i + 1) % N) for i in range(N)]; add('玻璃_' + q['name'], V, F, [GLASS()])
    side = q['side']
    if side:                                                                       # 右边一条旋钮
        x0, x1 = s[2] + 7 * k, b[2] - 5 * k; cx = (x0 + x1) / 2; ww = x1 - x0; panel = mat('面板', '#17110e', .5, bump=.1) if q['body'] != 'black' else mat('面板黑', '#120c0a', .55, bump=.1); plate((x0, s[1] - 1 * k, x1, s[3] + 1 * k), f, panel, 3 * k)
        if FILE:
            for i, (yy, rr, tn) in enumerate(((88, 38, 0), (192, 28, 0))): plate((cx - rr - 9, yy - rr - 9, cx + rr + 9, yy + rr + 9), f - .012, mat('旋钮座', '#1d1512', .6, bump=.05), rr * .5, .008); knob(cx, yy, rr, f - .02, mark=False)          # 刻线由网页画，换台时才转得动
            for i in range(7):
                for j in range(4): disc(cx - 33 + j * 22, 298 + i * 22, 5.5, f - .012, .004, DARK(), segs=24)
            for i in range(5): plate((cx - 42, 486 + i * 26, cx + 42, 502 + i * 26), f - .012, mat('按键', '#33271f', .36, rim='#594838', bump=.04, coat=.2), 3, .03)
        else:
            big = min(ww * .42, 15 * k); knob(cx, s[1] + 6 * k + big, big, f - .012, turn=R.uniform(-120, 120)); knob(cx, s[1] + 14 * k + big * 2.9, big * .68, f - .012, turn=R.uniform(-120, 120)); y = s[1] + 22 * k + big * 4
            while y < s[3] - 5 * k: plate((x0 + 5 * k, y, x1 - 5 * k, y + 1.6 * k), f - .012, DARK(), .5, .002); y += 4 * k
    if q.get('foot'):                                                              # 旋钮在下面的那种（竖窗档案）
        y0 = s[3] + 12; plate((s[0], y0, s[2], b[3] - 12), f, mat('面板黑', '#120c0a', .55, bump=.1), 5); knob(60, (y0 + b[3] - 12) / 2, 25, f - .012, mark=False)
        for i in range(2):
            for j in range(10): disc(s[2] - 30 - j * 18, y0 + 20 + i * 20, 4, f - .012, .004, DARK(), segs=20)
    if FILE:
        for x, y in ((12, 12), (W - 12, 12), (12, H - 12), (W - 12, H - 12)): screw(x, y, 4.6, f)
    return deep
PICK = np.random.default_rng(29)                                                      # 挑面板式样另用一串随机数，机器前后错开的样子才不跟着变
def vcr(b, f):
    k = K; w, h = b[2] - b[0], b[3] - b[1]; kind = 'beige' if R.random() < .72 else 'black'; slab('录像机', b, f, 1.7, kind, 3 * k); x0, y0 = b[0], b[1]; bh = min(10 * k, h * .34); pale = kind == 'beige'; key = DARK() if pale else IVORY(); style = PICK.choice(3, p=(.4, .3, .3)) if w > 90 * k else 0
    door = mat('仓门', '#241a15', .32, rim='#6b5644', bump=.05); smoke = mat('窗', '#0c0a09', .12, bump=0, coat=1); q = lambda u0, v0, u1, v1: (x0 + w * u0, y0 + v0, x0 + w * u1, y0 + v1)
    if style == 0:
        plate(q(.08, h * .22, .56, h * .22 + bh), f, DARK(), 1.5 * k, .004); plate((x0 + w * .10, y0 + h * .22 + 1.5 * k, x0 + w * .54, y0 + h * .22 + bh - 1.8 * k), f - .004, door, 1 * k, .006); plate(q(.64, h * .24, .90, h * .24 + bh * .8), f, smoke, 1 * k, .004)
        [plate((x0 + w * (.64 + i * .045), b[3] - h * .30, x0 + w * (.64 + i * .045) + 4 * k, b[3] - h * .30 + 3.4 * k), f, key, .8, .02) for i in range(6)]
    elif style == 1:                                                              # 带仓在左，盖上有小窗，看得见两个带盘；右边一只转盘
        t, d = h * .18, h * .52; plate(q(.05, t, .60, t + d), f, DARK(), 1.6 * k, .004); plate((x0 + w * .05 + 1.4 * k, y0 + t + 1.4 * k, x0 + w * .60 - 1.4 * k, y0 + t + d - 1.4 * k), f - .004, door, 1.2 * k, .010); wx0, wx1, wy0, wy1 = x0 + w * .17, x0 + w * .48, y0 + t + d * .28, y0 + t + d * .76; plate((wx0, wy0, wx1, wy1), f - .014, smoke, 1.4 * k, .003); r = (wy1 - wy0) * .34
        [disc(wx0 + (wx1 - wx0) * u, (wy0 + wy1) / 2, r, f - .017, .004, mat('带盘', '#8c8474', .5, bump=0), segs=24) for u in (.26, .74)]; [disc(wx0 + (wx1 - wx0) * u, (wy0 + wy1) / 2, r * .42, f - .021, .003, DARK(), segs=16) for u in (.26, .74)]
        knob(x0 + w * .83, y0 + h * .44, h * .25, f, turn=PICK.uniform(-90, 90)); [plate((x0 + w * (.665 + .0 * i), y0 + h * (.24 + i * .17), x0 + w * .705, y0 + h * (.24 + i * .17) + h * .09), f, key, .8, .02) for i in range(3)]
    else:                                                                         # 上半截一整条茶色玻璃，下面一排琴键
        plate(q(.04, h * .16, .96, h * .50), f, DARK(), 1.4 * k, .004); plate((x0 + w * .04 + 1.2 * k, y0 + h * .16 + 1.2 * k, x0 + w * .96 - 1.2 * k, y0 + h * .50 - 1.2 * k), f - .004, smoke, 1 * k, .008); n = 7; u = .52 / n
        [plate((x0 + w * (.06 + i * u), y0 + h * .62, x0 + w * (.06 + (i + .84) * u), y0 + h * .82), f, mat('琴键', '#cdbf9c', .4, bump=.03) if pale else mat('琴键黑', '#4a3f37', .4, bump=.03), 1 * k, .035) for i in range(n)]; [disc(x0 + w * u_, y0 + h * .72, h * .085, f, .03, METAL(), segs=24) for u_ in (.74, .82, .90)]
    plate((x0 + w * .06, b[3] - 3.2 * k, b[2] - w * .06, b[3] - 2.4 * k), f, DARK(), .3, .002)
def amp(b, f):
    k = K; w, h = b[2] - b[0], b[3] - b[1]; light_ = R.random() < .45; face = mat('拉丝面', '#8a7f70', .40, .7, bump=.05, dirt=.55, grain=('x', 14)) if light_ else mat('黑面', '#1c1512', .45, bump=.06, dirt=.4, grain=('x', 14)); slab('功放', b, f, 1.6, 'black', 2 * k, mats=(face, face)); n = 5; r = min(h * .25, 11 * k, w * .055); y = (b[1] + b[3]) / 2; gap = min(r * 2.9, w * .13)
    for i in range(n): knob(b[2] - w * .08 - r - i * gap, y, r, f, IVORY() if i == n - 1 and light_ else None, R.uniform(-130, 130))
    x = b[0] + w * .06
    for i in range(2):
        for j in range(2): plate((x + i * 11 * k, y - 9 * k + j * 11 * k, x + i * 11 * k + 6 * k, y - 9 * k + j * 11 * k + 6 * k), f, DARK(), .8, .02)
    [screw(xx, yy, 1.8 * k, f) for xx in (b[0] + 5 * k, b[2] - 5 * k) for yy in (b[1] + 5 * k, b[3] - 5 * k)] if h > 30 * k else None
def speaker(b, f):
    k = K; w, h = b[2] - b[0], b[3] - b[1]; wood = R.random() < .45; slab('音箱', b, f, 1.5, 'black', 2.5 * k, mats=(WOOD('#3a2112', '箱'),) * 2 if wood else None); two = w > h * 1.05; g = grow(b, -min(5 * k, w * .09)); plate(g, f, mat('面网', '#17100c', .9, bump=.7, fine=95, dirt=.6), 2 * k, .01)
    d = min(w * .42 if two else w * .74, h * .70); cs = (b[0] + w * .28, b[2] - w * .28) if two else ((b[0] + b[2]) / 2,); y = b[3] - h * .12 - d / 2 if h > d * 1.25 else (b[1] + b[3]) / 2
    for x in cs:
        rubber, cone = mat('橡胶边', '#1d1714', .34, bump=.05, coat=.3), mat('纸盆', '#2b221c', .62, bump=.25, fine=90); V, F = [], []; prof = ((1.0, -.012), (.97, -.035), (.90, -.035), (.86, -.015), (.80, -.035), (.72, -.01), (.34, .10), (.32, .075), (.27, .035), (.19, .005), (.10, -.012), (0, -.018)); seg = 48
        for q, y_ in prof: V += [P(x + d / 2 * q * math.cos(2 * math.pi * i / seg), y + d / 2 * q * math.sin(2 * math.pi * i / seg), f + y_ * d / 60 - .012) for i in range(seg)]
        I = [];
        for j in range(len(prof) - 1):
            for i in range(seg): i2 = (i + 1) % seg; F.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + i2, j * seg + i2)); I.append(1 if j < 5 else 0)
        add('喇叭', V, F, [cone, rubber], I)
        if d > 34 * k:                                                              # 喇叭外沿一道细铁边：空心的圈，不能用实心圆片，会把纸盆盖住
            V = [P(x + d / 2 * q * math.cos(2 * math.pi * i / 56), y + d / 2 * q * math.sin(2 * math.pi * i / 56), f - y_) for q, y_ in ((1.07, .010), (1.055, .020), (1.0, .020), (.99, .012)) for i in range(56)]; add('喇叭边', V, [(j * 56 + i, (j + 1) * 56 + i, (j + 1) * 56 + (i + 1) % 56, j * 56 + (i + 1) % 56) for j in range(3) for i in range(56)], [mat('铁边', '#4a4138', .38, .7, bump=.05)])
    if h > d * 1.55:
        x, y, r = (b[0] + b[2]) / 2, b[1] + (h - d) * .42, min(w * .18, (h - d) * .26); disc(x, y, r, f - .01, .014, mat('高音座', '#2a211c', .36, .4, bump=.03)); seg = 32; V = [P(x + r * .62 * math.cos(a_) * math.cos(2 * math.pi * i / seg), y + r * .62 * math.cos(a_) * math.sin(2 * math.pi * i / seg), f - .024 - r * .0045 * math.sin(a_)) for a_ in (0, .4, .8, 1.2, 1.5) for i in range(seg)]
        add('高音', V, [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(4) for i in range(seg)] + [tuple(range(4 * seg, 5 * seg))], [mat('高音膜', '#4a3d34', .28, coat=.5, bump=0)])
    if min(w, h) > 60 * k: [screw(u, v, 1.5 * k, f - .002) for u in (g[0] - 2.2 * k, g[2] + 2.2 * k) for v in (g[1] - 2.2 * k, g[3] + 2.2 * k)]
def radio(b, f):
    k = K; w, h = b[2] - b[0], b[3] - b[1]; slab('收音机', b, f, .8, 'brown', 4 * k)
    for i in range(6): plate((b[0] + w * .07, b[1] + h * (.2 + i * .1), b[0] + w * .48, b[1] + h * (.2 + i * .1) + h * .045), f, DARK(), .3, .002)
    plate((b[0] + w * .54, b[1] + h * .2, b[2] - w * .07, b[1] + h * .46), f, mat('度盘', '#c9b98e', .4), 1, .006); knob(b[2] - w * .14, b[1] + h * .7, h * .13, f); knob(b[2] - w * .36, b[1] + h * .7, h * .13, f)
def stand(b, f): 
    slab('木台', b, f, 2.1, 'brown', 2.5, mats=(WOOD(), WOOD('#6b4426', '木边'))); y = (b[1] + b[3]) / 2; plate((b[0] + 8 * K, y - 1, b[2] - 8 * K, y + 1), f, DARK(), .3, .002)
    for x in ((b[0] * 3 + b[2]) / 4, (b[0] + b[2] * 3) / 4): disc(x, (y + b[3]) / 2, 4 * K, f, .05, METAL())

for q in D['tvs']: tv(q, 0 if FILE else (-.10 if q['name'] == '铁斋' else float(R.uniform(-.06, .30))))
for q in D['gear']: globals()[q['kind']](q['box'], -.02 if q['kind'] == 'stand' else float(R.uniform(.02, .42)) + (.10 if q['kind'] in ('speaker', 'amp') else 0))

# ---------- 屋子：后墙、地台、横梁、柱子 ----------
def timber(name, base, dark, way='x', ring=.055, rough=.40, worn='#a5794e', bump=.5, tone=1.0, coat=.18, figure=.55):
    """真的木头：年轮绕着一根歪歪扭扭的木心，板面切出山形纹；另有纤维、棕眼、边角磨亮。每块料的木心位置不同，不会一模一样"""
    name = f'{name}{base}{way}'
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n = t.nodes; L = t.links.new; bs = n['Principled BSDF']; g = n.new('ShaderNodeNewGeometry'); o = n.new('ShaderNodeObjectInfo')
    def M(op, a, b_=None, c_=None):
        q = n.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b_, c_)):
            if v is None: continue
            L(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[0]
    def vec(x, y, z): q = n.new('ShaderNodeCombineXYZ'); [L(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((x, y, z))]; return q.outputs[0]
    def noise(v, detail=3, r_=.55): q = n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = 1; q.inputs['Detail'].default_value = detail; q.inputs['Roughness'].default_value = r_; L(v, q.inputs['Vector']); return q.outputs[0]
    def step(v, a, b_, lo=0, hi=1): q = n.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; L(v, q.inputs[0]); [setattr(q.inputs[i + 1], 'default_value', w_) for i, w_ in enumerate((a, b_, lo, hi))]; return q.outputs[0]
    def mix(f, a, b_, mode='MIX'):
        q = n.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b_)): L(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v)
        return q.outputs[2]
    sp = n.new('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sp.inputs[0]); X, Y, Z = sp.outputs; seed = M('MULTIPLY', o.outputs['Random'], 91.7); s2 = M('FRACT', M('MULTIPLY', o.outputs['Random'], 7.31))
    u, v, w_ = (X, Z, Y) if way == 'x' else (Z, X, Y); u = M('ADD', u, seed)
    # 木心在板面后面，顺着长度慢慢游走：离得近的地方就是山形纹，远的地方是直纹
    drift = noise(vec(M('MULTIPLY', u, .16), seed, 0), 2); dip = noise(vec(M('MULTIPLY', u, .30), seed, 9.3), 2); wob = noise(vec(M('MULTIPLY', u, .42), M('MULTIPLY', v, 1.6), seed), 4, .5)
    c1 = M('ADD', M('ADD', M('MODULO', v, 1.3), M('MULTIPLY', M('SUBTRACT', drift, .5), 1.5)), M('MULTIPLY', M('SUBTRACT', wob, .5), .12)); c1 = M('ADD', c1, M('SUBTRACT', s2, .7)); c2 = M('ADD', M('MULTIPLY', w_, .6), M('MULTIPLY', M('SUBTRACT', dip, .30), 1.5))
    rad = M('SQRT', M('ADD', M('MULTIPLY', c1, c1), M('MULTIPLY', c2, c2))); ph = M('FRACT', M('ADD', M('DIVIDE', rad, ring), M('MULTIPLY', noise(vec(M('MULTIPLY', u, .22), M('MULTIPLY', rad, 7), seed), 2), 2.6)))
    late = M('MULTIPLY', step(ph, .10, .84), step(ph, .86, 1.0, 1, 0)); weight = noise(vec(M('MULTIPLY', rad, 5.5), 3.1, seed), 1); late = M('MULTIPLY', late, step(weight, .34, .66, .15, 1))
    fibre = noise(vec(M('MULTIPLY', u, 1.3), M('MULTIPLY', v, 46), M('ADD', seed, M('MULTIPLY', w_, 46))), 4, .68); pore = step(noise(vec(M('MULTIPLY', u, 5.2), M('MULTIPLY', v, 88), M('ADD', seed, M('MULTIPLY', w_, 88))), 1), .60, .70); age = noise(vec(M('MULTIPLY', u, .42), M('MULTIPLY', v, 1.5), seed), 4, .6)
    c, d = rgb(base), rgb(dark); colour = mix(M('MULTIPLY', late, figure), c, d); colour = mix(1.0, colour, mix(fibre, (.70, .69, .67, 1), (1.28, 1.27, 1.25, 1)), 'MULTIPLY'); colour = mix(M('MULTIPLY', pore, .52), colour, (d[0] * .35, d[1] * .33, d[2] * .30, 1)); colour = mix(1.0, colour, mix(age, (.48, .46, .44, 1), (1.42, 1.41, 1.38, 1)), 'MULTIPLY'); tint = step(o.outputs['Random'], 0, 1, .84 * tone, 1.12 * tone); colour = mix(1.0, colour, vec(tint, tint, tint), 'MULTIPLY')
    # 边角：手摸得到的棱磨掉了漆，露出浅一点的木头
    bv = n.new('ShaderNodeBevel'); bv.samples = 6; bv.inputs[0].default_value = .022; dt = n.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(g.outputs['Normal'], dt.inputs[1]); edge = M('MULTIPLY', step(dt.outputs['Value'], .995, .90), step(noise(vec(M('MULTIPLY', u, 2.4), M('MULTIPLY', v, 7), seed), 5, .7), .40, .62)); colour = mix(M('MULTIPLY', edge, .62), colour, rgb(worn))
    L(colour, bs.inputs['Base Color']); L(M('ADD', M('ADD', rough - .10, M('MULTIPLY', age, .22)), M('MULTIPLY', pore, .2)), bs.inputs['Roughness']); bs.inputs['Specular IOR Level'].default_value = .45; bs.inputs['Coat Weight'].default_value = coat; bs.inputs['Coat Roughness'].default_value = .22
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .006; L(M('SUBTRACT', M('ADD', M('MULTIPLY', late, .55), M('MULTIPLY', fibre, .5)), M('MULTIPLY', pore, .7)), bp.inputs['Height']); L(bp.outputs[0], bs.inputs['Normal']); MATS[name] = m; return m
def cube(name, x0, y0, z0, x1, y1, z1, m, bevel=.012, seg=2):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; o = add(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [m], smooth=False)
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = bevel; q.segments = seg
    return o
GLOW = .115                                                                         # 木格窗后面那点灯有多亮
HEAD = []                                                                            # 横梁上的东西：照机器的那盏面光不照它们，不然梁脸上糊一片白
def bar(name, x0, y0, x1, y1, f, back, m, bevel=.02, seg=2, head=True):
    """一根方木：正面在 f，画面上正好占 (x0,y0)-(x1,y1)，往后到 back"""
    a, b = P(x0, y1, f), P(x1, y0, f); o = cube(name, a.x, f, a.z, b.x, back, b.z, m, bevel, seg); head and HEAD.append(o); return o
def tube(x0, x1, y, f, r, m, segs=20):
    V, F = [], []; c = P(0, y, f).z
    for x in (x0, x1): V += [(P(x, y, f).x, f + r * math.cos(2 * math.pi * i / segs), c + r * math.sin(2 * math.pi * i / segs)) for i in range(segs)]
    F = [(i, (i + 1) % segs, segs + (i + 1) % segs, segs + i) for i in range(segs)] + [tuple(range(segs))[::-1], tuple(range(segs, 2 * segs))]; o = add('灯管', V, F, [m]); HEAD.append(o); return o
def lamp_mat():
    if '灯管' in MATS: return MATS['灯管']
    m = bpy.data.materials.new('灯管'); m.use_nodes = True; t = m.node_tree; n = t.nodes; n.clear(); e, o, lw, r_ = (n.new(k) for k in ('ShaderNodeEmission', 'ShaderNodeOutputMaterial', 'ShaderNodeLayerWeight', 'ShaderNodeValToRGB')); lw.inputs[0].default_value = .5; q = r_.color_ramp.elements; q[0].color, q[1].color = (1, .70, .34, 1), (.50, .22, .07, 1); q[0].position, q[1].position = .25, .95
    t.links.new(lw.outputs['Facing'], r_.inputs[0]); t.links.new(r_.outputs[0], e.inputs[0]); e.inputs[1].default_value = 1.9; t.links.new(e.outputs[0], o.inputs[0]); MATS['灯管'] = m; return m
def lattice(x0, x1, y0, y1, f):
    """横梁中段的木格窗，照铁斋家那一排：细格子，有的格填上木片，后面一点点暖光。压得很暗，不抢下面的电视"""
    k = K; wood, fill = timber('格', '#1a110c', '#0c0705', rough=.5, bump=.2, coat=0, worn='#5a4028'), timber('格片', '#2a1c13', '#120a06', ring=.02, rough=.5, bump=.2, coat=0, worn='#5a4028'); h = y1 - y0; rows = 4; c = h / rows; cols = max(4, round((x1 - x0) / c)); cw = (x1 - x0) / cols; t = 1.7 * k; q = np.random.default_rng(int(x0) + 5)
    # 格子后面是隔壁屋里的一点灯：左右慢慢亮起来又暗下去，下沿比上沿亮
    back = bpy.data.materials.new('格后'); back.use_nodes = True; nt = back.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = rgb('#120a06'); b.inputs['Roughness'].default_value = .9; new, ln = nt.nodes.new, nt.links.new; gm, sx, wv, up, mu = new('ShaderNodeNewGeometry'), new('ShaderNodeSeparateXYZ'), new('ShaderNodeTexNoise'), new('ShaderNodeMapRange'), new('ShaderNodeMath'); rp = new('ShaderNodeMapRange'); cm = new('ShaderNodeCombineXYZ')
    ln(gm.outputs['Position'], sx.inputs[0]); ln(sx.outputs[0], cm.inputs[0]); ln(cm.outputs[0], wv.inputs['Vector']); wv.inputs['Scale'].default_value = .38; wv.inputs['Detail'].default_value = 1; rp.interpolation_type = 'SMOOTHSTEP'; ln(wv.outputs[0], rp.inputs[0]); [setattr(rp.inputs[a + 1], 'default_value', v) for a, v in enumerate((.40, .66, .04, 1))]
    ln(sx.outputs[2], up.inputs[0]); [setattr(up.inputs[a + 1], 'default_value', v) for a, v in enumerate((P(0, y1, f + .25).z, P(0, y0, f + .25).z, 1, .28))]; mu.operation = 'MULTIPLY'; ln(rp.outputs[0], mu.inputs[0]); ln(up.outputs[0], mu.inputs[1]); mu2 = new('ShaderNodeMath'); mu2.operation = 'MULTIPLY'; ln(mu.outputs[0], mu2.inputs[0]); mu2.inputs[1].default_value = GLOW; ln(mu2.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1, .47, .15, 1)
    cube('格后', P(x0 - 12, 0, f + .25).x, f + .25, P(0, y1 + 6, f + .25).z, P(x1 + 12, 0, f + .25).x, f + .27, P(0, y0 - 6, f + .25).z, back, 0)
    for i in range(1, cols): x = x0 + i * cw; bar('竖格', x - t / 2, y0, x + t / 2, y1, f + .02, f + .07, wood, .003, 1)
    for j in range(1, rows): y = y0 + j * c; bar('横格', x0, y - t / 2, x1, y + t / 2, f, f + .05, wood, .003, 1)
    # 填的木片照那一排的规矩：两格见方的大片隔几格一块，上下错开；旁边偶尔跟一片小的
    i, up = int(q.integers(1, 3)), 0
    while i < cols - 2:
        j = 0 if up else rows - 2; up = 1 - up; bar('格片', x0 + i * cw + t * .8, y0 + j * c + t * .8, x0 + (i + 2) * cw - t * .8, y0 + (j + 2) * c - t * .8, f + .045, f + .075, fill, .004, 1)
        if q.random() < .5: a, b_ = i + 2, (rows - 1 if j == 0 else 0); bar('格片', x0 + a * cw + t * .8, y0 + b_ * c + t * .8, x0 + (a + 1) * cw - t * .8, y0 + (b_ + 1) * c - t * .8, f + .045, f + .075, fill, .004, 1)
        i += int(q.integers(4, 7))
    for a in ((x0 - 3 * k, y0, x0, y1), (x1, y0, x1 + 3 * k, y1)): bar('格框', *a, f - .05, f + .1, wood, .006, 1)
def header(x0, x1, above, top, title, post=None):
    """一段横梁：上梁、凹进去的板（标题写在上面）、木格窗、鸭居、鸭居后面的灯管。above 是这一段最多往上画到哪"""
    k = K; y0, y1 = top - 78 * k, top - 12.5 * k; big, plank, low = timber('上梁', '#33231a', '#150c08', ring=.030, bump=.45, coat=.04), timber('梁板', '#5b4431', '#2a1a10', ring=.034, bump=.45, coat=.35, figure=.62), timber('鸭居', '#6b5440', '#35231a', ring=.020, bump=.3, coat=.35)
    bar('上梁', x0, above, x1, y0, -.66, .2, big, .045, 3); bar('压条', x0, y0 - .5, x1, y0 + 3.2 * k, -.50, .1, low, .012, 2)
    split = title + 3 * k; bar('梁板', x0, y0, split, y1 + 2, -.30, -.1, plank, .004, 1); lattice(split + 3 * k, x1 - 3 * k, y0 + 3.2 * k, y1 - 2.4 * k, -.34)
    bar('垫条', x0, y1 - 2.4 * k, x1, y1 + 1, -.44, .1, big, .010, 2); bar('鸭居', x0, y1, x1, top, -.62, -.50, low, .030, 3)
    # 灯：一节一节的细灯管，两头有灯脚，挂在鸭居背后。鸭居在眼睛上方时看得见它的底面，灯要让到底面以下才露得出来
    foot, r = mat('灯脚', '#2a211b', .45, .4, bump=.05), .017 * k ** .5; y = max(top, H / 2 - (H / 2 - top) * (FAR - .62) / (FAR - .50)) + r * 100 + .3; long = 372 * k; n = max(1, round((x1 - x0) / long)); w = (x1 - x0) / n; bar('灯槽', x0, top - 3 * k, x1, top, -.50, -.26, foot, .004, 1)
    for i in range(n): a, b = x0 + i * w, x0 + (i + 1) * w; tube(a + 9 * k, b - 9 * k, y, -.45, r, lamp_mat()); [bar('灯脚', c - 3.2 * k, top - .5, c + 3.2 * k, y + r * 100 + .5, -.47, -.40, foot, .006, 2) for c in (a + 6 * k, b - 6 * k)]
def plinth(x0, x1, floor, below, stiles):
    """地台正面：台面、一道厚边、凹进去的板、隔开的立木"""
    k = K; top_, edge, panel, frame = timber('台面', '#5a4330', '#2a1a10', ring=.03, coat=.4), timber('台边', '#6e5338', '#382519', ring=.022, bump=.3, coat=.35), timber('台板', '#3a281b', '#1a0f09', ring=.036, bump=.35), timber('台框', '#33231a', '#150c08', ring=.026, bump=.35)
    z = P(0, floor).z; a, b = P(x0, 0).x - .4, P(x1, 0).x + .4; cube('台面', a, -.50, z - .10, b, 2.9, z, top_, .004); y0 = H / 2 + (floor - H / 2) * FAR / (FAR - .60) if floor > H / 2 else floor; y = y0 + 10 * k          # y0：前沿的上棱和台面一样高时，在画面上落在哪；再高就挡住机器的脚
    bar('台边', x0, y0, x1, y, -.60, -.2, edge, .028, 3, False); bar('台板', x0, y, x1, below, -.36, .3, panel, .004, 1, False); bar('台框', x0, y - 1, x1, y + 3.4 * k, -.46, 0, frame, .008, 2, False)
    for x in stiles: bar('立木', x - 7 * k, y + 3 * k, x + 7 * k, below, -.45, 0, frame, .012, 2, False)
if not FILE:
    X = W / 200 + 8; backing = 2.5; EX = PAD[0] + 60; tall = which == 'tall'; glyph = 118 * K                   # 标题三个字多宽，格窗从它右边开始
    if tall:
        for i, b in enumerate(D['bays']):
            up = D['bays'][i - 1]['floor'] + 26 if i else -PAD[1] - 60; header(-EX, W + EX, up, b['top'], 20 + glyph * (1 if i == 0 else .68) + 26)
            nxt = D['bays'][i + 1]['floor'] if i + 1 < len(D['bays']) else None; plinth(-EX, W + EX, b['floor'], b['floor'] + 27 if nxt else H + PAD[1] + 60, () if nxt else (-60, 268, 552, 880))
    else:
        l, r_ = D['bays']; header(-EX, 853, -PAD[1] - 60, l['top'], 36 + glyph + 46); header(887, W + EX, -PAD[1] - 60, r_['top'], 916 + glyph * .68 + 46); plinth(-EX, W + EX, l['floor'], H + PAD[1] + 60, (-90, 300, 1160, 1530))
        a, b = P(851, 0, -.74), P(889, 0, -.74); HEAD.append(cube('柱', a.x, -.74, -9, b.x, .3, 9, timber('柱', '#4b3524', '#22150d', 'z', ring=.026, bump=.35, coat=.4), .040, 3))
    for i, b in enumerate(D['bays']):                                                # 真正照亮机器的面光：在梁前面往里斜着打，不照横梁
        t0 = P(0, b['top'], -.5).z; la = bpy.data.lights.new('灯', 'AREA'); la.shape = 'RECTANGLE'; la.size = 2 * X; la.size_y = .34; la.energy = 190 * (1 if not tall else .8); la.color = (1, .80, .54); lo = bpy.data.objects.new('灯', la); col.objects.link(lo); lo.location = (0, -1.5, t0 + .25); lo.rotation_euler = (math.radians(32), 0, 0)
        try:
            ex = bpy.data.collections.new('不照横梁'); [ex.objects.link(o) for o in HEAD]; lo.light_linking.receiver_collection = ex; [setattr(c_.light_linking, 'link_state', 'EXCLUDE') for c_ in ex.collection_objects]
        except Exception as e: print('Error 灯光分组没成', e)
        # 照横梁的：从上往下擦着打，木纹和棱才显；右边近吊灯，亮一些
        for x, e, sz in ((W * .80, 15, 1.6), (W * .24, 9.5, 1.8)) if not tall else ((W * .72, 10, 1.3), (W * .2, 7, 1.3)):
            q = bpy.data.lights.new('擦光', 'AREA'); q.size = sz; q.energy = e; q.color = (1, .85, .66); o = bpy.data.objects.new('擦光', q); col.objects.link(o); p_ = P(x, b['top']); o.location = (p_.x, -2.5, t0 + 2.7); o.rotation_euler = (Vector((p_.x, -.5, t0 + .35)) - o.location).to_track_quat('-Z', 'Y').to_euler()
            on = bpy.data.collections.new('只照横梁'); [on.objects.link(h_) for h_ in HEAD]; o.light_linking.receiver_collection = on
    cube('墙后', -X, backing + .12, -12, X, backing + .2, 12, DARK(), 0)
    for i in range(int(2 * X / 1.1) + 1): x = -X + i * 1.1; cube('后墙板', x + .006, backing, -12, x + 1.094, backing + .1, 12, timber('后墙', '#3a2313', '#180c06', 'z', ring=.08, bump=.3), .018)
    # 屋里那盏吊灯：从右上方远处来，暗，带一点暖，让下半截和地台看得清
    for loc, aim, e, c, sz in (((5.5, -11, 6.5), (0, 0, -2.2), 1500, (1, .78, .54), 3.2), ((-9, -10, 0), (0, 0, -1), 280, (.55, .68, .85), 5)):
        q = bpy.data.lights.new('屋里', 'AREA'); q.size = sz; q.energy = e; q.color = c; o = bpy.data.objects.new('屋里', q); col.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = False
    # 机器后面漏过来的暖光
    for x, z, e in ((-4.9, .6, 26), (-1.4, 2.0, 28), (1.2, -1.6, 15), (3.9, .4, 34), (6.2, -2.2, 22)) if which == 'wide' else ((-2.8, 3.2, 20), (.6, 1.4, 22), (3.1, 3.4, 20), (-2.2, -2.7, 20), (1.6, -3.0, 24)):
        q = bpy.data.lights.new('后光', 'AREA'); q.size = 1.0; q.energy = e; q.color = (1, .56, .22); o = bpy.data.objects.new('后光', q); col.objects.link(o); o.location = (x, backing - .7, z); o.rotation_euler = (math.radians(90), 0, 0); o.visible_camera = False
else:
    for loc, rot, e, c, sz in (((-2.0, -6.5, 7.0), (50, 0, -16), 1900, (1, .82, .58), 5), ((6.5, -5, -1), (84, 0, 52), 260, (.6, .74, .9), 5), ((0, -9, 0), (90, 0, 0), 520, (1, .86, .7), 8)):
        q = bpy.data.lights.new('光', 'AREA'); q.size = sz; q.energy = e; q.color = c; o = bpy.data.objects.new('光', q); col.objects.link(o); o.location = loc; o.rotation_euler = tuple(map(math.radians, rot)); o.visible_glossy = False
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .22, .17, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .055 if not FILE else .12

# ---------- 镜头和出图 ----------
cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); col.objects.link(co); co.location = (0, -FAR, 0); co.rotation_euler = (math.radians(90), 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan((W + 2 * PAD[0]) / 200 / FAR); S.camera = co
r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = round((W + 2 * PAD[0]) * zoom), round((H + 2 * PAD[1]) * zoom); r.resolution_percentage = 100; c = S.cycles; c.samples = samples; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.sample_clamp_indirect = 4; r.film_transparent = FILE
p = bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; c.device = 'GPU' if any(d.use for d in p.devices) else 'CPU'
except Exception as e: print('用处理器', e)
S.view_settings.view_transform = 'AgX' if False else 'Filmic'; S.view_settings.look = 'Medium High Contrast'; S.view_settings.exposure = .35
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if FILE else 'RGB'; r.filepath = str(ROOT / f'out/orgs/kinseki/{which}_{light}.png')
if CROP: tw, th = W + 2 * PAD[0], H + 2 * PAD[1]; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x = (CROP[0] + PAD[0]) / tw, (CROP[2] + PAD[0]) / tw; r.border_max_y, r.border_min_y = 1 - (CROP[1] + PAD[1]) / th, 1 - (CROP[3] + PAD[1]) / th; r.filepath = str(ROOT / f'out/orgs/kinseki/_试_{which}_{light}.png')
bpy.ops.render.render(write_still=True); print('出图', r.filepath)
