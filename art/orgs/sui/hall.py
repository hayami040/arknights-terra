"""挂满白幅的大厅。照先导 PV 1:44（references/orgs/sui/pv/辞岁行先导_大图_白幅大厅_1分44_46.4_51.jpg 左上格）。
用法见 hall.sh。参数：横|竖 亮|暗 缩放 采样 [空] [框=左,上,右,下]        “空”是不写字，只看布；“框”是只渲底稿里那一块，试料子用，存成 …_crop左边.npz
坐标：镜头在原点朝 +Y 看，画面上底稿的 (X, Y) 和世界里 (x, z) 按针孔换算，焦距 F 个底稿单位，和 site/orgs/sui/layout.js 逐位对上"""
import bpy, json, math, pathlib, sys, random
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from timber import Joinery
A = sys.argv[sys.argv.index('--') + 1:]; one = A[0] == '单'; shape = {'横': 'wide', '竖': 'tall', '单': 'wide'}[A[0]]; lit = A[1] == '亮'; zoom, samples = float(A[2]), int(A[3]); bare = '空' in A; crop = next(([float(v) for v in a[2:].split(',')] for a in A if a.startswith('框=')), None)
HERE = pathlib.Path(__file__).resolve().parent; R = HERE.parents[2]; OUT = R / 'out/orgs/sui'; P = json.load(open(HERE / 'plan.json'))[shape]
F, U = 1500., 100.; HY = P['hy']; CX = (P['left'] + P['right']) / 2; BOX = {'wide': (-260, 1700, -520, 900), 'tall': (-180, 1000, -420, 1180)}[shape]
if one: P = dict(P, cloths=[dict(P['cloths'][0], name='单', x=120, w=240, z=1, y=1400)], left=0, right=240); CX = 120; BOX = (4, 236, 0, 1180)                 # 档案左边那一幅：只拍布，光从前面来
def at(X, Y, z): return ((X - CX) * z / U, F * z / U, (HY - Y) * z / U)                          # 底稿上的一点，离镜头 z（1 = 最近那幅）
FLOOR = -(P['K'] + 24) / U; D = F / U
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; COL = S.collection; rnd = random.Random(5); rng = np.random.default_rng(5)
def lin(h): c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)
class Mat:
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.out = s.new('OutputMaterial')
    def new(s, kind, **k):
        n = s.t.nodes.new('ShaderNode' + kind)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def link(s, a, b): s.t.links.new(a, b)
    def tex(s, scale, detail=6, rough=.55, stretch=(1, 1, 1), kind='TexNoise'):
        g = s.new('NewGeometry'); m = s.new('Mapping'); m.inputs['Scale'].default_value = stretch; s.link(g.outputs['Position'], m.inputs[0]); n = s.new(kind); n.inputs['Scale'].default_value = scale
        if kind == 'TexNoise': n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        s.link(m.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def ramp(s, v, *stops):
        n = s.new('ValToRGB'); e = n.color_ramp.elements; e[0].position, e[0].color = stops[0][0], lin(stops[0][1]); e[1].position, e[1].color = stops[-1][0], lin(stops[-1][1])
        for p, c in stops[1:-1]: q = e.new(p); q.color = lin(c)
        s.link(v, n.inputs[0]); return n.outputs[0]
    def mul(s, a, b, f=1): n = s.new('Mix', data_type='RGBA', blend_type='MULTIPLY'); n.inputs[0].default_value = f; s.link(a, n.inputs[6]); s.link(b, n.inputs[7]); return n.outputs[2]
    def bump(s, h, dist, b): n = s.new('Bump'); n.inputs['Distance'].default_value = dist; s.link(h, n.inputs['Height']); s.link(n.outputs[0], b.inputs['Normal'])
def solid(name, stops, rough=.6, scale=3, stretch=(1, 1, 1), bump=.004, spec=.4):
    m = Mat(name); b = m.new('BsdfPrincipled'); t = m.tex(scale, stretch=stretch); m.link(m.ramp(t, *stops), b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; m.bump(t, bump, b); m.link(b.outputs[0], m.out.inputs[0]); return m.m
def mesh(name, v, f, mat, smooth=False, uv=None, index=0):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat)
    if uv is not None: l = me.uv_layers.new(); l.data.foreach_set('uv', np.asarray(uv, np.float32)[[i for q in f for i in q]].ravel())
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(f))
    me.update(); o = bpy.data.objects.new(name, me); o.pass_index = index; COL.objects.link(o); return o
