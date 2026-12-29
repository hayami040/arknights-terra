"""桌上摊开的本子，真的搭出来：木板桌、皮封面、一叠厚薄不齐的旧纸、往书脊里凹的两页、剪下来用胶带贴着的头像、徽记纸和别的零碎。正上方正交往下拍。横窗书脊竖着，竖窗书脊横着。
光分三路各渲一遍，不在这里合：key 左上斜照进来的窗光，lamp 左上角的灯，fill 屋里的散光。窗光落在哪、多亮，在 pack.py 里合的时候定，不用重渲。
一次渲好网页要的每一层：
  room        桌子、本子、钢梁那一页，没有零碎、没有头像
  p0 … p6     七个人各自那一页，连着她的大照片；只有书页那一块
  bits_on、bits_under        贴在书上的零碎：东西自己（透明底），和它们投在底下的影子
  people_on、people_under    梁上七张剪纸头像，同上
用法（项目文件夹里）：art/orgs/glasgow/book.sh wide|tall [一个单位几个像素 2] [采样 64] [哪几层，默认全部]        产物 out/orgs/glasgow/shot/<横竖>/<层>_<光>.npy，线性；范围在同名 .json
单位：厘米。书页的一个单位是 .03 厘米；X 往右、Y 往下，从书页左上角量，和网页、seats.json 一样。"""
import json, math, os, pathlib, random, sys
import bpy, numpy as np, OpenImageIO as oiio
from mathutils import Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / 'art')); import kit as K  # noqa: E402
A = sys.argv[sys.argv.index('--') + 1:]; MODE, DENSE, SAMPLES = A[0], float(A[1]), int(A[2]); WANT = A[3].split(',') if len(A) > 3 and A[3] else None
TEX, WOOD, OUT = ROOT / 'out/orgs/glasgow/tex', ROOT / 'art/orgs/routezero/out/tex2', ROOT / 'out/orgs/glasgow/shot' / MODE; OUT.mkdir(parents=True, exist_ok=True)
P = json.loads((HERE / 'seats.json').read_text())[MODE]; NAMES = list(P['seats']); W, H, TALL, S = P['w'], P['h'], P['tall'], .03; LONG, DEEP = (H, W) if TALL else (W, H)          # LONG 横跨两页的那个方向，DEEP 顺着书脊
s = K.reset('CYCLES', SAMPLES); s.cycles.adaptive_threshold = .012
at = lambda X, Y, z=0.: ((X - W / 2) * S, (H / 2 - Y) * S, z)
flip = lambda a, b: (b, a) if TALL else (a, b)                       # 横窗的写法 (跨页方向, 顺书脊方向) 换成这种窗口的 X、Y
span = lambda a0, b0, a1, b1: (*flip(a0, b0), *flip(a1, b1))
n1 = lambda a, b=0., c=0.: noise.noise(Vector((a, b, c)))


def surface(name, tex, deep=.02, rough=.85, spec=.2, tint=None, coat=0., folder=TEX, sheen=0.):
    m, nt, b, _ = K._nodes(name); L = nt.links.new
    def image(path, colour): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(path)); t.interpolation = 'Cubic'; t.extension = 'MIRROR' if folder != TEX else 'EXTEND'; t.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; t.label = '色' if colour else '高'; return t.outputs[0]
    c = image(folder / (f'{tex}_色.png' if folder == TEX else f'{tex}_colour.png'), True)
    if tint: v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; L(c, v.inputs[0]); v.inputs[1].default_value = tint; c = v.outputs[0]
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .35; b.inputs['Sheen Weight'].default_value = sheen
    if folder != TEX: L(image(folder / f'{tex}_rough.png', False), b.inputs['Roughness'])
    u = nt.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = deep; L(image(folder / (f'{tex}_高.png' if folder == TEX else f'{tex}_height.png'), False), u.inputs['Height']); L(u.outputs[0], b.inputs['Normal']); return m


