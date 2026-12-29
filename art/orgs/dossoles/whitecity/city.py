"""多索雷斯的白模城市：照《多索雷斯假日》宣传片 0:31.7 到 0:34.2 那座转播用的模型。楼、山、船、海岸都直接用近景的模型
（art/near/_dossoles/city_duosuoleisi.py，只读），换成白料子；有人的地方各算一处，能单独变蓝。
用法（在项目文件夹里）：
  Blender -b --factory-startup -P art/orgs/dossoles/whitecity/city.py -- <机位> <白|蓝|空> <输出.npz> [缩放 1] [采样 64]
机位在 shots.json。空 是没有楼的空地，开场楼长起来之前露着的那层。机位里写了 frame 的是给网页用的：同一个镜头、四边多留一圈，
海上的小船拿掉（网页里现画，会走），另存成 boats.json。
输出里有：rgb 线性颜色、pos 世界坐标、idx 是什么东西、proj 世界坐标到设计稿画面的矩阵、frame 这张图占设计稿的哪一块、plots 每栋楼的地块。"""
import sys, math, json, pathlib, bpy, numpy as np
sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[4]; sys.path[:0] = [str(ROOT / 'art/near/common'), str(ROOT / 'art/near/_dossoles')]
import citykit, city_duosuoleisi as C
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; SHOT, TONE, OUT = A[:3]; Z = float(A[3]) if len(A) > 3 else 1; SPP = int(A[4]) if len(A) > 4 else 64
T = C.T; DROP = .030                                                      # 城比外面的地高出多少
SHOTS = json.load(open(pathlib.Path(__file__).with_name('shots.json')))
S = SHOTS[SHOT]; S = {**SHOTS[S['like']], **S} if 'like' in S else S; W, H = S['size']; FRAME = S.get('frame', [0, 0, W, H]); WEB = 'frame' in S; ONLY = S.get('only')          # ONLY：只渲这几处，给档案表底的淡印用

# ---------- 哪些地方有人：代号、范围。范围是城里的坐标（近景模型那一套，东西 ±1，南北 ±0.75） ----------
SX, SY = C.SHIP; _a = math.radians(139); CA, SA = math.cos(_a), math.sin(_a)
def aboard(x, y): u, v = (x - SX) * CA + (y - SY) * SA, -(x - SX) * SA + (y - SY) * CA; return -.215 < u < .165 and abs(v) < .055
near = lambda a, b, w, d: lambda x, y, z: abs(x - a) < w and abs(y - b) < d
PLACES = {'社区西': near(-.905, .490, .056, .056), '社区中': near(-.808, .560, .052, .055), '社区东': near(-.710, .505, .047, .055), '艺术馆': near(C.GAL[0], C.GAL[1], .135, .062),
          '市长楼': near(.775, .365, .056, .056), '贸易部': lambda x, y, z: abs(x - .826) < .080 and abs(y + .126) < .036 and z < T + .09, '老街': None, '游轮': None, '接应船': None, '转播台': None, '阳伞南': None, '阳伞北': None}
CODE = {k: 10 + i for i, k in enumerate(PLACES)}
CREW = ('ship', 'ship2', 'shipd', 'sail', 'glowp', 'glow')

# ---------- 从近景模型搭起来 ----------
FLAT = ('sea', 'shoal', 'foam', 'sand', 'road', 'pave', 'grass', 'pool', 'lane')
class Shy(citykit.M):
    """楼和挂在外面的小屋有不少面正好重合，光算出来是黑的：每一块错开一根头发丝"""
    def __init__(s): super().__init__(); s.q = np.random.default_rng(3)
    def add(s, k, v, f):
        if not k.startswith(FLAT): a, b, c = s.q.uniform(-.0006, .0006, 3); v = [(x + a, y + b, z + c * .5) for x, y, z in v]
        super().add(k, v, f)
def quiet(f): return lambda m, r, *a, **k: f(citykit.M(), r, *a, **k)       # 不要这一样，但随机数照取，别的楼位置才不变
raw_mountain, raw_ship, raw_old = C.mountain, C.ship, C.oldh; parts = {}
def mountain(m, r): q = parts['山'] = citykit.M(); return raw_mountain(q, r)
def ship(m, r): raw_ship(parts.setdefault('游轮', citykit.M()), r)
def oldh(m, r, x, y, w, d, h, k):
    houses.append((x, y)); q = citykit.M(); raw_old(q, r, x, y, w, d, h, k); old.append(((x, y), q))