def block(name, x0, x1, y0, y1, z0, z1, mat, bevel=.03):
    o = mesh(name, [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    if bevel: m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 2
    return o

# ---------- 布 ----------
def linen(name, ink=None, see=.16, thin=.52, tone='#d9d5ca'):
    """薄麻布：一半漫射、一半透光，再漏一点后面的影子；经纬线很细，有深浅不匀的旧渍"""
    m = Mat(name); warp = m.tex(60, 2, .5, (1, 1, .03)); weft = m.tex(60, 2, .5, (.03, 1, 1)); stain = m.tex(.55, 7, .62, (1, 1, .55))
    c = m.ramp(stain, (.30, '#b9b3a6'), (.50, tone), (.74, '#ece8de')); c = m.mul(c, m.ramp(warp, (.3, '#efede8'), (.62, '#ffffff'))); c = m.mul(c, m.ramp(weft, (.3, '#f2f0ec'), (.62, '#ffffff')))
    through = c
    if ink:
        t = m.new('TexImage', interpolation='Cubic', extension='EXTEND'); t.image = bpy.data.images.load(str(ink)); t.image.colorspace_settings.name = 'Non-Color'; k = m.new('Mix', data_type='RGBA'); k.inputs[6].default_value = lin('#0d0b09'); m.link(t.outputs[0], k.inputs[0]); k.inputs[7].default_value = (1, 1, 1, 1)
        c = m.mul(c, k.outputs[2]); through = m.mul(through, k.outputs[2])
    d, tr = m.new('BsdfDiffuse'), m.new('BsdfTranslucent'); m.link(c, d.inputs[0]); m.link(through, tr.inputs[0]); a = m.new('MixShader'); a.inputs[0].default_value = thin; m.link(d.outputs[0], a.inputs[1]); m.link(tr.outputs[0], a.inputs[2])
    h = m.new('Bump'); h.inputs['Distance'].default_value = .003; m.link(warp, h.inputs['Height']); [m.link(h.outputs[0], q.inputs['Normal']) for q in (d, tr)]
    x = m.new('BsdfTransparent'); b = m.new('MixShader'); b.inputs[0].default_value = see; m.link(a.outputs[0], b.inputs[1]); m.link(x.outputs[0], b.inputs[2])
    if ink: m.link(k.outputs[2], x.inputs[0])
    m.link(b.outputs[0], m.out.inputs[0]); return m.m
def cloth(name, X, w, z, top, bottom, mat, seed, index=0, fold=1.):
    """一幅布：上头绷在梁上，往下垂出几道竖褶，越往下越松；两边微微卷，幅底被木轴坠平"""
    g = np.random.default_rng(seed); nx, nz = 72, 150; u = np.linspace(0, 1, nx); t = np.linspace(0, 1, nz); W = w * z / U; x0, y, z0 = at(X - w / 2, bottom, z); z1 = at(X, top, z)[2]; V, T = [], []
    waves = [(g.uniform(.7, 1.2), g.uniform(0, 6.3), .085), (g.uniform(1.7, 2.6), g.uniform(0, 6.3), .062), (g.uniform(3.4, 5.2), g.uniform(0, 6.3), .026), (g.uniform(7, 10), g.uniform(0, 6.3), .005)]; lean = g.uniform(-.05, .05); drift = [g.uniform(-.5, .5) for _ in waves]
    for k in t:
        loose = .45 + .55 * math.sin(min(1, (1 - k) * 1.25) * math.pi) ** .8; loose *= min(1, k / .05 + .12)
        d = sum(a * np.sin(f * 6.283 * u + p + q * k * 3) for (f, p, a), q in zip(waves, drift)) * loose * fold * (.7 + .5 * W); d += .05 * ((np.abs(u - .5) * 2) ** 8) * (1 if seed % 2 else -1); sway = lean * math.sin(k * 3.1)
        V += [(x0 + W * v + .012 * math.sin(v * 9 + k * 5), y + e + sway, z0 + (z1 - z0) * k) for v, e in zip(u, d)]; T += [(v, k) for v in u]
    return mesh(name, V, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)], mat, True, T, index)