# ---------- 纸面有多高 ----------
THICK = 1.5; BOARD = .34
def lie(X, Y):
    """翻开的那一页，这一点离桌面多高：靠书脊凹下去，往外鼓一点，外沿和四角微微翘"""
    a, b = flip(X, Y); d = abs(a - LONG / 2) * S; t = d / (LONG / 2 * S); v = b / DEEP
    z = BOARD + THICK * (1 - .80 * math.exp(-(d / 1.05) ** 1.15)) + .16 * math.sin(math.pi * min(1, t)) ** 1.5 + .05 * n1(X * .004, Y * .004, 3)
    return z + .20 * max(0, t - .86) ** 2 / .0196 * max(0, abs(v - .5) * 2 - .72) ** 2 / .0784 * (1 if a > LONG / 2 else .5) + .012 * n1(X * .02, Y * .02, 9)
on = lambda up: (lambda X, Y: lie(min(max(X, 0), W), min(max(Y, 0), H)) + up)


def leaf(name, box, z, mat, rough=2., seed=0, n=(90, 110), uv=None, turn=0., thick=.012, curl=0.):
    """一张纸、一块布：四边磨得不齐。z(X, Y) 是多高；turn 绕自己中心转几度（顺时针）"""
    x0, y0, x1, y1 = box; cx, cy, a = (x0 + x1) / 2, (y0 + y1) / 2, math.radians(turn); V, U, F = [], [], []; bw, bh = x1 - x0, y1 - y0
    for j in range(n[1] + 1):
        for i in range(n[0] + 1):
            u, v = i / n[0], j / n[1]; p, q = (u - .5) * 2, (v - .5) * 2
            edge = lambda k, m, o: rough * (n1(k * m / 34, o, seed) + .6 * n1(k * m / 9, o, seed + 5) + .3 * n1(k * m / 3, o, seed + 8))
            X = x0 + bw * u + edge(v, bh, 1. if p > 0 else 7.) * abs(p) ** 24 * (1 if p > 0 else -1); Y = y0 + bh * v + edge(u, bw, 2. if q > 0 else 8.) * abs(q) ** 24 * (1 if q > 0 else -1)
            dx, dy = X - cx, Y - cy; X, Y = cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)
            V.append(at(X, Y, z(X, Y) + curl * (abs(p) * abs(q)) ** 5)); U.append(uv(X, Y) if uv else (u, 1 - v))
    c = n[0] + 1; o = K.mesh(name, V, [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(n[1]) for i in range(n[0])], mat, 180, U); K.solid(o, thick, -1); return o


