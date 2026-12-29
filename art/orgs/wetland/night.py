"""送葬那一夜的水面，照 Avg_40_i05 搭。一次搭好，按光分开拍：底光一张，六组灯光各一张，都是线性的，网页里加起来。
坐标换算：画面按 1600×900（1440×900 居中）算像素，镜头离水 4.07 米，地平线在 y 262；at(x, y) 给出水面上落在这个像素的点。
用法：<Blender> -b --factory-startup --python art/orgs/wetland/night.py -- 输出文件夹 [--w 1920] [--samples 64] [--view wide|tall] [--only base,far,…]
wide 是 1600×900（横窗），tall 是 940×1180（竖窗，820×1180 居中）。同一个世界，地平线、船的大小和各样东西的左右位置不同。
2026-12-29 第二版：摆位没动，料子全换。树皮、刻字、船板的贴图先由 bark.py 算好；雾写在料子里（按离镜头多远、离水多高），所以水里的倒影和岸上一样有雾；水是一面真的镜子加几毫米高的水纹。"""
import math, random, sys, pathlib, numpy as np, bpy
from mathutils import Vector, noise
A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda k, d: A[A.index(k) + 1] if k in A else d
OUT = pathlib.Path(A[0]); OUT.mkdir(parents=True, exist_ok=True); W = int(opt('--w', '1920')); SPP = int(opt('--samples', '64'))
TALL = opt('--view', 'wide') == 'tall'; F, HY, EYE = 1931., 330. if TALL else 262., 4.07
PLAN = dict(size=(940, 1180), mid=(410, 590), boat=(400, 957, 680), seats=(180, 390, 600), bier=(684, 655, 240), ghosts=((360, 487, 120, 5), (470, 466, 100, 6)), ice=(250, 432), fence=(470, 29), snow=602, rune=(40, 662, 142), grass=(1186, 1098, -100, 930), reed=(735, 1022, 95, 560)) if TALL else dict(size=(1600, 900), mid=(720, 450), boat=(424, 652, 676), seats=(225, 420, 615), bier=(1100, 545, 250), ghosts=((507, 361, 110, 5), (680, 376, 140, 6)), ice=(850, 351), fence=(1110, 30), snow=1235, rune=(99, 640, 136), grass=(905, 818, -110, 1550), reed=(1330, 742, 150, 1010))
def at(x, y, h=0.): d = F * (EYE - h) / (y - HY); return Vector(((x - 720) * d / F, d, h))
def by(x, d, h=0.): return Vector(((x - 720) * d / F, d, h))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.cycles.denoising_prefilter = 'ACCURATE'; S.cycles.sample_clamp_indirect = 4
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('用处理器渲', e)
S.render.resolution_x = W; S.render.resolution_y = round(W * PLAN['size'][1] / PLAN['size'][0]); S.view_settings.view_transform = 'Raw' if 'Raw' in [i.identifier for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] else S.view_settings.view_transform
lin = lambda c: tuple(((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(c[i:i + 2], 16) > 10 else int(c[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5))
ROOT = pathlib.Path(__file__).resolve().parents[3]; TEX = ROOT / 'out/orgs/wetland/tex'
IDX = dict(water=1, bank=2, tree=3, far=4, fence=5, ice=6, boat=7, bier=8, ghost=9, lamp=10, rune=11, grass=12, snow=13, candle=14)
MATS = {}; GLOW = []          # GLOW: (发光材质的节点, 强度, 组)
class Sums:
    """在节点里写算式：k(运算, a, b)，a、b 是数或者别的节点的出口"""
    def __init__(self, nt): self.nt = nt
    def __call__(self, op, *v, clamp=False):
        n = self.nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, a in enumerate(v): n.inputs[i].__setattr__('default_value', a) if isinstance(a, (int, float)) else self.nt.links.new(a, n.inputs[i])
        return n.outputs[0]
    def bell(self, x, mid, wide): q = self('DIVIDE', self('SUBTRACT', x, mid), wide); return self('EXPONENT', self('MULTIPLY', self('MULTIPLY', q, q), -1.))
    def ease(self, x, a, b): n = self.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; self.nt.links.new(x, n.inputs[0]); return n.outputs[0]
    def mix(self, t, a, b):
        n = self.nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; self.nt.links.new(t, n.inputs[0]) if not isinstance(t, (int, float)) else setattr(n.inputs[0], 'default_value', t)
        for i, c in ((6, a), (7, b)): n.inputs[i].__setattr__('default_value', (*c, 1)) if isinstance(c, tuple) else self.nt.links.new(c, n.inputs[i])
        return n.outputs[2]
    def noise(self, v, scale, detail=4, rough=.5): n = self.nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; self.nt.links.new(v, n.inputs['Vector']); return n.outputs[0]
    def stretch(self, v, s, off=(0, 0, 0)): n = self.nt.nodes.new('ShaderNodeMapping'); n.inputs['Scale'].default_value = s; n.inputs['Location'].default_value = off; self.nt.links.new(v, n.inputs[0]); return n.outputs[0]
SEEN = lambda c: tuple(-math.log(1 - min(max((v - .003) / .98, 0), .99)) for v in lin(c))          # 屏幕上想看到的颜色 → 冲洗之前该有多亮
AIR = dict(up='#7489a4', side='#22343a', low='#4f6365', glow=(400, 175, 330, 210) if TALL else (640, 150, 560, 210))
def air(k, x, y, z):
    """空气的颜色：天光在画面中间偏上，两边沉下去，贴着地发灰绿"""
    d = k('MAXIMUM', y, .001); u = k('ADD', k('MULTIPLY', k('DIVIDE', x, d), F), 720.); v = k('ADD', k('MULTIPLY', k('DIVIDE', z, d), -F), float(HY)); gx, gy, gw, gh = AIR['glow']; g = k('MULTIPLY', k.bell(u, gx, gw), k.bell(v, gy, gh)); c = k.mix(g, SEEN(AIR['side']), SEEN(AIR['up'])); return k.mix(k('MULTIPLY', k.ease(v, HY - 95., HY + 40.), .72), c, SEEN(AIR['low'])), g
def fogged(m, amount=1., floor=True):
    """把雾掺进料子里。只给镜头和倒影看，不拿它当灯"""
    nt = m.node_tree; k = Sums(nt); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); old = out.inputs[0].links[0].from_socket; geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0]); x, y, z = sep.outputs; far = k('SUBTRACT', 1., k('EXPONENT', k('MULTIPLY', k('POWER', k('DIVIDE', k('MAXIMUM', k('SUBTRACT', y, 78.), 0.), 185.), 1.25), -1.)))
    n = k.noise(k.stretch(geo.outputs['Position'], (.030, .030, .10)), 1., 4, .55); low = k('MULTIPLY', k('MULTIPLY', k('EXPONENT', k('DIVIDE', k('MAXIMUM', z, 0.), -5.5)), k.ease(y, 66., 128.)), k('MULTIPLY', k.ease(n, .34, .66), .62)); f = k('SUBTRACT', 1., k('MULTIPLY', k('SUBTRACT', 1., far), k('SUBTRACT', 1., low))) if floor else far
    colour, _ = air(k, x, y, k('SUBTRACT', z, EYE)); lp = nt.nodes.new('ShaderNodeLightPath'); f = k('MULTIPLY', k('MULTIPLY', f, amount), k('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']), clamp=True); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(colour, e.inputs[0]); GLOW.append((e.inputs[1], 1., 'base')); q = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, q.inputs[0]); nt.links.new(old, q.inputs[1]); nt.links.new(e.outputs[0], q.inputs[2]); nt.links.new(q.outputs[0], out.inputs[0]); return m