if WEB: afloat = citykit.M(); raw_boats = C.boats; C.boats = lambda m, r: raw_boats(afloat, r)
class Plots(C.City):
    """记下每栋楼占的地块，开场时一栋栋长"""
    def __init__(s, *a): super().__init__(*a); plots.append(s.R)
plots = []; C.City = Plots
houses, old = [], []; C.hull, C.tree, C.mountain, C.ship, C.oldh = quiet(C.hull), quiet(C.tree), mountain, ship, oldh
city = Shy(); C.build(city)
JOSE = min(houses, key=lambda p: math.hypot(p[0] + .812, p[1] + .02))
for at, q in old:
    tgt = parts.setdefault('老街', citykit.M()) if at == JOSE else city
    for k, (v, f) in q.d.items(): tgt.add(k, v, f)

# ---------- 自己加的小东西：都立在地上或水上 ----------
def umbrella(x, y, s=1.0):
    q = citykit.M(); n = 12; R, h = .030 * s, .044 * s; q.box('wall', x, y, T, .004 * s, .004 * s, h)
    rim = [(x + R * math.cos(i * math.tau / n), y + R * math.sin(i * math.tau / n), T + h * .80) for i in range(n)]; [q.add(('mark', 'wall')[i // 2 % 2], [rim[i], rim[(i + 1) % n], (x, y, T + h * 1.12)], [(0, 1, 2)]) for i in range(n)]; q.box('wall3', x + R * .7, y - R * .8, T, .040 * s, .015 * s, .006 * s); return q
def launch(x, y, a, s=1.0):
    """接应的快艇"""
    q = citykit.M(); c, e = math.cos(a), math.sin(a); P = lambda u, v: (x + (c * u - e * v) * s, y + (e * u + c * v) * s); z = T - .006
    q.prism('mark', [P(-.034, -.012), P(.018, -.012), P(.036, -.005), P(.044, 0), P(.036, .005), P(.018, .012), P(-.034, .012)], z, z + .013 * s); q.prism('ship', [P(-.024, -.0075), P(.008, -.0075), P(.014, 0), P(.008, .0075), P(-.024, .0075)], z + .013 * s, z + .024 * s, .9); q.prism('ship', [P(-.016, -.005), P(-.002, -.005), P(-.002, .005), P(-.016, .005)], z + .024 * s, z + .030 * s); return q
def stand(x, y):
    """海滩上的转播台：官方俯瞰图（Avg_20_I01）沙滩上那两座计分牌一样的看台，做大一点"""
    q = citykit.M(); q.box('wall', x, y, T, .084, .050, .010); q.box('mark', x, y + .014, T + .010, .070, .014, .058)
    for i in (-1, 1): q.box('wall', x + i * .038, y + .014, T + .010, .006, .018, .066)
    for i in range(4): q.box('wall', x, y + .0055, T + .020 + i * .0125, .050 - .010 * (i % 2), .003, .0035)
    q.box('wall', x, y + .014, T + .068, .084, .022, .006); q.box('wall', x - .026, y - .014, T + .010, .010, .010, .018); q.box('wall', x - .026, y - .020, T + .028, .012, .020, .010); return q
def layers(dz=.0185, nx=150, ny=112):
    """小山做成建筑模型的样子：一块块等高板叠起来"""
    q = citykit.M(); cx, cy, rx, ry = C.MT; X = [cx - rx + 2 * rx * i / nx for i in range(nx + 1)]; Y = [cy - ry + 2 * ry * j / ny for j in range(ny + 1)]
    G = np.array([[C.mheight(x, y) for x in X] for y in Y]); K = np.pad(G, 2, mode='edge'); G = sum(K[2 + a:2 + a + ny + 1, 2 + b:2 + b + nx + 1] * w for a, b, w in [(a, b, (3 - abs(a)) * (3 - abs(b))) for a in range(-2, 3) for b in range(-2, 3)]) / 81
    for k in range(int(G.max() / dz) + 1):
        lo = k * dz + .002; z0, z1 = T - .003 + k * dz, T - .003 + (k + 1) * dz
        for j in range(ny):
            for i in range(nx):
                c = [(X[i + a], Y[j + b], G[j + b, i + a] - lo) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
                if max(v[2] for v in c) <= 0: continue
                o = []
                for a, b in zip(c, c[1:] + c[:1]):
                    if a[2] > 0: o.append((a[0], a[1], 0))
                    if (a[2] > 0) != (b[2] > 0): u = a[2] / (a[2] - b[2]); o.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 1))
                if len(o) < 3: continue
                q.add('stat', [(x, y, z1) for x, y, _ in o], [tuple(range(len(o)))])
                for a, b in zip(o, o[1:] + o[:1]):
                    if a[2] and b[2]: q.add('stat', [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)], [(0, 1, 2, 3)])
    return q, (int(C.mheight(cx + .030, cy + .012) / dz) + 1) * dz - C.mheight(cx + .030, cy + .012)
parts['接应船'] = launch(-.255, -.405, 2.55, 1.35); parts['转播台'] = stand(-.800, -.520); parts['阳伞南'] = umbrella(-.618, -.332, 1.3); parts['阳伞北'] = umbrella(-.770, -.330, 1.3)

# ---------- 料子 ----------
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def mat(n, col, rough=.62, bevel=.0014, spec=.25):
    q = bpy.data.materials.new(n); q.use_nodes = True; t = q.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if bevel: v = t.nodes.new('ShaderNodeBevel'); v.samples = 4; v.inputs['Radius'].default_value = bevel; t.links.new(v.outputs[0], b.inputs['Normal'])          # 棱磨圆一点，接住一道亮边
    return q
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s = bpy.context.scene
M_ = dict(白=mat('白', '#f6f3ec'), 白暗=mat('白暗', '#d6d2ca', .7, 0), 山=mat('山', '#efebe3', .8), 蓝=mat('蓝', '#1467cf', .42, .0014, .5), 蓝暗=mat('蓝暗', '#0c479b', .42, 0, .5), 金=mat('金', '#ffc21a', .35, .001, .5),
          地=mat('地', '#ffffff', .9, 0, 0), 块=mat('块', '#ffffff', .9, 0, 0), 沙=mat('沙', '#ffffff', .9, 0, 0), 跑道=mat('跑道', '#ffffff', .9, 0, 0), 海=mat('海', '#ffffff', .9, 0, 0), 浅海=mat('浅海', '#ffffff', .9, 0, 0), 沿=mat('沿', '#fff6dc', .7))
BLUE = ('crys', 'lilac', 'glass', 'win', 'conc', 'sh1', 'sh2', 'sh4', 'steel', 'ship2', 'shipd', 'pink', 'cyan', 'oran', 'wall3', 'mark')          # 变蓝时蓝的是这些；墙框、檐口、甲板、凉棚留白
DARK = ('win', 'wind', 'glassd', 'shipd', 'glow', 'glowb', 'glowp', 'conc2', 'void')
SKIP = ('lamp', 'hull', 'track', 'live', 'supp', 'powr', 'lip')
IDX = dict(外地=1, 地=2, 海=3, 浅海=4, 块=5, 沙=6, 跑道=7, 沿=8, 白=9, 金=30)
def kind(k):
    if any(k.startswith(x) for x in SKIP): return None
    if k in ('sea', 'sea2', 'shoal3', 'shoal2'): return '海', '海'
    if k == 'shoal': return '浅海', '浅海'
    if k == 'foam': return '沿', '沿'
    if k in ('sand', 'sandw'): return '沙', '沙'
    if k in ('road', 'grass', 'grass2', 'pool'): return '地', '地'
    if k == 'pave': return '块', '块'
    if k == 'lane': return '跑道', '跑道'
    if k.startswith('gold'): return '金', '金'
    return ('白暗' if k in DARK else '白'), '白'
heap = {}
def put(name, k, v, f, code=None):
    """按料子和编号归堆，最后一堆一个物体"""
    t = kind(k)
    if not t: return
    m, i = t
    if TONE == '空' and i in ('白', '金') or ONLY and code not in [CODE[n] for n in ONLY]: return
    blue = code and i == '白' and TONE == '蓝' and any(k.startswith(x) for x in BLUE); key = ({'白': '蓝', '白暗': '蓝暗'}[m] if blue else m, code or IDX[i]); V, F = heap.setdefault(key, ([], [])); n = len(V); V.extend(v); f = list({tuple(sorted(g)): g for g in f}.values()); F.extend(tuple(q + n for q in g) for g in f)          # 帆是正反两张叠着的，留一张，不然发黑
def where(v, g):
    x, y, z = (sum(v[i][j] for i in g) / len(g) for j in (0, 1, 2))
    return next((CODE[n] for n, t in PLACES.items() if t and t(x, y, z)), None)
for k, (v, f) in city.d.items():
    f = [g for g in f if min(v[i][2] for i in g) > T - .06 and not all(.700 < v[i][0] < .866 and -.275 < v[i][1] < -.1605 and v[i][2] > T + .001 for i in g)]          # 贸易部那栋退台楼前面的几栋小楼让开，露出它
    f = [g for g in f if k.startswith(FLAT) or not all(abs(v[i][0] - .655) < .026 and abs(v[i][1] + .165) < .020 and v[i][2] > T - .002 for i in g)]          # 龙舌兰落点上原来有一座小看台，让开
    if k == 'pave': pier = [g for g in f if all(abs(v[i][0] - .505) < .012 and v[i][1] < -.520 for i in g)]; f = [g for g in f if g not in pier]; put('栈桥', 'wall', v, pier)
    groups = {}
    for g in f: groups.setdefault(where(v, g) if kind(k) and kind(k)[1] == '白' else None, []).append(g)
    for code, g in groups.items(): put('城', k, v, g, code)
hill, up = layers()
for k, (v, f) in parts.pop('山').d.items():                                # 雕像立在最上面那块板上，山上的小屋照旧
    if not (k.startswith('rock') or k in ('moss', 'grass')): put('山', k, [(x, y, z + max(0, up)) for x, y, z in v] if k == 'stat' else v, f)
for k, (v, f) in hill.d.items(): put('山', k, v, f)
for n, q in parts.items():
    for k, (v, f) in q.d.items(): put(n, k, v, f, CODE[n])
P = C.COAST; coast = citykit.M()                                            # 岸边立一道窄白边：白模底板的厚度，往海里投一条影子
for a, b in zip(P, P[1:] + P[:1]): coast.beam('foam', (*a, T + .001), (*b, T + .001), .0052, .011)
put('岸', 'foam', *coast.d['foam'])
O = C.inset(C.O, .012); n = len(O); R = 16                                   # 城的底板边、外面的地
if ONLY: heap = {k: v for k, v in heap.items() if k[1] >= 10}
else: pass
side = [] if ONLY else [(x, y, T - .0008) for x, y in O] + [(x, y, T - DROP) for x, y in O]; me = heap.setdefault(('沿', IDX['沿']), ([], [])); b0 = len(me[0]); me[0].extend(side); ONLY or me[1].extend((b0 + i, b0 + n + i, b0 + n + (i + 1) % n, b0 + (i + 1) % n) for i in range(n))
out = heap.setdefault(('地', IDX['外地']), ([], [])); b0 = len(out[0]); ONLY or out[0].extend([(x, y, T - DROP) for x, y in O] + [(x * R, y * R, T - DROP) for x, y in O]); ONLY or out[1].extend((b0 + i, b0 + (i + 1) % n, b0 + n + (i + 1) % n, b0 + n + i) for i in range(n))
for (m, i), (v, f) in heap.items():
    if not v: continue
    me = bpy.data.meshes.new(f'{m}{i}'); me.from_pydata(v, [], f); me.update(); me.materials.append(M_[m]); o = bpy.data.objects.new(f'{m}{i}', me); o.pass_index = i; s.collection.objects.link(o)

# ---------- 镜头和光 ----------
d = Vector((math.sin(math.radians(S['yaw'])) * math.cos(math.radians(S['pitch'])), -math.cos(math.radians(S['yaw'])) * math.cos(math.radians(S['pitch'])), math.sin(math.radians(S['pitch']))))
cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); s.collection.objects.link(co); co.location = Vector((*S['at'], T)) + d * S['dist']; co.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cam.sensor_fit = 'HORIZONTAL'; SX_, SY_ = S.get('shift', [0, 0])
def aim(x0, y0, x1, y1): w = x1 - x0; cam.angle = 2 * math.atan(math.tan(math.radians(S.get('fov', 26)) / 2) * w / W); cam.shift_x, cam.shift_y = (W * SX_ + (x0 + x1 - W) / 2) / w, (W * SY_ - (y0 + y1 - H) / 2) / w
aim(0, 0, W, H); cam.clip_start = .05; s.camera = co
if S.get('ortho'): cam.type = 'ORTHO'; cam.ortho_scale = S['ortho']; co.rotation_euler = (0, 0, 0); co.location = (*S['at'], 5)          # 正上方往下看：量每一处有多高，路线好绕开楼
def sun(name, e, col, ang, frm): l = bpy.data.lights.new(name, 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); o.rotation_euler = Vector(frm).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
L = S.get('sun', [-.70, -.10, .70]); sun('太阳', 2.35, (1, .965, .905), 4, L)
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.98, .985, 1, 1); b.inputs[1].default_value = .50
# 地在画面上另外上黄颜料，但反到楼上的光要是黄的：镜头直接看见的是白，别的光线看见的是黄
for n, c in (('地', '#ffc61a'), ('块', '#ffd648'), ('沙', '#ffdf74'), ('跑道', '#f0a800'), ('海', '#27cde3'), ('浅海', '#58dcea')):
    t = M_[n].node_tree; lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(c), 1); mx.inputs[7].default_value = (.8, .8, .8, 1); t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(mx.outputs[2], t.nodes['Principled BSDF'].inputs['Base Color'])
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 3; r.resolution_x, r.resolution_y = round(W * Z), round(H * Z); r.pixel_aspect_x = r.pixel_aspect_y = 1; vl0 = bpy.context.view_layer; vl0.update(); PROJ = np.array(co.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=r.resolution_x, y=r.resolution_y) @ co.matrix_world.inverted(), np.float64)          # 按设计稿那一幅算，多留的一圈不影响
aim(*FRAME); r.resolution_x, r.resolution_y = round((FRAME[2] - FRAME[0]) * Z), round((FRAME[3] - FRAME[1]) * Z); r.resolution_percentage = 100; r.film_transparent = False
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
for q in pr.devices: q.use = True
s.cycles.device = 'GPU'
vl = bpy.context.view_layer; vl.use_pass_position = True; vl.use_pass_object_index = True; vl.update()
im = r.image_settings
if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; im.exr_codec = 'ZIP'; exr = pathlib.Path(OUT).with_suffix('.exr'); exr.parent.mkdir(parents=True, exist_ok=True); r.filepath = str(exr); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
f = oiio.ImageInput.open(str(exr)); D = {}; k = 0
while f.seek_subimage(k, 0):
    sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float')
    for i, c in enumerate(sp.channelnames): D[c] = a[..., i]
    k += 1
f.close(); get = lambda word, ch: next(v for c, v in D.items() if word in c and c.rsplit('.', 1)[1] == ch and 'Noisy' not in c)
rgb = np.stack([get('Combined', q) for q in 'RGB'], -1).astype(np.float16); pos = np.stack([get('Position', q) for q in 'XYZ'], -1).astype(np.float32); idx = np.rint(next(v for c, v in D.items() if 'Index' in c)).astype(np.uint8)
np.savez(OUT, rgb=rgb, pos=pos, idx=idx, proj=PROJ, frame=np.array(FRAME, np.float64), plots=np.array(plots[0], np.float64), eye=np.array(co.location), sun=np.array(Vector(L).normalized()), jose=np.array(JOSE), size=np.array([W, H])); exr.unlink(); print('出图', OUT, rgb.shape, '编号', sorted(set(idx.ravel().tolist())))
if WEB: json.dump({k: [[[round(c, 5) for c in p] for p in v], [list(g) for g in f]] for k, (v, f) in afloat.d.items()}, open(exr.with_name('boats.json'), 'w'))