wood = solid('木轴', ((.3, '#2a1a10'), (.7, '#5a3a22')), .42, 5, (.15, 1, 1))
for i, c in enumerate(P['cloths']):
    z = c['z']; tone = ['#c4c0b5', '#e4e1d8', '#b3aea2', '#d9d5ca', '#ebe8df', '#bab5a9', '#e3dfd5', '#c9c5b9', '#e0dcd2', '#b0ab9f', '#ddd9ce', '#bfbbaf'][i]
    cloth(c['name'], c['x'], c['w'], z, BOX[2] - 60, c['y'], linen(f'布{i}', None if bare else OUT / f'ink_{shape}_{i}.png', tone=tone), 20 + i, 10 + i)
    x, y, h = at(c['x'], c['y'], z); W = (c['w'] + 5) * z / U
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.042, depth=W, location=(x, y, h), rotation=(0, math.pi / 2, 0)); o = bpy.context.object; o.data.materials.append(wood); o.pass_index = 10 + i; bpy.ops.object.shade_smooth()
if one: P['left'], P['right'] = -900, 1140
# 后面还有一层更大的布，写着更大的字，从前面这层透过来
span = P['right'] - P['left']; ghosts = [(.10, .28, 2.35, '有', 1.18), (.31, .30, 2.6, '數', .34), (.50, .22, 2.3, '其', 1.42), (.68, .30, 2.45, '獸', .42), (.89, .26, 2.55, '其', 1.02)]
for i, (cx, wide, z, ch, hi) in enumerate([] if one else ghosts):
    X, w = P['left'] + span * cx, span * wide; cloth(f'远{i}', X, w, z, BOX[2] - 60, HY + P['K'] / z * (1.02, .74, 1.05, .86, 1.0)[i], linen(f'远布{i}', None, .22, .6), 60 + i, 0, 1.4)
    s = at(X + w / 2, 0, z)[0] - at(X - w / 2, 0, z)[0]; s *= .86; x, y, h = at(X, HY * hi - (40 if shape == 'wide' else 0), z); m = Mat(f'影{i}'); t = m.new('TexImage'); t.image = bpy.data.images.load(str(OUT / f'ghost_{ch}.png')); t.image.colorspace_settings.name = 'Non-Color'; inv = m.new('Math', operation='SUBTRACT'); inv.inputs[0].default_value = 1; m.link(t.outputs[0], inv.inputs[1]); a, b = m.new('BsdfTransparent'), m.new('BsdfDiffuse'); b.inputs[0].default_value = lin('#1a1713'); q = m.new('MixShader'); m.link(inv.outputs[0], q.inputs[0]); m.link(a.outputs[0], q.inputs[1]); m.link(b.outputs[0], q.inputs[2]); m.link(q.outputs[0], m.out.inputs[0])
    if not bare or True: mesh(f'字影{i}', [(x - s / 2, y - .35, h - s / 2), (x + s / 2, y - .35, h - s / 2), (x + s / 2, y - .35, h + s / 2), (x - s / 2, y - .35, h + s / 2)], [(0, 1, 2, 3)], m.m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])