def desk():
    """一块板一块板拼的桌面；贴图只够 56×35，窗口再大就镜像着接下去"""
    m = surface('木', 'desk', .032, spec=.5, tint=(.40, .27, .19), coat=.10, folder=WOOD); r = random.Random(3); rows = [0, 352, 1052, 1752, 2100]; big = 56 / 42; DW, DH = 56., 35.; cy = (H / 2 - 382.5) * S
    for lap in (-2, -1, 0, 1):
        for a, b in zip(rows, rows[1:]):
            if lap % 2: a, b = 2100 - b, 2100 - a
            a, b = a + lap * 2100, b + lap * 2100
            y1, y0 = DH / 2 - a / 80 * big - .03, DH / 2 - b / 80 * big + .03; q = .10; tilt = r.uniform(-.012, .012); prof = [(y0, -1.2), (y0, -q), (y0 + q * .3, -q * .3), (y0 + q, 0), (y1 - q, 0), (y1 - q * .3, -q * .3), (y1, -q), (y1, -1.2)]; X = [-60 + 120 * i / 300 for i in range(301)]; k = len(prof)
            wob = lambda x, e, a=a: .05 * n1(x / 3.1, e, a) + .012 * n1(x / .4, e, a + 9)
            v = [(x, y + wob(x, j // 4), z + tilt * (y - y0)) for x in X for j, (y, z) in enumerate(prof)]; o = K.mesh('板', v, [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(300) for j in range(k - 1)], m, 60, [(x / DW + .5, y / DH + .5) for x, y, z in v]); o.location.y = cy
    K.plane('缝底', 160, 160, (0, 0, -.12), K.paint('缝里', '#2a1a10', rough=1, vary=.4, grain=2), (-90, 0, 0))


def body():
    """本子：封皮、两叠旧纸、夹在里面的纸片、翻开的两页"""
    flat = lambda h: (lambda X, Y: h + .02 * n1(X * .01, Y * .01, h)); r = random.Random(6); L, D = LONG, DEEP
    under, card, hide = surface('垫纸', 'under', .010, tint=(.80, .72, .60)), surface('硬纸', 'card', .02), surface('皮', 'leather', .035, .55, .4, coat=.12); fur = surface('豹纹', 'leopard', .03, .95, .1, sheen=.3)
    if TALL: leaf('垫纸1', (-150, -120, 420, 170), flat(.03), under, 5, 1, (60, 40), turn=-2.5); leaf('垫纸2', (470, -130, 820, 120), flat(.05), under, 5, 2, (50, 40), turn=2); leaf('垫纸3', (380, 900, 800, H + 46), flat(.04), card, 6, 3, (40, 30), turn=-1.5)
    else: leaf('垫纸1', (-240, -110, 520, 210), flat(.03), under, 5, 1, (60, 40), turn=-2.5); leaf('垫纸2', (560, -120, 1160, 160), flat(.05), under, 5, 2, (60, 40), turn=1.8); leaf('垫纸3', (880, 640, 1290, 806), flat(.04), card, 6, 3, (40, 30), turn=-1.5)
    left, right = (74, 60) if TALL else (118, 72); board = lambda X, Y: BOARD - .02 + .05 * n1(X * .006, Y * .006, 1)
    if TALL: leaf('封皮上', (-left, -26, W + right, H / 2 + 20), board, hide, 5, 11, (120, 120), thick=.30); leaf('封皮下', (-left, H / 2 - 20, W + right, H + 40), board, hide, 5, 12, (120, 120), thick=.30)
    else: leaf('封皮左', (-left, -24, W / 2 + 20, H + 26), board, hide, 5, 11, (120, 120), thick=.30); leaf('封皮右', (W / 2 - 20, -20, W + right, H + 24), board, hide, 5, 12, (120, 120), thick=.30)
    for name, box, turn, seed in ((('豹纹左', (-66, 640, -16, 1000), 1.2, 21), ('豹纹右', (W + 10, 60, W + 54, 250), -1.5, 22), ('豹纹右下', (W + 6, 860, W + 50, 1030), 2, 23)) if TALL else (('豹纹左', (-106, 470, -26, 784), 1.2, 21), ('豹纹右', (W + 14, 64, W + 66, 262), -1.5, 22), ('豹纹右下', (W + 6, 640, W + 60, 770), 3, 23))): leaf(name, box, flat(BOARD + .08), fur, 4, seed, (30, 90), turn=turn, thick=.05)
    leaf('皮条', (-62, -36, -8, 250) if TALL else (-74, -40, -8, 250), flat(BOARD + .16), hide, 4, 24, (24, 70), turn=2, thick=.10); leaf('皮顶', (60, -40, 330, 26) if TALL else (60, -44, 540, 30), flat(BOARD + .20), hide, 9, 25, (90, 24), turn=-1, thick=.10); leaf('皮顶右', (430, -34, 680, 26) if TALL else (700, -36, 1130, 30), flat(BOARD + .20), card, 9, 26, (90, 24), turn=.8, thick=.08)
    sheets = [surface(f'旧纸{i}', 'under', .012, tint=t) for i, t in enumerate(((1., .96, .88), (.82, .74, .60), (.66, .55, .42), (.92, .86, .74)))]
    for side in (0, 1):                                                                       # 两叠旧纸：越往下露得越多，每张歪一点
        for i in range(17):
            g = lambda k: r.uniform(0, 5) + i * k; out, up, down = g(1.5), g(.55), g(.9); drop = .085 * (i + 1); box = span(-out, -up, L / 2 + 4, D + down) if side == 0 else span(L / 2 - 4, -up, L + out, D + down)
            leaf('纸', box, lambda X, Y, d=drop: max(BOARD + .02, on(-d)(X, Y)), sheets[r.choice((0, 0, 1, 1, 2, 3))], r.uniform(1.5, 4.5), 40 + i + side * 20, (60, 60), turn=r.uniform(-.25, .25))
    slips = (((-34, 250, 40, 380), card, -4, .3), ((-30, 760, 60, 900), sheets[2], 2, .5), ((W - 70, 330, W + 30, 470), sheets[1], 3, .35), ((W - 160, H - 70, W + 24, H + 36), sheets[3], -2, .4), ((230, H - 50, 380, H + 32), sheets[1], 1.5, .45), ((430, -32, 580, 50), sheets[2], -2, .3), ((130, -28, 260, 50), sheets[1], 2.5, .35)) if TALL else (((-46, 300, 60, 432), card, -4, .3), ((-40, 610, 80, H + 34), sheets[2], 2, .5), ((W - 90, 60, W + 34, 210), sheets[1], 3, .35), ((W - 160, H - 90, W + 26, H + 32), sheets[3], -2, .4), ((330, H - 60, 520, H + 30), sheets[1], 1.5, .45), ((760, -34, 960, 60), sheets[2], -2, .3), ((160, -30, 330, 60), sheets[1], 2.5, .35))
    for box, tone, turn, d in slips: leaf('夹页', box, lambda X, Y, d=d: max(BOARD + .02, on(-d)(X, Y)), tone, 4, int(box[1]) + 90, (40, 40), turn=turn, thick=.03)
    page = surface('书页', f'{MODE}-home', .030, .9, .16); uv = lambda X, Y: (min(max(X / W, 0), 1), 1 - min(max(Y / H, 0), 1)); n = (300, 260) if TALL else (260, 300)
    leaf('前页', span(0, 0, L / 2 - .3, D), lie, page, 1.8, 71, n, uv); leaf('后页', span(L / 2 + .3, 0, L, D), lie, page, 1.8, 72, n, uv)
    cord = K.paint('绳', '#3a2417', rough=.7, vary=.2); [K.tube('绳圈', [at(x + a, y, z) for a, y, z in ((-62, 30, .5), (-50, -30, .9), (0, -46, 1.1), (48, -30, .9), (40, 24, .5))], .09, cord) for x, y in (((362, 0), (394, 0)) if TALL else ((604, 0), (640, 0)))]
    return page


def strip(name, X, Y, long, wide, turn, mat, lift=.045, seed=0):
    """一条胶带，两头撕成锯齿"""
    a = math.radians(turn); V, U = [], []; nx, ny = max(16, int(long / 3)), 14; r = random.Random(seed); ends = [[r.uniform(-1, 1) * 2.4 + (1.6 if k % 2 else -1.6) for k in range(ny + 1)] for _ in (0, 1)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny; dx = (u - .5) * long + ends[0][j] * (1 - u) ** 20 + ends[1][j] * u ** 20; dy = (v - .5) * wide + .8 * n1(u * long / 20, v, seed); p, q = X + dx * math.cos(a) - dy * math.sin(a), Y + dx * math.sin(a) + dy * math.cos(a)
            V.append(at(p, q, on(lift)(p, q) + .022 * n1(u * long / 9, v * 2, seed + 3) + .05 * abs(u * 2 - 1) ** 8 * r.uniform(.6, 1))); U.append((.5 + (u - .5) * long / 210 if long < 210 else u, 1 - v))
    c = nx + 1; o = K.mesh(name, V, [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(ny) for i in range(nx)], mat, 180, U); K.solid(o, .012, 1); return o


def photo(i, X0, Y0, turn, hexagon, margin, mat, seed=0):
    """剪下来的六边形照片：剪刀剪得不太直，角微微翘，离纸一点点。贴图上六边形占 118/150"""
    k_ = hexagon / 118; half = hexagon / 2 + margin; a = math.radians(turn); r = random.Random(i + 3 + seed); V, U = [], []; rings, seg = 26, 144; up = [r.uniform(.02, .17) for _ in range(6)]; up[4] = .02; wide = 150 * k_          # 第 4 个是顶上那个尖，被胶带压着，不翘
    for j in range(rings + 1):
        for k in range(seg):
            t = 2 * math.pi * k / seg; edge = half / max(abs(math.cos(t)), abs(math.cos(t - math.pi / 3)), abs(math.cos(t + math.pi / 3))) + .9 * n1(math.cos(t) * 3, math.sin(t) * 3, i) + .35 * n1(math.cos(t) * 14, math.sin(t) * 14, i)
            q = (j / rings) ** .8 * edge; dx, dy = q * math.cos(t), q * math.sin(t); c = (t - math.pi / 6) / (math.pi / 3); n = round(c) % 6; near = max(0, 1 - abs(c - round(c)) * 2); X, Y = X0 + dx * math.cos(a) - dy * math.sin(a), Y0 + dx * math.sin(a) + dy * math.cos(a)
            V.append(at(X, Y, lie(X, Y) + .022 + .035 * (j / rings) ** 2 + up[n] * near ** 1.5 * (j / rings) ** 5)); U.append((.5 + dx / wide, .5 - dy / wide))
    o = K.mesh('照片', V, [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(rings) for k in range(seg)], mat, 180, U); K.solid(o, .016, 1); return o


def taped(i, X, Y, turn, hexagon, margin, tex, tape, k=1., seed=0):
    """照片连着顶上那条胶带。胶带横着压住顶上那个尖：贴在两条斜边上会像长了角"""
    a = math.radians(turn - 90); far = (hexagon / 2 + margin) * 1.1547 - 9 * k
    return [photo(i, X, Y, turn, hexagon, margin, surface(f'头像{tex}', tex, .010, .62, .07), seed), strip('胶带', X + far * math.cos(a) + (2, -3, 1, 3, -2, 2, -3)[i] * k, Y + far * math.sin(a), (58, 52, 64, 54, 60, 52, 56)[i] * k, 17 * k, (-13, 8, -5, 13, -9, 6, -16)[i], tape[i in (0, 2, 3, 5)], .20, 10 + i + seed)]


def bits(tape):
    dark, pale = tape; black, tag, badge, print_ = surface('黑卡纸', 'black', .012, .6, .35), surface('编织标', 'label', .03, .95, .1), surface('徽记纸', 'badge', .05, .85, .2), surface('相纸', 'scene', .008, .42, .45); k = .76 if TALL else 1.
    bend = lambda X, Y: on(.07)(X, Y) + .10 * n1(X * .02, Y * .02, 4) + .05; fall = lambda X, Y: on(.05)(X, Y) - .5 * max(0, -X / 94) ** 2
    if TALL: return [leaf('黑卡', (-72, 372, 34, 512), fall, black, 2.5, 31, (50, 60), turn=2.5, thick=.03), leaf('标', (18, H - 22, 144, H + 34), on(.06), tag, 2, 32, (60, 30), turn=-1.6, thick=.05), leaf('徽记', (-56, 92, 80, 228), bend, badge, 3.2, 33, (80, 80), turn=38, thick=.02, curl=.35), strip('大胶带', -14, 152, 320, 26, -48.5, dark, .20, 1),
                     leaf('小照片', (W - 60, 92, W + 30, 209), lambda X, Y: lie(min(X, W), Y) + .06, print_, .6, 34, (60, 70), turn=11, thick=.03, curl=.16), strip('小胶带', W - 6, 94, 50, 16, 6, pale, .13, 2)]
    return [leaf('黑卡', (-94, 474, 46, 660), fall, black, 2.5, 31, (50, 60), turn=2.5, thick=.03), leaf('标', (4, 668, 160, 742), on(.06), tag, 2, 32, (60, 30), turn=-1.6, thick=.05), leaf('徽记', (-72, 130, 108, 310), bend, badge, 4, 33, (80, 80), turn=38, thick=.02, curl=.35), strip('大胶带', -26, 214, 420, 33, -48.5, dark, .20, 1),
            leaf('小照片', (W - 22, 128, W + 102, 288), lambda X, Y: lie(min(X, W), Y) + .06, print_, .6, 34, (60, 70), turn=11, thick=.03, curl=.16), strip('小胶带', W + 52, 132, 62, 19, 6, pale, .13, 2)]


def lamp(kind):
    for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    w = bpy.data.worlds.get('天') or bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1. if kind == 'fill' else 0
    if kind == 'fill': return
    if kind == 'key': d = bpy.data.lights.new('窗', 'SUN'); d.energy = 3.; d.angle = math.radians(3.2); to = Vector((-.78, .60, .56)); aim = Vector((0, 0, 0))
    else: d = bpy.data.lights.new('灯', 'AREA'); d.shape = 'DISK'; d.size = 9; d.energy = 26000; x, y, _ = at(44, -117); to = Vector((x, y, 17)); x, y, _ = at(477, 249); aim = Vector((x, y, 0))
    o = K.link(bpy.data.objects.new(d.name, d)); o.location = to if kind == 'lamp' else to * 60; o.rotation_euler = (aim - to if kind == 'lamp' else -to).to_track_quat('-Z', 'Y').to_euler()


CAM = bpy.data.cameras.new('镜头'); EYE = K.link(bpy.data.objects.new('镜头', CAM)); CAM.type = 'ORTHO'; CAM.clip_end = 200; s.camera = EYE
def shoot(name, box, film=False):
    """拍 box 这一块（书页的单位），三路光各一张"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0; CAM.ortho_scale = max(w, h) * S; EYE.location = at((x0 + x1) / 2, (y0 + y1) / 2, 60); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = round(w * DENSE), round(h * DENSE), 100; r.film_transparent = film; f = r.image_settings; f.file_format = 'OPEN_EXR'; f.color_mode = 'RGBA' if film else 'RGB'; f.color_depth = '16'
    for kind in ('key', 'lamp', 'fill'):
        done = OUT / f'{name}_{kind}.npy'
        if os.environ.get('RESUME') and done.exists() and np.load(done, mmap_mode='r').shape[:2] == (r.resolution_y, r.resolution_x): a = np.load(done, mmap_mode='r'); continue          # 上次渲到一半停下的，已经有的接着用
        lamp(kind); raw = OUT / f'{name}.exr'; r.filepath = str(raw); bpy.ops.render.render(write_still=True); q = oiio.ImageInput.open(str(raw)); a = q.read_image(0, 0, 0, 4 if film else 3, 'half'); q.close(); np.save(OUT / f'{name}_{kind}.npy', a); raw.unlink()
    (OUT / f'{name}.json').write_text(json.dumps({'box': box, 'dense': DENSE})); print('出图', name, a.shape, flush=True)


want = lambda name: not WANT or name in WANT
PAD = 6; PAGE = [-PAD, -PAD, W + PAD, H + PAD]; ROOM = [-350, -90, W + 350, H + 700] if TALL else [-480, -110, W + 480, H + 410]; AROUND = [-150, -70, W + 130, H + 60] if TALL else [-200, -70, W + 140, H + 50]; ys = [q[1] for q in P['seats'].values()]; ROW = [0, round(min(ys) - P['hex'] * .92), W, round(max(ys) + P['hex'] * .86)]
desk(); PAPER = body(); BOOK = list(s.objects); TAPE = surface('胶带深', 'tape', .012, .55, .35), surface('胶带浅', 'tape2', .010, .62, .3)
if want('room'): shoot('room', ROOM)
for name, make, box in (('bits', lambda: bits(TAPE), AROUND), ('people', lambda: [o for i, n in enumerate(NAMES) for o in taped(i, *P['seats'][n], P['hex'], P['margin'], f'photo{i}', TAPE, P['hex'] / 118)], ROW)):
    if not want(name): continue
    things = make()
    for o in BOOK: o.visible_camera = False
    shoot(f'{name}_on', box, True)
    for o in BOOK: o.visible_camera = True
    for o in things: o.visible_camera = False
    shoot(f'{name}_under', box)
    for o in things: bpy.data.objects.remove(o)
for i, n in enumerate(NAMES):
    if not want(f'p{i}'): continue
    for t in [t for t in PAPER.node_tree.nodes if t.type == 'TEX_IMAGE']: t.image = bpy.data.images.load(str(TEX / f'{MODE}-p{i}_{t.label}.png')); t.image.colorspace_settings.name = 'sRGB' if t.label == '色' else 'Non-Color'
    b = P['big']; things = taped(i, b['x'], b['y'], (-2.2, 1.6, -1.4, 2.0, -1.8, 1.4, -2.6)[i], b['hex'], b['hex'] / 118 * 4.4, f'big{i}', TAPE, b['hex'] / 118 * .82, 50); shoot(f'p{i}', PAGE)
    for o in things: bpy.data.objects.remove(o)