def picture(nt, file, colour=True, how='Cubic', extend='REPEAT'): n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(file), check_existing=True); n.image.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; n.interpolation = how; n.extension = extend; return n
def mat(name, col, rough=.85, grain=0., gscale=8., bump=0., stretch=(1, 1, 1), spec=.3):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; c = lin(col)
    if grain or bump:
        t = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = gscale; n.inputs['Detail'].default_value = 6; nt.links.new(t.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*[v * (1 - grain) for v in c], 1); r.color_ramp.elements[1].color = (*[v * (1 + grain) for v in c], 1); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
        if bump: q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; nt.links.new(n.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    else: b.inputs['Base Color'].default_value = (*c, 1)
    MATS[name] = fogged(m); return m
def glow(name, col, power, group):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); k = Sums(nt); lp = nt.nodes.new('ShaderNodeLightPath'); w = nt.nodes.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .35; e.inputs[0].default_value = (*lin(col), 1); p = nt.nodes.new('ShaderNodeValue'); see = lp.outputs['Is Camera Ray']; nt.links.new(k('MULTIPLY', p.outputs[0], k('SUBTRACT', 1., k('MULTIPLY', see, k('SUBTRACT', .97, k('MULTIPLY', k('SUBTRACT', 1., w.outputs['Facing']), .085))))), e.inputs[1]); GLOW.append((p.outputs[0], power, group)); return m          # 直接看见的火苗不要亮成一块白，中间亮边上暗；水里的倒影仍按真亮度算
def obj(name, V, Fc, m, idx, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], Fc); me.update(); smooth and me.shade_smooth(); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); me.materials.append(m); o.pass_index = IDX[idx]; return o
LIGHTS = []
def point(p, power, col, group, r=.05):
    l = bpy.data.lights.new('灯', 'POINT'); l.energy = power; l.color = lin(col); l.shadow_soft_size = r; o = bpy.data.objects.new('灯', l); o.location = p; S.collection.objects.link(o); o.visible_glossy = False; LIGHTS.append((o, group)); return o          # 倒影里只要火苗，不要灯那个圆球

# ---------- 水 ----------
def ripples():
    """水纹的高低，米。镜头前 7 到 47 米逐厘米算：船和树脚荡开的圈、树上滴下来的水圈、一片片被风吹皱的、整面极缓的起伏"""
    import OpenImageIO as oiio
    ppm = 80; x0, x1, y0, y1 = WAVES; w, h = round((x1 - x0) * ppm), round((y1 - y0) * ppm); X, Y = np.meshgrid(x0 + (np.arange(w) + .5) / ppm, y0 + (np.arange(h) + .5) / ppm); X, Y = X.astype(np.float32), Y.astype(np.float32); r = np.random.default_rng(21); H = np.zeros((h, w), np.float32)
    def soft(cx, cy, seed):          # 一层平滑的随机起伏，cx、cy 是一个起伏多少米
        q = np.random.default_rng(seed); g = q.uniform(-1, 1, (int((y1 - y0) / cy) + 5, int((x1 - x0) / cx) + 5)).astype(np.float32); a, b = (X - x0) / cx + 1, (Y - y0) / cy + 1; i, j = a.astype(int), b.astype(int); a, b = a - i, b - j; e = lambda t: t * t * t * (t * (t * 6 - 15) + 10); a, b = e(a), e(b); return (g[j, i] * (1 - a) + g[j, i + 1] * a) * (1 - b) + (g[j + 1, i] * (1 - a) + g[j + 1, i + 1] * a) * b
    wind = np.clip(soft(5.5, 3.2, 1) * 1.3 + soft(2.2, 1.1, 2) * .5 - .10, 0, 1); H += .0016 * soft(2.6, 1.5, 3) + .0008 * soft(1.1, .62, 4) + wind * (.00050 * soft(.34, .16, 5) + .00024 * soft(.15, .075, 6)) + (.6 + 1.1 * wind) * (.00055 * soft(1.7, .12, 7) + .00024 * soft(.8, .055, 8))          # 最后两层只有横着的细纹：竖着的树影边还是直的，灯影被拉成长条
    for (cx, cy), L, B, yaw, amp in RINGS:          # 船：离船身多远就是第几圈
        cs, sn = math.cos(yaw), math.sin(yaw); u, v = (X - cx) * cs + (Y - cy) * sn, -(X - cx) * sn + (Y - cy) * cs; d = np.hypot(np.maximum(np.abs(u) - L * .40, 0), v) - B * .40; d = d + .05 * soft(.9, .5, int(cx * 7) % 97 + 20); H += np.where(d > 0, amp * np.cos(d * 2 * math.pi / (.16 + .045 * np.clip(d, 0, 2))) * np.exp(-np.maximum(d, 0) / .75) * (.6 + .4 * soft(1.4, .8, 31)), 0)
    for _ in range(15):
        cx, cy, R = r.uniform(x0 + 3, x1 - 3), r.uniform(y0 + 5, y0 + 27), r.uniform(.18, .95)
        if any(abs(cx - q[0][0]) < q[1] * .5 + .6 and -7 < cy - q[0][1] < .5 for q in RINGS if q[1] > 1): continue          # 灯影正落在这里，水圈会把它搅花
        d = np.hypot(X - cx, Y - cy) - R; H += .0009 * np.cos(d * 2 * math.pi / .11) * np.exp(-(d / (.05 + .16 * R)) ** 2) * (1.1 - R)
    f = OUT / 'ripples.exr'; o = oiio.ImageOutput.create(str(f)); o.open(str(f), oiio.ImageSpec(w, h, 1, 'float')); o.write_image(H[::-1].astype(np.float32)[..., None].copy()); o.close(); return f