# ---------- 厅：石地；两边的木柱和卷轴架在 timber.py ----------
m = Mat('石地'); b = m.new('BsdfPrincipled'); g = m.new('NewGeometry'); br = m.new('TexBrick', offset=.5); br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = 2.7; br.inputs['Row Height'].default_value = 2.7; br.inputs['Mortar Size'].default_value = .012; br.inputs['Color1'].default_value = lin('#55524c'); br.inputs['Color2'].default_value = lin('#494640'); br.inputs['Mortar'].default_value = lin('#1c1b19'); m.link(g.outputs['Position'], br.inputs['Vector'])
t = m.tex(.9, 9, .65); m.link(m.mul(br.outputs['Color'], m.ramp(t, (.3, '#8f8b84'), (.7, '#ffffff'))), b.inputs['Base Color']); r = m.new('MapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = .3, .75, .14, .36; m.link(t, r.inputs[0]); m.link(r.outputs[0], b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .75; m.bump(m.tex(5, 4), .006, b); m.link(b.outputs[0], m.out.inputs[0])
if not one: mesh('地', [(-60, 1, FLOOR), (60, 1, FLOOR), (60, 75, FLOOR), (-60, 75, FLOOR)], [(0, 1, 2, 3)], m.m)
TOPZ = 26; dark = solid('远墙', ((.3, '#101214'), (.7, '#24282b')), .38, 2.2, (1, 1, .12), .006)
SLAB = (('方', .055), ('缝', .025), ('板', .44), ('缝', .02), ('束', .40), ('缝', .02), ('方', .04))                       # 先一块宽板：右边那根，徽记和“岁家”写在板上
REED = (('方', .085), ('缝', .05), ('方', .075), ('缝', .02), ('束', .34), ('缝', .02), ('板', .41))                       # 先方棱和圆棱：左边那根，朝着布的一面层次多
if not one:
    J = Joinery(Mat, lin, COL, at, U, FLOOR, TOPZ)
    if shape == 'wide':
        J.pillar(P['left'] - 26, .92, 120, .45, -1, REED); J.pillar(-74, .80, 260, .8, -1, REED)
        J.pillar(P['right'] + 14, 1.0, 20, .25, 1, (('方', .34), ('缝', .12), ('束', .54))); J.shelves(1262, 1372, 1.06, post=15); J.pillar(1366, .90, 150, .35, 1, SLAB); J.shelves(1500, 1640, 1.0, post=20); J.pillar(1640, .8, 120, .8, 1, REED)
    else:
        J.pillar(P['left'] - 10, .92, 60, .4, -1, REED); J.shelves(-140, -36, 1.05); J.pillar(-130, .85, 90, 2, -1, REED)
        J.pillar(P['right'] + 8, 1.0, 10, .2, 1, (('方', .45), ('缝', .15), ('方', .40))); J.shelves(772, 806, 1.06); J.pillar(804, .92, 60, .3, 1, REED); J.shelves(866, 950, 1.0); J.pillar(948, .85, 90, 2, 1, REED)
if not one: block('远墙', -40, 40, D * 3.6, D * 3.6 + .5, FLOOR, 30, dark, 0)

# ---------- 光 ----------
def area(name, loc, look, sx, sy, power, colour):
    l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = power; l.color = colour; o = bpy.data.objects.new(name, l); o.location = loc; from mathutils import Vector; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; COL.objects.link(o); return o
warm, cool = (1, .94, .85), (.84, .92, 1); width = span / U
if one: area('布后', (0, D * 1.6, 2), (0, D, -2), 9, 14, 900, warm); area('前左', (-7, 2, 6), (0, D, -3), 5, 9, 2100, warm); area('前右', (6, 4, -3), (0, D, -3), 3, 6, 300, cool)
elif lit:
    area('布后', (0, D * 3.1, 7), (0, D * 1.3, 1.5), width * .72, 13, 13500, warm)                       # 从布后面透过来，中间最亮
    area('布后近', (width * .02, D * 1.95, 12), (0, D * 1.35, -2), width * .5, 3, 6500, (1, .90, .74))        # 顶上一道缝漏下来，贴着布背往下扫
    area('厅里', (-9, 2, 11), (2, D * 1.2, 0), 9, 6, 2100, cool)                                          # 前面一点冷光，把褶子和柱子的边照出来
else:
    area('布后', (0, D * 3.1, 9), (0, D * 1.3, 2), width * .8, 9, 560, warm); area('厅里', (-9, 2, 11), (2, D * 1.2, 0), 9, 6, 330, cool)
if not one:
    # 只照木作的三盏：正面偏里斜着扫过去的冷光，木纹、棱角才看得见；布和地一点不受影响
    k, chill, amber = 1 if lit else .30, (.90, .95, 1), (1, .86, .66)
    for name, loc, look, sx, sy, power, colour in (('柱左', (3.4, 5.5, 4.5), (-width / 2 - 1, D, -.5), 1.6, 11, 460, chill), ('柱右', (-3.4, 5.5, 4.5), (width / 2 + 1.4, D, -.5), 1.6, 11, 460, chill), ('脚', (0, 5, -1.2), (0, D, FLOOR), 16, .8, 170, amber)):
        area(name, loc, look, sx, sy, power * k, colour).light_linking.receiver_collection = J.group
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.010, .011, .012, 1)