WAVES = (-17., 17., 7., 47.); RINGS = []; WAVY = []          # WAVY：水纹放大几倍。拍灯的那几张放大，灯影才拉成官方图里那种碎的长条；底光那张不放大，船和树的倒影是静的
def water():
    """最后搭：要先知道船在哪"""
    m = bpy.data.materials.new('水'); m.use_nodes = True; nt = m.node_tree; k = Sums(nt); b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin('#121d1f'), 1); b.inputs['Roughness'].default_value = .018; b.inputs['IOR'].default_value = 1.52; b.inputs['Specular Tint'].default_value = (.86, .95, .97, 1)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); P = geo.outputs['Position']; sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(P, sep.inputs[0]); x0, x1, y0, y1 = WAVES; far = k('ADD', k('MULTIPLY', k('SUBTRACT', k.noise(k.stretch(P, (.16, .42, 1)), 1., 3), .5), .010), k('MULTIPLY', k('MULTIPLY', k('SUBTRACT', k.noise(k.stretch(P, (.9, 2.6, 1)), 1., 2), .5), .0026), k.ease(k.noise(k.stretch(P, (.05, .11, 1), (3, 1, 0)), 1., 2), .46, .62))); far = k('ADD', far, k('MULTIPLY', k('SUBTRACT', k.noise(k.stretch(P, (.25, 3.4, 1)), 1., 2), .5), .0020))          # 远处的水：大起伏，加一片片吹皱的
    t = picture(nt, ripples(), False, 'Cubic', 'CLIP'); nt.links.new(k.stretch(P, (1 / (x1 - x0), 1 / (y1 - y0), 1), (-x0 / (x1 - x0), -y0 / (y1 - y0), 0)), t.inputs[0]); near = k('SUBTRACT', 1., k.ease(sep.outputs[1], 34., 46.)); high = k('ADD', k('MULTIPLY', t.outputs[0], near), k('MULTIPLY', far, k('SUBTRACT', 1., near)))
    q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = 1; WAVY.append(q.inputs['Distance']); nt.links.new(high, q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal']); fogged(m, .80); obj('水', [(-400, 2, 0), (400, 2, 0), (400, 700, 0), (-400, 700, 0)], [(0, 1, 2, 3)], m, 'water')
def litter():
    """水上漂着的：落叶、浮萍。成片聚在船边、树脚、草根，让人看得出水面在哪"""
    r = random.Random(31); groups = [(c, L, B) for (c, L, B, *_ ) in ((q[0], q[1], q[2]) for q in RINGS)]; sets = {'叶': [[], []], '萍': [[], []]}
    def put(kind, x, y, s, a, n):
        V, Fc = sets[kind]; b = len(V); V.extend((x + s * math.cos(a + i * 6.2832 / n) * (1. if kind == '萍' else (1.5 if i % 3 == 0 else .55)), y + s * math.sin(a + i * 6.2832 / n) * (1. if kind == '萍' else (1.5 if i % 3 == 0 else .55)), .004 + r.uniform(0, .004)) for i in range(n)); Fc.append(tuple(range(b, b + n)))
    for (cx, cy), L, B in groups:
        for _ in range(int(46 * L)): e = r.uniform(0, 6.2832); d = abs(r.gauss(0, .55)) + .04; x, y = cx + math.cos(e) * (L * .46 + d), cy + math.sin(e) * (B * .52 + d); put('萍' if r.random() < .74 else '叶', x, y, r.uniform(.006, .016) if r.random() < .8 else r.uniform(.016, .03), r.uniform(0, 6), 6)
    for _ in range(16):
        cx, cy = r.uniform(-15, 15), 9 + 34 * r.random() ** 1.6; k = r.uniform(.4, 1.6)
        for _ in range(int(150 * k)): put('萍' if r.random() < .8 else '叶', r.gauss(cx, .9 * k), r.gauss(cy, .5 * k), r.uniform(.006, .02), r.uniform(0, 6), 6)
    obj('浮萍', *sets['萍'], mat('浮萍', '#46543a', .7), 'water'); obj('落叶', *sets['叶'], mat('落叶', '#6d5b41', .75), 'water')

# ---------- 树 ----------
def sheet(name, V, uv, m, idx, wrap=False):
    """一张行列整齐的皮：V 是 行×列×3，uv 是 行×列×2。几百万个点，走成批的口子"""
    h, w = V.shape[:2]; me = bpy.data.meshes.new(name); a = np.arange(h * w).reshape(h, w); f = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1); n = len(f) // 4; me.vertices.add(h * w); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(n * 4); me.loops.foreach_set('vertex_index', f.astype(np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * 4, 4, dtype=np.int32)); me.uv_layers.new(name='皮').data.foreach_set('uv', uv.reshape(-1, 2)[f].astype(np.float32).ravel()); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); o.pass_index = IDX[idx]; return o
def skin(name, file, bump=0., deep=1., dim=(1., 1., 1.)):
    """贴着 bark.py 那张皮的料子：颜色、湿的地方发亮、细处的凹凸；刻字的地方单独记一层，网页里开场要亮一次"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; k = Sums(nt); b = nt.nodes['Principled BSDF']; c = picture(nt, TEX / f'{file}_色.png'); w = picture(nt, TEX / f'{file}_湿.png', False); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(w.outputs[0], s.inputs[0]); t = nt.nodes.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs[0].default_value = 1; nt.links.new(c.outputs[0], t.inputs[6]); t.inputs[7].default_value = (*dim, 1); nt.links.new(t.outputs[2], b.inputs['Base Color']); nt.links.new(k('SUBTRACT', .92, k('MULTIPLY', s.outputs[0], .55)), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .28
    if bump: h = picture(nt, TEX / f'{file}_高.png', False); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = deep; nt.links.new(h.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    o = nt.nodes.new('ShaderNodeOutputAOV'); o.aov_name = 'rune'; nt.links.new(s.outputs[1], o.inputs['Value']); MATS[name] = fogged(m); return m
FAR = [np.load(TEX / f'远树{i}_高.npy') for i in (0, 1)]
def trunk(p, r, h, seed, idx, lean=0., flare=.34, n=(150, 420), roots=1.):
    """一根真有沟的大树干：皮从 24×52 米那张上随便挑一处裹上去，整根再带几道粗棱、几个瘤，脚下伸出根来。只搭朝镜头的一大半"""
    q = np.random.default_rng(seed); w, m = n; t = np.linspace(0, 1, m)[:, None]; z = (h * t ** 1.35)[::-1]; a = np.linspace(-1.95, 1.95, w)[None, :]; i = int(q.integers(2)); T = FAR[i]; th, tw = T.shape; u = (a * r / 24 + q.uniform(0, 1)) * np.ones_like(z); v = (z / 52 + (0 if idx == 'tree' else q.uniform(.12, .3))) * np.ones_like(a); H = T[np.clip(((1 - v % 1) * th).astype(int), 0, th - 1), ((u % 1) * tw).astype(int)]
    ks = np.arange(3, 12); am = q.uniform(.008, .030, len(ks)) * (1.2 - ks / 14); ph = q.uniform(0, 6.28, len(ks)); big = sum(A * np.sin(k * a + f + .35 * np.sin(z / h * 5 + f)) for k, A, f in zip(ks, am, ph)); lobes = np.clip(sum(np.exp(-(((a - c + math.pi) % (2 * math.pi) - math.pi) / s) ** 2) * g for c, s, g in zip(q.uniform(-1.9, 1.9, 6), q.uniform(.12, .30, 6), q.uniform(.5, 1.1, 6))), 0, 1.3)
    knots = sum(g * np.exp(-((a - c) / .30) ** 2 - ((z - e) / (r * .55)) ** 2) for c, e, g in zip(q.uniform(-1.3, 1.3, 4), q.uniform(r, h * .5, 4), q.uniform(-.05, .09, 4))); R = r * (1 + flare * np.exp(-z / (1.5 * r)) + roots * lobes * .62 * np.exp(-z / (.52 * r)) - .13 * z / h + big + knots) + (H - .15) * min(1., r / 2.2)
    bend = lean * z + r * .10 * np.sin(z / h * 6 + ph[0]) * np.clip(z / r / 3, 0, 1); V = np.stack([p[0] + bend + R * np.sin(a), p[1] - R * np.cos(a), p[2] - .5 + z * np.ones_like(a)], -1); return sheet('树', V, np.stack([u, v], -1), skin(f'远皮{i}{idx}', f'远树{i}', .8, .66, (.60, .82, .80)), idx)
def tube(P, R, V, Fc, n=7):
    b = len(V); u = None
    for i, q in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = d.orthogonal().normalized() if u is None else (u - d * u.dot(d)).normalized(); w = d.cross(u)
        V.extend(q + (u * math.cos(j * 6.2832 / n) + w * math.sin(j * 6.2832 / n)) * R[i] for j in range(n))
    Fc.extend((b + i * n + j, b + i * n + (j + 1) % n, b + i * n + n + (j + 1) % n, b + i * n + n + j) for i in range(len(P) - 1) for j in range(n))
def slim(p, h, r, seed, m, idx):
    """细的、分叉的枯树：官方图里粗树干之间的那种"""
    rnd = random.Random(seed); V, Fc = [], []
    def grow(q, d, L, r, depth):
        P = [q.copy()]; R = [r]; n = 7
        for i in range(n): d = (d + Vector((rnd.uniform(-.2, .2), rnd.uniform(-.1, .1), .06))).normalized(); q = q + d * L / n; P.append(q.copy()); R.append(r * (1 - .45 * (i + 1) / n))
        tube(P, R, V, Fc)
        if depth and r > .03:
            for s in (-1, 1): grow(q.copy(), (d + Vector((s * rnd.uniform(.25, .6), rnd.uniform(-.2, .2), rnd.uniform(-.05, .3)))).normalized(), L * rnd.uniform(.55, .8), R[-1] * .82, depth - 1)
            if rnd.random() < .8: k = rnd.randint(3, 5); grow(P[k].copy(), (d + Vector((rnd.choice((-1, 1)) * rnd.uniform(.6, 1.1), 0, rnd.uniform(0, .5)))).normalized(), L * .5, R[k] * .4, 1)
    grow(Vector((p[0], p[1], p[2] - .3)), Vector((rnd.uniform(-.08, .08), 0, 1)), h * .5, r, 3); return obj('细树', V, Fc, m, idx, True)
def leaves():
    """树后头一团团的树冠：只剩雾里的影子"""
    r = np.random.default_rng(12); V, Fc = [], []; m = mat('远叶', '#2c3a34', .95)
    for i in range(46):
        x = -160 + i * 42 + r.uniform(-30, 30); d = r.uniform(215, 330); c = np.array(by(x, d, r.uniform(1, 13))); s = r.uniform(3., 7.5); n = int(260 * (s / 5) ** 2); q = r.normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = c + q * s * r.uniform(.55, 1.05, (n, 1)) * np.array([1.25, 1, .8]); e = r.normal(size=(n, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; g = np.cross(e, r.normal(size=(n, 3))); g /= np.linalg.norm(g, axis=1)[:, None]; z = r.uniform(.35, .95, (n, 1)); b = len(V); V += list(np.stack([q - e * z, q - g * z * .45, q + e * z, q + g * z * .45], 1).reshape(-1, 3)); Fc += [(b + 4 * j, b + 4 * j + 1, b + 4 * j + 2, b + 4 * j + 3) for j in range(n)]
    obj('远叶', V, Fc, m, 'far')
def forest():
    r = random.Random(8); thin = mat('细枝', '#3a403b', .95, .8, 4.5, .9, (1, 1, .10), .1)
    for i, (x, w, d) in enumerate(((236, 96, 150), (352, 44, 176), (424, 70, 168), (531, 38, 196), (640, 142, 146), (748, 40, 196), (822, 100, 158), (938, 42, 184), (1012, 60, 176), (1082, 118, 149), (1186, 40, 200), (1262, 56, 178), (1345, 132, 151), (1440, 60, 172), (1512, 120, 150), (-20, 130, 148), (110, 70, 185))): trunk(by(x, d, LANDZ(by(x, d).x, d) or 0), w * d / F / 2 * .80, 62, 30 + i, 'tree', r.uniform(-.045, .045), r.uniform(.12, .26), (360, 1100) if w > 90 else (200, 800))
    for i in range(26): x = -90 + i * 66 + r.uniform(-26, 26); d = r.uniform(230, 330); trunk(by(x, d, 1.2), r.uniform(16, 46) * d / F / 2, 92, 80 + i, 'far', r.uniform(-.06, .06), .2, (60, 220), .4)
    for i, x in enumerate((300, 470, 545, 905, 1140, 1225, 1405, 60)): d = r.uniform(136, 165); slim(by(x, d, 1.), r.uniform(26, 38), r.uniform(.45, .95), 140 + i, thin, 'tree')
    for i in range(14): x = -60 + i * 118 + r.uniform(-40, 40); d = r.uniform(200, 290); slim(by(x, d, 1.), r.uniform(26, 40), r.uniform(.45, .8), 170 + i, thin, 'far')
    leaves()
def rune_tree():
    """近处刻字的那棵。每个点都是 bark.py 那张皮上的一个像素，刀口是真的凹进去的"""
    name = '近树竖' if TALL else '近树横'; H = np.load(TEX / f'{name}_高.npy'); th, tw = H.shape; ppu = 360; p = at(*PLAN['rune'][:2]); r = PLAN['rune'][2] * p[1] / F / 2 * .92; xs = (np.arange(tw) + .5) / ppu - tw / ppu / 2; zs = (th - np.arange(th) - .5) / ppu; a = (xs / r)[None, :]; z = zs[:, None]; q = np.random.default_rng(3)
    lobes = sum(np.exp(-((a - c) / s) ** 2) * g for c, s, g in ((-1.35, .30, .9), (-.55, .20, .55), (.10, .26, .75), (.78, .22, .9), (1.45, .3, .8))); big = .020 * np.sin(4 * a + 1.) + .016 * np.sin(7 * a + 2.4 + .3 * np.sin(z)) + .010 * np.sin(11 * a + z * .4); R = r * (1 + .10 * np.exp(-z / .9) + .42 * lobes * np.exp(-z / .38) - .010 * z + big) + H - .024; bend = .018 * np.sin(z * .9 + 1.) * np.clip(z - .3, 0, 1)
    face = a + math.atan2(-p[0], p[1]); V = np.stack([p[0] + bend + R * np.sin(face), p[1] - R * np.cos(face), z * np.ones_like(a) - .22], -1)          # face：树不在画面正中，刻字那面要转过来正对镜头，不然两列字都往外偏
    RINGS.append(((p[0], p[1]), .02, 2.5 * r, 0., .0010)); sheet('刻字的树', V, np.stack(np.broadcast_arrays(((np.arange(tw) + .5) / tw)[None, :], (1 - (np.arange(th) + .5) / th)[:, None]), -1), skin(name, name), 'rune')

# ---------- 岸、木篱、荆棘、草 ----------
def bank():
    n, m = 160, 40; V = []; 
    for j in range(m + 1):
        for i in range(n + 1): x = -120 + 240 * i / n; rt = min(max((x - (-20 if TALL else 15)) / 9, 0), 1); lf = 0 if TALL else min(max((-19 - x) / 8, 0), 1); e = 124 - 30 * rt * rt * (3 - 2 * rt) - 22 * lf * lf * (3 - 2 * lf) + 7 * noise.noise(Vector((x * .06, 3, 0))) + 4 * noise.noise(Vector((x * .19, 9, 0))); y = e + (j / m) ** 1.6 * 330; h = 1.9 * (1 - math.exp(-(y - e) / 9)) + .5 * noise.noise(Vector((x * .12, y * .12, 1))) * min((y - e) / 5, 1) - .12; V.append((x * (1 + (y - e) / 200), y, h))
    global LAND; LAND = obj('岸', V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], mat('岸草', '#33402c', .95, .5, 1.2, .8), 'bank', True)
def blades(name, places, m, idx, seed):
    r = random.Random(seed); V, Fc = [], []
    for p, h, w, bend in places:
        a = r.uniform(-.5, .5); d = Vector((math.cos(a), math.sin(a), 0)); b = len(V); n = 6
        for i in range(n + 1): t = i / n; c = p + Vector((bend * h * t ** 2.1, 0, h * (t - .22 * abs(bend) * t * t))); V.extend((c - d * w * (1 - t) ** .7 / 2, c + d * w * (1 - t) ** .7 / 2))
        Fc.extend((b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(n))
    return obj(name, V, Fc, m, idx)
def LANDZ(x, y): hit = LAND.ray_cast(Vector((x, y, 30)), Vector((0, 0, -1))); return hit[1].z if hit[0] else None
def grass():
    r = random.Random(4); Q = []; GS = F * EYE / (PLAN['grass'][0] - HY) / 12.2
    for _ in range(6200):
        g0, g1, xa, xb = PLAN['grass']; x = r.uniform(xa, xb); y = g0 + r.uniform(-1, 1) * 60 * (.5 + .5 * math.sin(x * .011 + 1.3)) + r.uniform(0, 80); q = at(x, max(y, g1)); q.z = -.05; Q.append((q, GS * r.uniform(.5, 1.45) * (.8 + .35 * math.sin(x * .017)), r.uniform(.016, .036), r.uniform(.45, 1.25)))
    for _ in range(1500):          # 右下伸进水里的一片
        ra, rb, rc, rd = PLAN['reed']; x = r.gauss(ra, rc); y = rb + r.gauss(0, 16) + (x - ra) * -.05
        if x > rd: q = at(x, y); q.z = -.05; Q.append((q, GS * r.uniform(.25, .75), r.uniform(.014, .03), r.uniform(.4, 1.2)))
    for _ in range(620):          # 官方图里那种宽叶子，一丛里挑出来几根
        g0, g1, xa, xb = PLAN['grass']; x = r.uniform(xa, xb); q = at(x, max(g0 + r.uniform(-.6, 1) * 70 * (.5 + .5 * math.sin(x * .011 + 1.3)) + r.uniform(0, 80), g1)); q.z = -.05; Q.append((q, GS * r.uniform(.8, 1.7), r.uniform(.045, .085), r.uniform(.55, 1.35)))
    blades('前草', Q, mat('草', '#34412f', .7, .35, 9, 0, (1, 1, .3), .3), 'grass', 1); Q = []
    for _ in range(26000):
        x = r.uniform(-100, 1550); d = r.uniform(90, 150); q = by(x, d); hit = LANDZ(q.x, d)
        if hit is None or hit < .02 or (PLAN['fence'][0] - 10 < x < PLAN['fence'][0] + 275 and 98 < d < 113 and r.random() < .72): continue
        q.z = hit - .05; Q.append((q, r.uniform(.4, 1.3) * (1 + .5 * noise.noise(Vector((q.x * .3, d * .2, 4)))), r.uniform(.05, .11), r.uniform(-.3, .9)))
    blades('岸草', Q, mat('岸草叶', '#43543a', .9, .4, .35), 'bank', 2)
def fence():
    r = random.Random(3); w = mat('篱', '#b09a84', .9, .3, 6, .3, (1, 1, .2)); V, Fc = [], []; g = 1.0
    X = [PLAN['fence'][0] + i * PLAN['fence'][1] for i in range(10)]; T = []
    for x in X: d = 112 + r.uniform(-.8, .8); p = by(x, d); p.z = (LANDZ(p.x, d) or 0) - .1; h = r.uniform(1.75, 2.3); q = p + Vector((r.uniform(-.2, .2), 0, h)); tube([p, p.lerp(q, .9), q], [.13, .11, .01], V, Fc, 6); T.append(p + Vector((0, -.1, h * .72)))
    for a, b in zip(T, T[1:]): tube([a - Vector((.3, 0, 0)), b + Vector((.3, 0, 0))], [.07, .06], V, Fc, 6)
    for a, b in zip(T, T[1:]): tube([a - Vector((.3, 0, .72)), b + Vector((.3, 0, -.72 + r.uniform(-.12, .12)))], [.06, .05], V, Fc, 6)
    obj('木篱', V, Fc, w, 'fence'); V, Fc = [], []          # 荆棘：贴着篱脚一圈圈往前爬
    for k in range(26):
        x = r.uniform(PLAN['fence'][0] - 15, PLAN['fence'][0] + 275); d0 = r.uniform(107, 111); p = by(x, d0); g0 = LANDZ(p.x, d0) or 0; p.z = g0 + .1; P = []; a = r.uniform(0, 6.28); d = Vector((r.choice((-1, 1)), r.uniform(-.2, .1), .6)).normalized()
        for i in range(26): d = (d + Vector((r.uniform(-.25, .25), r.uniform(-.12, .12), -.12 if p.z > g0 + .75 else .16))).normalized(); p = p + d * .17; p.z = max(p.z, g0 + .02); P.append(p.copy())
        tube(P, [.05 * (1 - i / 30) for i in range(26)], V, Fc, 5)
        for q in P[2::2]: s = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.2, 1))).normalized(); tube([q, q + s * .2], [.03, .002], V, Fc, 4)
    obj('荆棘', V, Fc, mat('荆棘', '#1c2024', .8), 'fence')
    V, Fc = [], []; c = by(PLAN['snow'], 105.5); n = 90          # 新雪：木篱前一片，贴着地面，边上碎开
    for j in range(n + 1):
        for i in range(n + 1): x, y = c.x + (i / n * 2 - 1) * 9, c.y + (j / n * 2 - 1) * 7; V.append(Vector((x, y, (LANDZ(x, y) or -.3) + .05)))
    for j in range(n):
        for i in range(n):
            x, y = (i / n * 2 - 1), (j / n * 2 - 1); e = 1 - math.hypot(x, y) + .75 * noise.noise(Vector((x * 5, y * 3.2, 3))) + .3 * noise.noise(Vector((x * 16, y * 10, 5)))
            if e > .30 and V[j * (n + 1) + i].z > .02: a = j * (n + 1) + i; Fc.append((a, a + 1, a + n + 2, a + n + 1))
    obj('新雪', V, Fc, mat('雪', '#b9c5d2', .85, .12, 2, .3), 'snow', True)
def ice():
    """寒檀封住的那一片：裂成几大块，边上漂着碎的，面上结了霜"""
    r = random.Random(6); c = at(*PLAN['ice']); m = bpy.data.materials.new('冰'); m.use_nodes = True; nt = m.node_tree; k = Sums(nt); b = nt.nodes['Principled BSDF']; geo = nt.nodes.new('ShaderNodeNewGeometry'); P = k.stretch(geo.outputs['Position'], (1, .5, 1)); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = .30; nt.links.new(P, v.inputs['Vector']); crack = k('SUBTRACT', 1., k.ease(v.outputs[0], .004, .022)); frost = k.ease(k.noise(P, .55, 7, .68), .34, .60); col = k.mix(frost, lin('#5d7783'), lin('#b9c9d0')); nt.links.new(k.mix(k('MULTIPLY', crack, .8), col, lin('#2b404b')), b.inputs['Base Color']); nt.links.new(k('ADD', k('MULTIPLY', frost, .5), .12), b.inputs['Roughness']); q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .6; q.inputs['Distance'].default_value = .06; nt.links.new(k('SUBTRACT', k('ADD', frost, k('MULTIPLY', k.noise(P, 6., 4), .4)), crack), q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal']); fogged(m, .6); V, Fc = [], []
    def slab(cx, cy, a, b_, z, n, seed):
        i0 = len(V)
        for zz, e in ((-.05, 1.), (z, 1.), ): V.extend(Vector((cx + a * e * math.cos(t) * (1 + g), cy + b_ * e * math.sin(t) * (1 + g), zz)) for t, g in ((i * 6.2832 / n, .30 * noise.noise(Vector((i * .55, seed, 0))) + .12 * noise.noise(Vector((i * 1.7, seed, 3)))) for i in range(n)))
        Fc.append(tuple(range(i0 + n, i0 + 2 * n))); Fc.extend((i0 + i, i0 + (i + 1) % n, i0 + n + (i + 1) % n, i0 + n + i) for i in range(n))
    slab(c.x, c.y, 5.3, 8.6, .07, 70, 2)
    for _ in range(22): t = r.uniform(0, 6.2832); e = r.uniform(1.04, 1.40); s = r.uniform(.12, .62) * (1.6 - e * .7); slab(c.x + 5.6 * e * math.cos(t), c.y + 9. * e * math.sin(t), s, s * 2.4, r.uniform(.02, .05), 9, r.uniform(0, 99))
    obj('冰', V, Fc, m, 'ice')

# ---------- 船 ----------
def wood(name, tone, dim=1., wet=True, rough=.72):
    """旧船板：木纹、节疤、裂口从 bark.py 的船板图来；贴水的一截泡黑了，水线上有一道干掉的印子"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; k = Sums(nt); b = nt.nodes['Principled BSDF']; c = picture(nt, TEX / '船板_色.png'); h = picture(nt, TEX / '船板_高.png', False); geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0]); n = k.noise(geo.outputs['Position'], 2.2, 5, .6); t = nt.nodes.new('ShaderNodeMix'); t.data_type = 'RGBA'; t.blend_type = 'MULTIPLY'; t.inputs[0].default_value = 1; nt.links.new(c.outputs[0], t.inputs[6]); t.inputs[7].default_value = (*[v * dim / .15 for v in lin(tone)], 1); col = k.mix(k('MULTIPLY', k.ease(n, .40, .70), .45), t.outputs[2], tuple(v * dim * .45 for v in lin(tone)))
    if wet: z = k('ADD', sep.outputs[2], k('MULTIPLY', k('SUBTRACT', n, .5), .07)); w = k('SUBTRACT', 1., k.ease(z, .07, .15)); col = k.mix(k('MULTIPLY', k.bell(z, .165, .022), .30), col, lin('#6f6c5b')); col = k.mix(k('MULTIPLY', w, .72), col, lin('#14150f')); nt.links.new(k('SUBTRACT', rough, k('MULTIPLY', w, .40)), b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value = rough
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = .35; q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .9; q.inputs['Distance'].default_value = .020; nt.links.new(h.outputs[0], q.inputs['Height']); nt.links.new(q.outputs[0], b.inputs['Normal']); MATS[name] = fogged(m); return m
def boat(c, L, B, D, idx, seed, tone='#3a3632', rise=.62, yaw=0.):
    """两头翘的小木船，照 Avg_40_i05：一列列船板上一块压着下一块，两头有立柱收住，里面看得到肋骨和横梁。c 是船中间贴水那一点"""
    r = random.Random(seed); n, rows = 120, 6; k = rows * 5; cs, sn = math.cos(yaw), math.sin(yaw); pt = lambda x, y, z: Vector((c.x + x * cs - y * sn, c.y + x * sn + y * cs, z)); RINGS.append(((c.x, c.y), L, B, yaw, .0013))
    sheer = lambda u: D * (.62 + rise * abs(u) ** 2.6 * (1.12 if u > 0 else 1)); half = lambda u: B / 2 * max(1 - abs(u) ** 2.3, .015) ** .8; keel = lambda u: -.22 * D + (sheer(u) + .22 * D) * .80 * abs(u) ** 5; hull = wood('船身' + idx, tone); inner = wood('船里' + idx, '#5c5146', 1., False); rail = wood('船舷' + idx, '#857a6b', 1., False, .6)
    def side(name, inward, m):
        for sg in (-1, 1):
            U = np.linspace(-1, 1, n + 1); V = np.zeros((k + rows, n + 1, 3)); uv = np.zeros((k + rows, n + 1, 2)); row = 0
            for q in range(rows):
                off = r.uniform(0, 1), r.uniform(0, .8)
                for j in range(6):
                    t = (q + j / 5) / rows; e = (1 - j / 5) * .020 if not inward else 0          # t 从船底到船舷；每块板下沿翘出一点，压住下面那块
                    for i, u in enumerate(U): a = math.sin(t * math.pi / 2) ** .8; w = half(u) * a * (1 + e / max(a, .2)) + e * .15 * D; top = sheer(u); z = keel(u) + (top - keel(u)) * (1 - math.cos(t * math.pi / 2)) ** .9; x = u * L / 2; V[row, i] = pt(x, sg * w, z) if not inward else pt(x * .985, sg * w * .93, z * .9 + .10 * D); uv[row, i] = x / 4 + off[0], (off[1] + (j / 5) * .15)
                    row += 1
            sheet(name, V, uv, m, idx)
    side('船身', False, hull); side('船里', True, inner)
    def beam(name, P, wide, thick, m):          # 方木条：顺着 P 走
        V, Fc = [], []; b = 0
        for i, q in enumerate(P): d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); w = d.cross(Vector((0, 0, 1))); w = (w if w.length > .05 else Vector((0, 1, 0))).normalized() * wide / 2; h = w.cross(d).normalized() * thick / 2; V += [q + w + h, q - w + h, q - w - h, q + w - h]
        for i in range(len(P) - 1): Fc += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for j in range(4)]
        Fc += [(0, 1, 2, 3), tuple(range(len(V) - 4, len(V)))]; o = obj(name, V, Fc, m, idx); l = o.data.uv_layers.new(name='皮').data; s = r.random()
        for p_ in o.data.polygons:
            for li in p_.loop_indices: vi = o.data.loops[li].vertex_index; l[li].uv = (s + (vi // 4) * .11 * L / 7, s * .7 + (vi % 4) * .03)
    for sg in (-1, 1): beam('船舷', [pt(u * L / 2 * 1.004, sg * half(u) * 1.03, sheer(u) + .012) for u in np.linspace(-1, 1, 81)], .050 * L / 7 + .02, .034 * L / 7 + .012, rail)
    for sg in (-1, 1): beam('立柱', [pt(sg * L / 2 * (.982 + .034 * s), 0, keel(sg) + (sheer(sg) - keel(sg)) * s + (.05 * D if s > .9 else 0) - .02) for s in np.linspace(-.35, 1.22, 9)], .060 * L / 7 + .02, .085 * L / 7 + .02, rail)
    for u in np.linspace(-.80, .80, 13 if L > 5 else 7): beam('肋骨', [pt(u * L / 2, half(u) * .90 * math.sin(a), (keel(u) + (sheer(u) - keel(u)) * (1 - math.cos(a)) ** .9) * .9 + .125 * D) for a in np.linspace(-1.5, 1.5, 13)], .05 * L / 7 + .01, .03, inner)
    for u in ((-.585, -.02, .54) if L > 5 else (-.45, .45)): w = half(u) * .96; z = sheer(u) - .05; beam('横梁', [pt(u * L / 2, -w, z), pt(u * L / 2, 0, z), pt(u * L / 2, w, z)], .17 * L / 7, .035, rail)
    return pt, sheer, half
def lantern(p, g, s=1.):
    """提灯：底座、玻璃罩里一点火、顶盖、提环"""
    V, Fc = [], []; m = mat('铁', '#23201d', .5, spec=.5)
    for z, r, h in ((0, .085, .03), (.255, .075, .02), (.275, .05, .035)): tube([p + Vector((0, 0, z * s)), p + Vector((0, 0, (z + h) * s))], [r * s, r * s * .92], V, Fc, 12); Fc.append(tuple(range(len(V) - 12, len(V))))
    for a in (.8, 2.4, 4., 5.5): q = Vector((math.cos(a) * .072 * s, math.sin(a) * .072 * s, 0)); tube([p + q + Vector((0, 0, .03 * s)), p + q + Vector((0, 0, .255 * s))], [.006 * s] * 2, V, Fc, 4)
    tube([p + Vector((.075 * math.cos(t) * s, 0, (.29 + .11 * math.sin(t)) * s)) for t in np.linspace(0, math.pi, 9)], [.006 * s] * 9, V, Fc, 4); obj('提灯', V, Fc, m, 'lamp')
    V, Fc = [], []; tube([p + Vector((0, 0, z * s)) for z in (.05, .09, .15, .2, .235)], [.028 * s, .05 * s, .052 * s, .034 * s, .008 * s], V, Fc, 10); obj('灯火', V, Fc, glow('火' + g, '#ffe9c8', 60, g), 'lamp', True); point(p + Vector((0, -.12 * s, .2 * s)), 20 * s * s, '#ffcf98', g, .06)
def boats():
    r = random.Random(12); bx, by_, bw = PLAN['boat']; c = at(bx, by_); z = bw * c.y / F / 7; c.y += .75 * z; pt, sheer, half = boat(c, 7. * z, 1.55 * z, .72 * z, 'boat', 1, yaw=.02)
    for g, x in zip(('far', 'ty', 'mg'), PLAN['seats']): X = (x - 720) * c.y / F - c.x; u = X / 3.5 / z; lantern(pt(X, -half(u) * .30, sheer(u) + .02 * z), g, 1.25 * z)
    bx, by_, bw = PLAN['bier']; b = at(bx, by_); z = bw * b.y / F / 3.62; b.y += .5 * z; pt0, sheer, half = boat(b, 3.62 * z, 1.15 * z, .62 * z, 'bier', 2, '#35312d', .7, -.03)          # 灵舟：白布盖着的一长条，花，两头蜡烛
    pt = lambda x, y, h: pt0(x * z, y * z, h * z); n, k = 90, 44; V = [pt((i / n * 2 - 1) * 1.0, (j / k * 2 - 1) * .36, .40 + .17 * max(0, 1 - (i / n * 2 - 1) ** 4) * math.cos((j / k * 2 - 1) * 1.5) + .030 * noise.noise(Vector((i * .16, j * .07, 0))) + .022 * abs(noise.noise(Vector((i * .30 + j * .12, j * .05, 4))))) for i in range(n + 1) for j in range(k + 1)]; obj('白布', V, [(i * (k + 1) + j, (i + 1) * (k + 1) + j, (i + 1) * (k + 1) + j + 1, i * (k + 1) + j + 1) for i in range(n) for j in range(k)], mat('布', '#aeb1ab', .95, .12, 40, .15), 'bier', True)
    V, Fc = [], []
    for _ in range(460): fx = max(-1.28, min(1.28, r.choice((-1, 1)) * r.gauss(.98, .20) if r.random() < .6 else r.uniform(-1., 1.))); q = pt(fx, r.uniform(-1, 1) * .88 * half(fx / 1.81) / z if abs(fx) > .95 else r.choice((-1, 1)) * r.uniform(.24, .40), .43 + .14 * max(0, abs(fx) - .8) + r.uniform(0, .07)); s = r.uniform(.010, .030) * z; i0 = len(V); V += [q + Vector(v) * s for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; Fc += [(i0 + a, i0 + b_, i0 + e) for a in (0, 1) for b_ in (2, 3) for e in (4, 5)]
    obj('花', V, Fc, mat('花', '#d9d7cd', .8), 'bier'); fire = glow('烛火', '#ffe9c8', 50, 'la'); wax = mat('蜡', '#d8cbb0', .6)
    for x, h in ((-1.32, .20), (-1.14, .13), (-1.0, .17), (-.86, .11), (.92, .12), (1.06, .19), (1.2, .14), (1.34, .22)):
        q = pt(x, -.14 + r.uniform(-.1, .1), .40 + .16 * abs(x) ** 2.4 * .4); V, Fc = [], []; h *= z; tube([q, q + Vector((0, 0, h))], [.022 * z, .02 * z], V, Fc, 8); obj('蜡烛', V, Fc, wax, 'candle'); V, Fc = [], []; tube([q + Vector((0, 0, h + z * e)) for e in (.008, .03, .07)], [.008 * z, .016 * z, .002 * z], V, Fc, 6); obj('烛火', V, Fc, fire, 'candle')
    for x in (-1.1, 1.13): point(pt(x, -.1, .82), 9 * z * z, '#ffcf98', 'la', .12)
    for x, y, w, s in PLAN['ghosts']: q = at(x, y); q.y += .6; boat(q, w * q.y / F, 1.5, .8, 'ghost', s, '#2c2722', .6, .05)

# ---------- 光 ----------
def sky(on):
    """背后的天。镜头和倒影看到的是有明暗的雾天，照在东西上的是一层匀的冷光"""
    w = bpy.data.worlds.get('天')
    if not w:
        w = bpy.data.worlds.new('天'); S.world = w; w.use_nodes = True; nt = w.node_tree; k = Sums(nt); b = nt.nodes['Background']; t = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(t.outputs['Generated'], sep.inputs[0]); colour, _ = air(k, *sep.outputs); lp = nt.nodes.new('ShaderNodeLightPath'); seen = k('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']); nt.links.new(k.mix(seen, tuple(v * .42 for v in lin('#8a9fb0')), colour), b.inputs[0])
    w.node_tree.nodes['Background'].inputs[1].default_value = 1. if on else 0
def build():
    bank(); forest(); rune_tree(); grass(); fence(); ice(); boats(); water(); litter()
    ice_, snow_, rune_ = at(*PLAN['ice']), by(PLAN['snow'], 104.5, .8), at(*PLAN['rune'][:2]); look = lambda p, t: (Vector(p) - Vector(t)).to_track_quat('Z', 'Y').to_euler()
    for p, t, e, col, g, size in ((by(700, 330, 70), by(700, 60, 0), 210000, '#9fb4d0', 'base', 60),          # 背后的天光：给树干两侧、船沿勾一道边
                                  (by(-900, 70, 62), by(760, 150, 14), 230000, '#9db6c6', 'base', 26),          # 左边高处斜着扫过来：树皮的沟才看得出
                                  (rune_ + Vector((-1.8, -9.5, 9.5)), rune_ + Vector((0, 0, 3.2)), 1650, '#a9c4d0', 'base', 2.2),          # 只管刻字那棵
                                  (Vector((-26, -6, 22)), Vector((2, 16, 0)), 5200, '#a9c4c4', 'base', 14),
                                  (ice_ + Vector((2, 10, 9)), ice_, 1700, '#bcd3de', 'si', 5), (by(PLAN['snow'], 112, 12), snow_, 1700, '#dfe8f6', 'ek', 5)):
        l = bpy.data.lights.new(g, 'AREA'); l.energy = e; l.size = size; l.color = lin(col); o = bpy.data.objects.new(g, l); o.location = p; o.rotation_euler = look(p, t); S.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False; LIGHTS.append((o, g))
cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); S.collection.objects.link(co); co.location = (0, 0, EYE); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'; cam.lens = 36 * F / PLAN['size'][0]; cam.shift_x = (PLAN['mid'][0] - 720) / PLAN['size'][0]; cam.shift_y = -(PLAN['mid'][1] - HY) / PLAN['size'][0]; cam.clip_end = 2000; S.camera = co
build(); vl = bpy.context.view_layer; vl.use_pass_z = vl.use_pass_normal = vl.use_pass_object_index = vl.use_pass_diffuse_color = True; q = vl.aovs.add(); q.name = 'rune'; q.type = 'VALUE'
import OpenImageIO as oiio
def shoot(g):
    sky(g == 'base'); S.render.resolution_percentage = 100 if g == 'base' or W < 2400 else 50; S.cycles.samples = SPP if g == 'base' else round(SPP * .75)          # 灯光网页里只用一半大，大图时就按一半渲
    for o, k in LIGHTS: o.hide_render = k != g
    for s, p, k in GLOW: s.default_value = p if k == g else 0
    for s in WAVY: s.default_value = 5. if g in ('far', 'ty', 'mg', 'la') else 1.
    r = S.render; ims = r.image_settings
    if hasattr(ims, 'media_type'): ims.media_type = 'MULTI_LAYER_IMAGE'
    ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; e = OUT / f'{g}.exr'; r.filepath = str(e); bpy.ops.render.render(write_still=True); f = oiio.ImageInput.open(str(e)); D = {}; k = 0
    while f.seek_subimage(k, 0):
        sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float'); q = {}
        for i, c in enumerate(sp.channelnames): q.setdefault(c.rsplit('.', 1)[0], []).append(i)
        for n, ch in q.items(): D[n.split('.')[-1]] = (sp.channelnames, ch, a[..., ch])
        k += 1
    f.close(); R = {}
    for n, (names, ch, a) in D.items(): o = [names[i].rsplit('.', 1)[1] for i in ch]; key = next((z for z in ('RGBA', 'RGB', 'XYZ') if all(c in o for c in z)), o); R[n] = a[..., [o.index(c) for c in key]].squeeze().astype(np.float32)
    keep = R if g == 'base' else {'Combined': R['Combined']}; np.savez(OUT / f'{g}.npz', **keep); e.unlink(); print('拍好', g, {n: v.shape for n, v in keep.items()})
for g in opt('--only', 'base,far,ty,mg,la,si,ek').split(','): shoot(g)