# ---------- 镜头 ----------
x0, x1, y0, y1 = BOX; W, H = x1 - x0, y1 - y0; cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * F / W; cam.shift_x = ((x0 + x1) / 2 - CX) / W; cam.shift_y = -((y0 + y1) / 2 - HY) / W; o = bpy.data.objects.new('c', cam); o.rotation_euler = (math.pi / 2, 0, 0); COL.objects.link(o); S.camera = o
r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = round(W * zoom), round(H * zoom); r.resolution_percentage = 100; y = S.cycles; y.samples = samples; y.use_denoising = True; y.max_bounces = 9; y.diffuse_bounces = 5; y.glossy_bounces = 3; y.transmission_bounces = 6; y.transparent_max_bounces = 14; y.sample_clamp_indirect = 5; y.caustics_reflective = False
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; y.device = 'GPU'
except Exception as e: print('用处理器', e)
if crop: r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (crop[0] - x0) / W, (crop[2] - x0) / W, 1 - (crop[3] - y0) / H, 1 - (crop[1] - y0) / H
S.view_settings.view_transform = 'Standard'; vl = bpy.context.view_layer; vl.use_pass_object_index = True; vl.use_pass_position = True
name = 'strip' if one else f'hall_{shape}_{"lit" if lit else "dim"}{"_bare" if bare else ""}{f"_crop{crop[0]:.0f}" if crop else ""}'; ims = r.image_settings
if hasattr(ims, 'media_type'): ims.media_type = 'MULTI_LAYER_IMAGE'
ims.file_format = 'OPEN_EXR_MULTILAYER'; ims.color_depth = '32'; ims.exr_codec = 'ZIP'; r.filepath = str(OUT / f'{name}.exr'); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
f = oiio.ImageInput.open(str(OUT / f'{name}.exr')); keep = {}; k = 0
while f.seek_subimage(k, 0):
    sp = f.spec(); a = f.read_image(k, 0, 0, sp.nchannels, 'float')
    for i, c in enumerate(sp.channelnames):
        q = c.split('.')
        if q[-2] in ('Combined', 'Object Index'): keep.setdefault(q[-2], {})[q[-1]] = a[..., i]
    k += 1
f.close(); q = keep['Combined']; np.savez(OUT / f'{name}.npz', rgb=np.stack([q['R'], q['G'], q['B']], -1).astype(np.float32), index=np.round(next(iter(keep['Object Index'].values()))).astype(np.uint8)); (OUT / f'{name}.exr').unlink(); print('出图', name, r.resolution_x, r.resolution_y)
