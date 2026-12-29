"""新汐斯塔的风情街：搭场景、打光、定镜头。照 g13（第一印象）摆：左边餐吧，喷泉，斜着跨过水的木栈道，池里的白石头，远处火山形的楼群；天边是真的火山（先导 PV 1:40）。
用法：render.sh 输出.png day|dusk|mask [--view wide|tall] [--over 四周多渲一圈，网页用的底图都要] [--w 1440，设计稿有多宽就按多宽算] [--spp 64] [--crop x0,y0,x1,y1] [--signs seats.json] [--lit 名字,名字|all|none]
天和云不在这里渲（底是透明的），见 sky.mjs；喷泉的水柱也不在这里，见 comp.py。"""
import bpy, sys, math, random, pathlib, json
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(HERE)]
A = sys.argv[sys.argv.index('--') + 1:]; OUT, DUSK, MASK = pathlib.Path(A[0]).resolve(), A[1] == 'dusk', A[1] == 'mask'; opt = lambda k, d: A[A.index(k) + 1] if k in A else d
import kit, views
VIEW = views.VIEWS[opt('--view', 'wide')]; OVER = '--over' in A; F_, H_, HY, CX_ = VIEW['f'], VIEW['height'], VIEW['horizon'], VIEW['cx']; X0, Y0, FW, FH = VIEW['over'] if OVER else (0, 0, *VIEW['size'])
kit.HAZE.update(dict(colour='#c98fc0', near=80., far=760., power=.62) if DUSK else dict(colour='#a9cdf0', near=80., far=640., power=.92))
from kit import G, N, rr, smooth, grow, along, paint, plain, glow, chrome, stucco, tile, wood, glass, pane, water, poolfloor, leaf, stripes, lin
import parts as T
W, SPP = int(opt('--w', VIEW['size'][0])), int(opt('--spp', 64)); K_ = W / VIEW['size'][0]; TMP = ROOT / 'out/orgs/volcano/street'
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = SPP; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .012; s.cycles.use_denoising = True; s.cycles.max_bounces = 8; s.cycles.transparent_max_bounces = 12; s.cycles.sample_clamp_indirect = 5; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
s.cycles.device = 'GPU'; s.render.film_transparent = True; s.render.resolution_x, s.render.resolution_y = round(FW * K_), round(FH * K_); s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .0 if not DUSK else .1
if '--crop' in A: b = [float(v) for v in opt('--crop', '').split(',')]; s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = b[0], b[2], 1 - b[3], 1 - b[1]
E_ = lambda day, dusk: dusk if DUSK else day

# ── 料子 ──
MAT = dict(
    red=paint('红漆', '#c8372b', .34), red2=paint('红漆暗', '#a32a26', .4), coral=paint('珊瑚', '#df6a4e', .5), pink=paint('粉', '#ea9fb0', .5), mint=paint('薄荷', '#8fd0b8', .5), aqua=paint('水蓝', '#4bb7b4', .42), cream=paint('奶白', '#f3e6d0', .5), yellow=paint('黄', '#e8b04a', .5), orange=paint('橙', '#e58242', .5), green=paint('墨绿', '#2c7058', .40), greend=paint('墨绿暗', '#1f5344', .45), white=paint('白', '#f6f1e8', .5, wear=.1), sand=paint('沙', '#e3c79c', .55), black=paint('黑', '#26222a', .32, wear=.1),
    chrome=chrome(), dark=plain('暗铁', '#26262b', .45, .4), metal=plain('白铁', '#b9bdbd', .42, .5, .2), roof=stucco('屋面', ('#a99c92', '#c0b3a7', '#d3c8bc'), .4), sill=stucco('线脚', ('#c9bcae', '#ddd2c4', '#ece3d6'), .4),
    kerb=stucco('池沿', ('#cfc4ba', '#e9e0d6', '#f7f1e8'), .55), plaza=kit.flags('广场'), deck=tile('红砖地', '#c97b63', '#d99a7c', .8, .02, .5, .22, grout='#9d6a58'), rock=stucco('白石', ('#b7b0a8', '#ddd6cc', '#f4efe6'), .7), poolwall=kit.lit(tile, E_(0, .55), '#4fd6cf')('池壁', '#5cc6c4', '#48b4b4', .3, .02, .2, .15, grout='#a7e2dc'),
    floorp=poolfloor('池底', '#37b7b2', '#29a5a6', '#9ee6dd', lit=E_(0, .85)), water=water('水', '#a5eae4', '#1fa3a0'),
    plank=wood('栈道板', ('#5e3b2b', '#96684a', '#c09670', '#33201a')), beam=wood('梁', ('#4d3024', '#6d4736', '#8a604a', '#2a1a15')), post=wood('栏杆', ('#7a5140', '#a07356', '#c49a78', '#4a2f24')),
    trunk=stucco('树干', ('#6d5747', '#93795f', '#b59a7c'), .5), frond=leaf('叶', '#2d5a2a', '#4d8434', '#86ab44'), frond2=leaf('叶2', '#3c6a30', '#6a963a', '#a5b84e'), frondd=leaf('枯叶', '#7a5a34', '#a37d48', '#c4a165', .7), cactus=paint('仙人掌', '#4c8a4c', .6, .3, .5, .3, '#9cc07a'), bush=leaf('灌木', '#2a5530', '#437a3a', '#7ba04a'), flower=leaf('三角梅', '#c22a72', '#e84a92', '#ff86b4', .7), agave=leaf('龙舌兰', '#5b8f7c', '#86b59a', '#bfd6b4'),
    ured=plain('红布', '#d2382f', .85), ucream=plain('米布', '#f6ead4', .85), uteal=plain('青布', '#2fa39c', .85), uyel=plain('黄布', '#efb53f', .85), upink=plain('粉布', '#ef94a6', .85), terra=stucco('陶盆', ('#a8573a', '#c26a48', '#d58562'), .4),
    seat=plain('红皮', '#c02f2c', .28), counter=plain('台面', '#f0e7da', .16), gwall=paint('店里绿墙', '#1f8263', .6, wear=0), tilew=tile('白砖', '#f2ebdf', '#e8dfd0', .3, .015, .16, .08, grout='#c5b9a8'), tilered=tile('红砖脚', '#bb2f2a', '#a5241f', .3, .015, .14, .14, grout='#e6cfc0'), check=tile('黑白格', '#f1e8da', '#262227', .62, .008, .12, .06, True), checkr=tile('红白格', '#f3e7d8', '#c23a30', .5, .008, .2, .06, True), ceil=plain('顶棚', '#e8dccb', .8),
    glass=glass('玻璃'), glassb=glass('蓝玻璃', '#a9dbe0', .80), panew=pane('店窗', E_(0, 2.6)), panec=pane('楼窗', E_(0, 1.1)), tglass=pane('塔玻璃', E_(0, .55), ('#7fd8d8', '#d7fff4'), ('#4f7f9e', '#86b3c9')), tglass2=pane('塔玻璃2', E_(0, .4), ('#63bfd0', '#c5f5f0'), ('#39617f', '#6b99b4')), rib=stucco('塔肋', ('#b9c6d6', '#d3dce6', '#ebeff2'), .2),
    neonr=glow('霓虹红', '#ff4a35', E_(1.0, 14), E_(1.25, 3.2)), neonp=glow('霓虹粉', '#ff7fb0', E_(1.0, 12), E_(1.25, 3.0)), neony=glow('霓虹黄', '#ffc64d', E_(1.0, 12), E_(1.3, 3.0)), neont=glow('霓虹青', '#5ff0de', E_(.9, 12), E_(1.1, 2.7)), lamp=glow('灯', '#ffdca4', E_(3, 20), E_(1.6, 4)), lightbox=glow('灯箱', '#fff0d2', E_(2, 9), E_(1.2, 2.2)), menu=glow('菜单', '#ffe3bd', E_(2, 7), E_(1.1, 1.8)),
    bricka=stucco('砖粉', ('#b3757a', '#cf9296', '#dfaeac'), .4), brickb=stucco('砖紫', ('#837a90', '#9f96a9', '#b8afbd'), .4), brickc=stucco('砖赭', ('#a67c50', '#c69a69', '#d9b588'), .4), brickd=stucco('砖红', ('#8f4c40', '#b2665a', '#c98676'), .4), bricke=stucco('砖米', ('#cbb79a', '#e2d1b6', '#f0e4ce'), .4), concrete=stucco('清水', ('#9b948d', '#b7b0a7', '#ccc5bb'), .6), scaffold=paint('架子黄', '#e6a72e', .5), net=plain('围网', '#3f9d8c', .9),
    car=plain('车漆', '#c61f22', .10, 0, .03, 2., .8), tyre=plain('轮胎', '#17161a', .8), carglass=glass('车玻璃', '#9fc4c4', .7))
def picture(name, path, seen=1.0, cast=None, back=None):
    """贴一张图的发光牌面；图是透明底的"""
    n = N(name); i = n.new('ShaderNodeTexImage', extension='CLIP'); i.image = bpy.data.images.load(str(path)); uv = n.new('ShaderNodeUVMap'); n.set(i.inputs[0], uv.outputs[0]); e = n.new('ShaderNodeEmission'); n.set(e.inputs[0], i.outputs[0]); lp = n.new('ShaderNodeLightPath').outputs['Is Camera Ray']; n.set(e.inputs[1], n.add(n.mul(lp, seen), n.mul(n.sub(1, lp), cast or seen))); n.set(n.b.inputs['Base Color'], i.outputs[0]); n.b.inputs['Roughness'].default_value = .3; add = n.new('ShaderNodeAddShader'); n.t.links.new(e.outputs[0], add.inputs[0]); n.t.links.new(n.b.outputs[0], add.inputs[1]); t = n.new('ShaderNodeBsdfTransparent'); m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], i.outputs[1]); n.t.links.new(t.outputs[0], m.inputs[1]); n.t.links.new(add.outputs[0], m.inputs[2]); return n.fog(m.outputs[0])
def card(name, m, x, y, z, w, h):
    """正对镜头的一张贴图，(x,y,z) 是中心"""
    me = bpy.data.meshes.new(name); me.from_pydata([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name='UVMap'); [setattr(u.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; me.materials.append(m); o = bpy.data.objects.new(name, me); s.collection.objects.link(o); return o
FONTS = {'impact': '/System/Library/Fonts/Supplemental/Impact.ttf', 'futura': '/System/Library/Fonts/Supplemental/Futura.ttc', 'script': '/System/Library/Fonts/Supplemental/Brush Script.ttf', 'rock': '/System/Library/Fonts/Supplemental/Rockwell.ttc'}
def letters(text, x, y, z, h, face, side, font='impact', thick=.3, gap=1.1, grow_=0., turn=0., centre=True):
    """立体字：正面一种料子，厚度一种；(x,y,z) 是字脚中点。朝 -Y"""
    c = bpy.data.curves.new(text, 'FONT'); c.body = text; c.font = bpy.data.fonts.load(FONTS[font]); c.size = h / .72; c.extrude = thick / 2; c.bevel_depth = .015; c.space_character = gap; c.offset = grow_; c.align_x = 'CENTER' if centre else 'LEFT'; c.materials.append(MAT[side]); o = bpy.data.objects.new(text, c); s.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (PI / 2, 0, turn); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(MAT[side]); me.materials.append(MAT[face]); [setattr(q, 'material_index', 1 if q.normal.z > .9 else 0) for q in me.polygons]; q = bpy.data.objects.new(text + '字', me); q.matrix_world = o.matrix_world.copy(); s.collection.objects.link(q); bpy.data.objects.remove(o); return q
PI = math.pi; R = random.Random(7); SM = ('chrome', 'cactus', 'rock', 'trunk', 'white', 'frond', 'ucream', 'neon', 'u')

# ── 地和水 ──
MAIN = smooth([(-7.5, 29.5), (2, 27.8), (12.6, 28.4), (13.4, 36), (12.6, 45), (14.2, 53), (12.5, 60.5), (4.5, 62), (-1.5, 57), (-7, 49), (-10.2, 40)]); FOUNT = smooth([(-13.6, 60), (-7.2, 61.5), (-1.8, 70), (1.6, 79), (-3, 87), (-12, 89), (-20, 84), (-21.5, 73), (-18.5, 65)]); HIGH = smooth([(5.6, 66.5), (13, 65), (15.2, 70), (15, 79), (10, 83), (5.2, 80), (3.8, 73)])
FAR1, FAR2, FAR3 = smooth([(-1.6, 92), (3.6, 91), (4.6, 94.6), (.6, 97), (-2.2, 96)]), smooth([(22, 118), (34, 117), (37, 124), (28, 128), (20, 125)]), smooth([(-46, 122), (-34, 120), (-30, 127), (-42, 131)])
POOLS = [(MAIN, -1.15, 0.0), (FOUNT, -.35, .28), (HIGH, 1.15, 1.35), (FAR1, -.2, .3), (FAR2, .2, .6), (FAR3, .2, .6)]
def ground():
    g = G(); INFO = []
    for P, zw, zk in POOLS: INFO.append(T.pool(g, P, zw, zk))
    g.put(MAT, '池', smooth=('kerb', 'poolwall'))
    for i, q in enumerate(INFO):
        for k, z in (('water', q['zw']), ('floorp', q['lo'])):
            c = bpy.data.curves.new(k, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; sp = c.splines.new('POLY'); sp.points.add(len(q['P']) - 1); [setattr(a, 'co', (x, y, 0, 1)) for a, (x, y) in zip(sp.points, q['P'])]; sp.use_cyclic_u = True; o = bpy.data.objects.new(k, c); s.collection.objects.link(o); o.location.z = z; c.materials.append(MAT[k])
    c = bpy.data.curves.new('街面', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'
    for P in [[(-260, 6), (260, 6), (260, 250), (-260, 250)], *[grow(P, .5) for P, *_ in POOLS]]: sp = c.splines.new('POLY'); sp.points.add(len(P) - 1); [setattr(a, 'co', (x, y, 0, 1)) for a, (x, y) in zip(sp.points, P)]; sp.use_cyclic_u = True
    o = bpy.data.objects.new('街面', c); s.collection.objects.link(o); c.materials.append(MAT['plaza'])
    g = G(); g.box('roof', -900, 250, -.1, 900, 900, 0); g.put(MAT, '远地')
ground()

# ── 栈道、喷泉、石头 ──
g = G(); T.boardwalk(g, (-19.2, 29.2), (10.6, 86.5), 4.9, .42, 3)
FX, FY = -14.6, 75.5; g.lathe('kerb@.05', FX, FY, [(5.4, -.6), (5.4, .55), (5.1, .72), (4.7, .72), (4.6, .3), (.02, .3)], 56); g.lathe('kerb', FX, FY, [(1.5, .2), (1.4, 1.2), (2.3, 1.5), (2.4, 1.7), (.02, 1.62)], 40); g.lathe('chrome', FX, FY, [(.35, 1.6), (.22, 2.3), (.02, 2.3)], 16)
for i, (x, y, r, sd) in enumerate(((5.2, 46.5, 2.0, 3), (7.8, 44.0, .95, 5), (3.6, 43.6, 1.05, 8), (6.2, 41.6, .62, 11), (10.6, 53.5, 2.5, 21), (8.0, 56.8, 1.0, 14), (4.6, 40.4, .40, 17), (-17, 82, 1.7, 23), (-9.5, 84.5, 1.3, 29), (12.0, 57.8, .8, 31))): T.rock(g, x, y, (-1.15 if y < 62 else -.35) + r * .18, r, sd)
T.cactus(g, 15.8, 88.5, 0, 7.6, .62); T.cactus(g, 17.6, 90, 0, 4.2, .42); T.rail(g, [(-7.4, 90.2, 0), (4, 91.4, 0)], 1.0, 'white')
g.quad('fallw', (6.2, 65.4, 1.2), (12.4, 64.3, 1.2), (12.4, 63.3, -1.1), (6.2, 64.4, -1.1)) if 'fallw' in MAT else None
g.put(MAT, '水边', smooth=('rock', 'cactus', 'chrome', 'kerb'))
WATERLINE = None

# ── 左边：“纯白火山” ──
def bar():
    g = G(); x0, y0, x1, y1 = -46, 46, -15.4, 66; sh = rr(x0, y0, x1, y1, (0, 4.6, 0, 0), 12); fl = sh(-.1); g.add('check', [(x, y, .30) for x, y in fl], [tuple(range(len(fl)))]); g.skirt('tilered', sh, [(.22, 0), (.22, .95), (0, 1.0)], (False, False)); [g.skirt('chrome', sh, [(.27, z), (.27, z + .07)], (True, True)) for z in (.12, .44, .88)]
    T.windows(g, sh, 1.0, 3.75, 1.75, inset=.02, rails=(3.05,), only=lambda x, y: x > -30)
    for a, b in ((53.6, 55.2), (61.4, 66)): g.box('red@.04', x1 - .3, a, .95, x1 + .16, b, 3.8)
    g.box('chrome', x1 - .1, 56.6, .3, x1 + .10, 56.75, 3.5); g.box('chrome', x1 - .1, 59.4, .3, x1 + .10, 59.55, 3.5); g.box('chrome', x1 - .1, 58.03, .3, x1 + .12, 58.12, 3.4)
    g.quad('ceil', *[(x, y, 3.82) for x, y in ((x0, y0 + .2), (x1 - .2, y0 + .2), (x1 - .2, y1), (x0, y1))][::-1]); top = T.fascia(g, sh, 3.9, 1.9, (('chrome', .10, 0), ('red', .66, .06), ('neonr_', .0, 0), ('cream', .26, .18), ('red', .74, .34), ('chrome', .09, .28)))
    for z, o, k in ((4.32, 1.90, 'neony'), (5.22, 1.62, 'neonp')): T.tubeloop(g, k, sh(o), z, .045)
    pl = sh(1.3); g.add('roof', [(x, y, top - .06) for x, y in pl], [tuple(range(len(pl)))]); s2 = rr(x0, 50.5, -19.6, 63.5, (0, 3.2, 3.2, 0), 10); g.skirt('cream@.03', s2, [(0, top - .1), (0, top + .5)], (True, True)); g.skirt('panew', s2, [(-.15, top + .5), (-.15, top + 1.7)], (False, False)); [g.cbox('cream', x, y, top + .5, .12, .3, 1.2, a) for x, y, a in along(s2(-.05), .75)]; t2 = T.fascia(g, s2, top + 1.7, .9, (('red', .5, 0), ('chrome', .08, -.04), ('cream', .3, .16)))
    pl = s2(.7); g.add('roof', [(x, y, t2 - .05) for x, y in pl], [tuple(range(len(pl)))]); T.roofstuff(g, R, -34, 52, -22, 62, t2, 3); T.tubeloop(g, 'neont', s2(.93), top + 1.95, .04)
    # 店里：绿墙、灯箱菜单、吧台、转椅、卡座、吊灯、冲浪板（g9）
    g.box('gwall', x0, 64.2, .3, x1 - .2, 64.5, 3.9); g.box('gwall', -33.2, y0 + .4, .3, -33, 64.5, 3.9); g.box('tilew', -33, 64.05, 1.2, -18, 64.2, 2.2); cy = 55.2; g.box('seat@.03', -32, cy, .3, -20.5, cy + .1, 1.32); [g.box('chrome', -32, cy - .04, z, -20.46, cy + .02, z + .06) for z in (.42, .62, .82, 1.02, 1.2)]; g.box('counter@.03', -32.1, cy - .25, 1.34, -20.3, cy + .85, 1.42); g.box('chrome', -32.1, cy - .29, 1.31, -20.28, cy - .25, 1.44)
    for i in range(11): x = -31.2 + i * 1.0; g.lathe('chrome', x, cy - 1.05, [(.24, .3), (.22, .34), (.045, .38), (.045, .98), (.22, 1.0), (.23, 1.05)], 14); g.lathe('seat', x, cy - 1.05, [(.23, 1.05), (.24, 1.10), (.22, 1.16), (.02, 1.17)], 16)
    for i in range(4): x = -31.5 + i * 3.3; [g.box('seat@.05', x + a, 47.0, .3, x + a + .5, 48.8, 1.42) for a in (0, 2.0)]; g.box('counter@.02', x + .7, 47.1, 1.02, x + 1.8, 48.7, 1.08); g.lathe('chrome', x + 1.25, 47.9, [(.2, .3), (.05, .34), (.05, 1.02)], 10); g.lathe('red', x + 1.25, 48.45, [(.05, 1.08), (.05, 1.25), (.02, 1.32)], 8); g.cbox('white', x + 1.1, 48.45, 1.08, .12, .09, .14)
    for i in range(3): x = -30.6 + i * 3.7; g.box('red@.04', x - .1, 56.6, 2.62, x + 3.4, 57.0, 3.72); g.box('menu', x + .08, 56.57, 2.76, x + 3.22, 56.6, 3.58); [g.box('red2', x + .3, 56.55, 3.42 - q * .15, x + .3 + R.uniform(1.2, 2.6), 56.57, 3.46 - q * .15) for q in range(5)]
    for i in range(7): x = -31 + i * 2.0; g.tube('dark', [(x, 51.2, 3.8), (x, 51.2, 3.2)], .015, 5); g.lathe('chrome', x, 51.2, [(.36, 2.98), (.20, 3.16), (.05, 3.22)], 18); g.lathe('lamp', x, 51.2, [(.33, 2.98), (.20, 2.90), (.02, 2.87)], 16)
    for i in range(9): T.surfboard(g, -31.8 + i * .52, 63.6, .3, R.uniform(2.3, 2.9), 0, .10, R.choice(('white', 'uteal', 'orange', 'yellow', 'red', 'cream')), R.choice(('red', 'cream', 'aqua')))
    for i in range(12): g.lathe(R.choice(('green', 'red', 'orange', 'white', 'yellow')), -29.6 + i * .7, 64.0, [(.05, 2.25), (.05, 2.5), (.02, 2.56), (.02, 2.66)], 8)
    # 门口：雨棚、冲浪板架、游泳圈、花盆、桌椅
    T.awning(g, x1 + .2, 56.0, x1 + .2, 60.2, 3.75, 2.1); bx = -26.2
    for i, (k, k2) in enumerate((('aqua', 'cream'), ('orange', 'cream'), ('yellow', 'red'), ('cream', 'red'), ('green', 'yellow'), ('red', 'cream'), ('uteal', 'yellow'))): T.surfboard(g, bx + i * .60, 45.0 - .1 * (i % 2), 0, 2.5 + .28 * ((i * 5) % 3), .06, .13, k, k2, R.uniform(-.03, .03))
    g.tube('post', [(-26.6, 45.45, 1.35), (-21.9, 45.45, 1.35)], .05, 7); [g.tube('post', [(x, 45.45, 0), (x, 45.45, 1.4)], .05, 7) for x in (-26.6, -24.2, -21.9)]; T.ring(g, -21.0, 45.3, .62, .44, .14, tilt=.25); T.ring(g, -20.2, 44.7, .16, .46, .15, 'uyel', 'ucream')
    for x, y, k in ((-19.0, 44.4, 0), (-14.0, 52.0, 1), (-13.9, 61.0, 2)): T.planter(g, x, y, 0, .55, .7); T.agave(g, x, y, .7, .95, k) if k != 1 else T.bush(g, x, y, .6, .8, k)
    for x, y, ks in ((-22.4, 39.4, ('ured', 'ucream')), (-17.4, 40.6, ('ured', 'ucream')), (-20.6, 35.0, ('uteal', 'ucream'))): T.umbrella(g, x, y, 0, 1.05, ks); T.table(g, x, y, 0, 'red' if ks[0] == 'ured' else 'aqua', 3, x)
    g.d.pop('neonr_@.02', None); g.put(MAT, '餐吧', smooth=('chrome', 'neon', 'seat', 'lamp', 'aqua', 'orange', 'yellow', 'green', 'uteal', 'ucream'))
    return top, t2
BARTOP, BARTOP2 = bar()

# 店招：照活动大厅左下那块（logos.js 的 bar），做成立在屋顶上的灯牌
def barsign():
    x, y, z, h = -22.1, 48.6, 12.6, 8.4; k = h / 1000; O = [(317, 96), (350, 70), (400, 52), (450, 56), (480, 72), (890, 384), (935, 430), (952, 490), (935, 560), (894, 605), (495, 930), (440, 958), (380, 958), (335, 932), (313, 906), (84, 587), (55, 530), (55, 475), (84, 418)]; P = [(x + (a - 500) * k, z + (500 - b) * k) for a, b in O]; P = grow(P, .30)
    g = G(); n = len(P); area = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); P = P if area < 0 else P[::-1]; g.loft('red@.05', [[(a, y + .55, b) for a, b in P], [(a, y, b) for a, b in P]]); g.loft('cream', [[(a, y - .005, b) for a, b in grow(P, -.12)], [(a, y - .03, b) for a, b in grow(P, -.12)]])
    for a, b, _ in along(grow(P, -.06), .46): g.add('lamp', *ball(a, y - .06, b, .075))
    for e in (-1.5, 1.7): g.tube('dark', [(x + e, y + .8, BARTOP - .1), (x + e, y + .8, z + 2.5)], .11, 8); g.tube('dark', [(x + e, y + 3.2, BARTOP - .1), (x + e, y + .8, z)], .07, 6); g.cbox('dark', x + e, y + .8, BARTOP - .1, .6, .6, .12)
    for q in (9.0, 10.8, 12.8): g.tube('dark', [(x - 1.5, y + .8, q), (x + 1.7, y + .8, q)], .06, 6); 
    g.tube('dark', [(x - 1.5, y + .8, 7.2), (x + 1.7, y + .8, 9.0)], .045, 5); g.tube('dark', [(x + 1.7, y + .8, 7.2), (x - 1.5, y + .8, 9.0)], .045, 5)
    g.put(MAT, '店招', smooth=('lamp', 'dark')); card('店招面', picture('店招面', TMP / 'sign_bar.png', E_(.35, 1.0), E_(.3, 3)), x, y - .045, z, h, h)
def ball(x, y, z, r, n=8, m=6): V = [(x + r * math.sin(PI * i / m) * math.cos(2 * PI * j / n), y + r * math.sin(PI * i / m) * math.sin(2 * PI * j / n), z - r * math.cos(PI * i / m)) for i in range(m + 1) for j in range(n)]; return V, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]
barsign()

# ── 右边：冷饮店（墨绿、椭圆窗，g1 右边那间；甜筒照先导 0:49） ──
def ices():
    g = G(); x0, y0, x1, y1 = 16.6, 37.6, 40, 51; sh = rr(x0, y0, x1, y1, (2.2, 0, 0, 1.2), 10); g.skirt('greend@.03', sh, [(.18, 0), (.18, .75), (.05, .85)], (False, True)); g.skirt('green@.02', sh, [(0, .85), (0, 1.15)], (True, True)); g.skirt('glass', sh, [(-.12, 1.15), (-.12, 3.35)], (False, False)); g.skirt('green@.02', sh, [(0, 3.35), (0, 4.1)], (True, True)); g.add('checkr', [(x, y, .12) for x, y in sh(-.2)], [tuple(range(len(sh(-.2))))])
    P = sh(0)
    for i, (x, y, a) in enumerate(along(P, 2.35)): g.cbox('green@.05', x, y, 1.1, .62 if i % 2 else .42, .34, 2.4, a)
    for z in (1.15, 3.23): g.skirt('cream', sh, [(.05, z), (.05, z + .12)], (True, True))
    top = T.fascia(g, sh, 4.1, 1.7, (('orange', .16, 0), ('cream', .30, .08), ('coral', .26, .3), ('cream', .22, .5), ('greend', .5, .8)), 'cream'); T.tubeloop(g, 'neony', sh(1.72), 4.18, .04); pl = sh(.7); g.add('roof', [(x, y, top - .05) for x, y in pl], [tuple(range(len(pl)))])
    g.box('ceil', x0 + .4, y0 + .4, 4.0, x1, y1 - .2, 4.05); g.box('pink', x0 + .3, y1 - 1.0, .1, x1, y1 - .8, 4.0); g.box('pink', 24.6, y0 + .3, .1, 24.8, y1, 4.0); g.box('aqua@.04', 18.6, 45.4, .12, 24, 46.2, 1.3); g.box('counter@.02', 18.5, 45.3, 1.3, 24.1, 46.4, 1.38); [g.lathe('lamp', 18.6 + i * 1.8, 42.5, [(.26, 3.2), (.26, 3.4), (.05, 3.6)], 12) for i in range(4)]
    for i in range(14): g.lathe(R.choice(('upink', 'uyel', 'uteal', 'ucream', 'coral')), 18.7 + i * .38, 45.8, [(.09, 1.4), (.15, 1.5), (.12, 1.66), (.02, 1.75)], 9)
    # 屋顶的大甜筒
    cx, cy, cz = 19.6, 41.2, top; n = 28; g.lathe('dark', cx, cy, [(.5, cz - .1), (.5, cz + .1), (.18, cz + .2), (.18, cz + .8)], 14); g.lathe('cone', cx, cy, [(.12, cz + .6), (1.05, cz + 3.6), (1.16, cz + 3.6), (1.16, cz + 3.95), (1.0, cz + 3.95)], 26)
    rings = []
    for i in range(61): t = i / 60; tw = t * 4.6 * PI; rad = 1.22 * (1 - t) ** .72 * (1 + .10 * math.sin(t * 9 * PI)) + .02; rings.append([(cx + rad * (1 + .16 * math.cos(6 * (q - tw * .30))) * math.cos(q) + .12 * math.sin(t * 7), cy + rad * (1 + .16 * math.cos(6 * (q - tw * .30))) * math.sin(q), cz + 3.85 + 2.5 * t) for q in [2 * PI * j / 48 for j in range(48)]])
    g.loft('soft', rings)
    # 门口：浮标串、桌椅、阳伞、花盆
    for i in range(9): z = 3.6 - (i % 3) * .62; x = 17.3 + (i // 3) * .5; g.lathe(('uyel', 'ucream', 'coral', 'uteal')[i % 4], x, y0 - .22, [(.02, z - .3), (.10, z - .26), (.13, z - .05), (.10, z + .12), (.03, z + .18)], 10); g.tube('dark', [(x, y0 - .22, z + .18), (x, y0 - .22, 4.1)], .012, 4)
    for x, y, ks in ((14.9, 41.0, ('upink', 'ucream')), (15.0, 47.2, ('upink', 'ucream'))): T.umbrella(g, x, y, 0, .92, ks); T.table(g, x, y, 0, 'pink', 2, 1.2)
    for x, y, k in ((15.4, 37.2, 5), (15.7, 51.6, 6)): T.planter(g, x, y, 0, .5, .66); T.agave(g, x, y, .62, .85, k)
    g.put(MAT, '冷饮', smooth=('soft', 'cone', 'lamp', 'neon', 'dark', 'uteal', 'ucream', 'uyel', 'upink')); return top
def waffle():
    n = N('蛋筒'); x, y, z = n.split(n.pos); a = n.op('ARCTAN2', n.sub(y, 41.2), n.sub(x, 19.6)); u, v = n.mul(a, 2.2), n.mul(z, 1.5); q = lambda e: n.op('ABSOLUTE', n.sub(n.op('FRACT', n.mul(e, .9)), .5)); w = n.op('MINIMUM', q(n.add(u, v)), q(n.sub(u, v))); return n.done(n.ramp(w, (.0, '#8d4f22'), (.10, '#c98440'), (.4, '#e0a35c')), .7, n.bump(n.ramp(w, (0., 1.), (.12, 0.)), .05))
MAT['cone'] = waffle(); MAT['soft'] = plain('软冰', '#f6b3c4', .38, 0, .08)
ICETOP = ices()

# ── 右边第二间：两层的粉楼（g1 中间那排：粉墙、青檐） ──
def cafe():
    g = G(); x0, y0, x1, y1 = 17.6, 57.5, 40, 73; sh = rr(x0, y0, x1, y1, (3.0, 0, 0, 2.0), 10); g.skirt('pink@.03', sh, [(0, 0), (0, .8)], (True, True)); T.windows(g, sh, .8, 3.3, 1.7, 'aqua', 'glass', .06, .10); g.box('cream', x0 + 5, y0 + .3, 0, x0 + 5.2, y1, 4); g.box('coral', x0 + .4, y1 - 3, 0, x1, y1 - 2.8, 4); [g.lathe('lamp', x0 + 2.2, y0 + 2 + i * 2.2, [(.26, 2.7), (.18, 2.95), (.04, 3.0)], 12) for i in range(6)]
    a = T.fascia(g, sh, 3.4, 1.4, (('aqua', .30, 0), ('cream', .14, .1), ('pink', .4, 1.35)), 'cream'); g.skirt('pink@.03', sh, [(0, a), (0, a + .9)], (True, True)); g.skirt('panew', sh, [(-.2, a + .9), (-.2, a + 2.5)], (False, False)); [g.cbox('aqua' if i % 2 else 'pink', x, y, a + .9, .16 if i % 2 else .7, .3, 1.6, q) for i, (x, y, q) in enumerate(along(sh(-.06), 1.5))]; g.skirt('pink@.03', sh, [(0, a + 2.5), (0, a + 3.0)], (True, True)); top = T.fascia(g, sh, a + 3.0, 1.1, (('aqua', .34, 0), ('cream', .16, .12), ('aqua', .5, .9)), 'cream'); pl = sh(.1); g.add('roof', [(x, y, top - .3) for x, y in pl], [tuple(range(len(pl)))]); T.tubeloop(g, 'neont', sh(1.12), a + 3.17, .045); T.tubeloop(g, 'neonp', sh(1.42), 3.55, .04)
    for i in range(3): T.umbrella(g, x0 + 2.4 + i * 3.4, y0 + 4, top - .3, 1., ('uyel', 'ucream')); T.table(g, x0 + 2.4 + i * 3.4, y0 + 4, top - .3, 'yellow', 3, i)
    T.awning(g, x0 - .02, 64.6, x0 - .02, 60.0, 3.25, 1.6, ('uteal', 'ucream'))
    for y in (60.2, 64.4, 69.0): T.umbrella(g, 15.9, y, 0, .85, ('uyel', 'ucream')); T.table(g, 15.9, y, 0, 'yellow', 2, .5)
    g.put(MAT, '咖啡', smooth=('lamp', 'neon', 'uteal', 'ucream', 'uyel')); return top
CAFETOP = cafe()

# ── 工地：青枳的施工队 ──
def works():
    g = G(); x0, y0, x1, y1 = 26, 89, 45, 104; H = 4.0
    for f in range(4): z = f * H; [g.box('concrete@.03', x - .35, y - .35, z, x + .35, y + .35, z + H) for x in (x0 + .6, (x0 + x1) / 2, x1 - .6) for y in (y0 + .6, (y0 + y1) / 2, y1 - .6) if f < 3 or x > 30]; g.box('concrete@.04', x0 - .4, y0 - .4, z + H - .3, x1 + .4, y1 + .4, z + H) if f < 3 else None
    for f in range(3): z = f * H; [g.box('net', a, y0 - 1.55, z + .3, a + 2.9, y0 - 1.5, z + 3.8) for a in (x0 + 6.3, x0 + 12.5) if (f + int(a)) % 2]
    for i in range(8):
        x = x0 - .4 + i * 2.8; [g.tube('scaffold', [(x, y, 0), (x, y, 13.6)], .055, 5) for y in (y0 - .6, y0 - 1.6)]
        for f in range(7): z = f * 2.0 + .1; g.tube('scaffold', [(x, y0 - 1.6, z), (x + 2.8 if i < 7 else x, y0 - 1.6, z)], .04, 5); g.box('plank', x, y0 - 1.6, z - .06, min(x + 2.8, x0 + 19.2), y0 - .6, z) if i < 7 and f else None; g.tube('scaffold', [(x, y0 - 1.6, z), (x + 2.8, y0 - 1.6, z + 2.0)], .03, 5) if i < 7 and (i + f) % 3 == 0 and f < 6 else None
    [g.tube('dark', [(x + a, y + b, 12), (x + a + .05, y + b, 12.9 + ((i * 7) % 4) * .1)], .025, 4) for i, (x, y, a, b) in enumerate((x, y, a, b) for x in (35.5, 44.4) for y in (y0 + .6, 96) for a in (-.2, .2) for b in (-.2, .2))]
    mx, my, mh = 42.5, 97, 25.6; seg = lambda P, Q, r, k='scaffold': g.tube(k, [P, Q], r, 5)                # 塔吊
    for i in range(int(mh / 1.6)):
        z = i * 1.6; [seg((mx + a, my + b, z), (mx + a, my + b, z + 1.6), .09) for a in (-.7, .7) for b in (-.7, .7)]; seg((mx - .7, my - .7, z), (mx + .7, my - .7, z + 1.6), .05); seg((mx + .7, my - .7, z), (mx + .7, my + .7, z + 1.6), .05)
    jx = lambda t: mx - t; g.cbox('scaffold@.05', mx + 1.2, my, mh, 1.6, 1.5, 1.9)
    for i in range(11): t = i * 1.5; [seg((jx(t), my + b, mh), (jx(t + 1.5), my + b, mh), .07) for b in (-.55, .55)]; seg((jx(t), my, mh + 1.3), (jx(t + 1.5), my, mh + 1.3), .08); [seg((jx(t), my + b, mh), (jx(t + .75), my, mh + 1.3), .045) for b in (-.55, .55)]; [seg((jx(t + .75), my, mh + 1.3), (jx(t + 1.5), my + b, mh), .045) for b in (-.55, .55)]
    seg((mx, my, mh), (mx, my, mh + 5), .14); seg((mx, my, mh + 5), (jx(12), my, mh + 1.3), .05, 'dark'); seg((mx, my, mh + 5), (mx + 9, my, mh + .4), .05, 'dark'); g.box('scaffold', mx, my - .5, mh, mx + 9, my + .5, mh + .3); g.box('concrete@.05', mx + 6.6, my - .8, mh - 1.5, mx + 8.8, my + .8, mh + .3)
    g.put(MAT, '工地', smooth=('scaffold', 'dark'))
works()

# ── 池子对岸：黑平顶温泉旅馆、博物馆的圆顶、市政厅、红餐厅、一片小店 ──
def shore():
    g = G(); r = random.Random(12)
    # 旅馆（g12）：压得很低的黑平顶，长出檐，木格栅
    g.box('black@.05', 5.5, 95, 4.1, 23.5, 111, 4.75); g.box('beam', 6.5, 96, 3.7, 22.5, 110, 4.1); g.box('panew', 9, 98.4, .4, 21, 98.5, 3.7); [g.box('beam', 9 + i * .75, 98.0, .1, 9.16 + i * .75, 98.35, 3.8) for i in range(17)]; g.box('sill@.04', 7.6, 97, 0, 8.6, 109, 4.1); g.box('sill@.04', 21.4, 97, 0, 22.2, 109, 4.1); [g.box('dark', x, 95.6, 0, x + .3, 95.9, 4.1) for x in (6.4, 14.5, 22.3)]; g.box('black@.05', 12, 101, 4.75, 20, 109, 6.2)
    [T.lounger(g, x, 93.4, 0, 1.4) for x in (9.0, 10.6, 17.0, 18.6)]; [T.umbrella(g, x, 93.8, 0, .95, ('ucream', 'ucream')) for x in (9.8, 17.8)]
    # 博物馆：一层层收上去的圆台，像一座小火山
    mx, my = 5.4, 128; [g.lathe(k, mx, my, [(a, z), (b, z + h)], 48) for k, a, b, z, h in (('kerb', 13, 12.6, 0, 1.0), ('rib', 11.4, 9.8, 1., 2.9), ('panew', 9.2, 8.2, 3.9, 1.2), ('rib', 9.4, 7.0, 5.0, 2.4), ('panew', 6.4, 5.8, 7.4, .9), ('rib', 6.6, 4.4, 8.2, 2.0))]; g.lathe('rib', mx, my, [(4.4, 10.2), (4.6, 10.5), (3.6, 10.5), (3.2, 9.4), (.02, 9.4)], 48)
    for i in range(24): a = 2 * PI * i / 24; g.tube('rib', [(mx + q * math.cos(a), my + q * math.sin(a), z) for q, z in ((12.4, .8), (10.4, 3.9), (8.0, 7.2), (5.2, 10.2))], .16, 5)
    # 市政厅（g7 楼脚那圈白拱）
    g.box('rib@.1', -47, 146, 0, -10, 168, 9.6); g.box('panew', -45.5, 145.8, 1.5, -11.5, 145.95, 8.4)
    for i in range(12): x = -45.6 + i * 3.1; g.grid('rib', [[(x + e, 146 - q, z) for e in (-.45, .45)] for q, z in ((7.5, 0), (5.0, 3.2), (3.2, 6.4), (2.2, 9.4), (2.2, 10.6))]); g.grid('rib', [[(x - .45, 146 - q, z) for q in (o, o - .9)] for o, z in ((7.5, 0), (5.0, 3.2), (3.2, 6.4), (2.2, 9.4), (2.2, 10.6))]); g.grid('rib', [[(x + .45, 146 - q, z) for q in (o, o - .9)] for o, z in ((7.5, 0), (5.0, 3.2), (3.2, 6.4), (2.2, 9.4), (2.2, 10.6))])
    g.box('rib@.2', -49, 142.5, 9.6, -8, 169, 10.7); g.box('rib@.1', -40, 150, 10.7, -18, 166, 15); g.box('panew', -39, 149.8, 11.5, -19, 149.9, 14.2); g.box('rib@.2', -42, 147, 15, -16, 168, 16)
    # 红餐厅（g13 左边）
    x0, x1, y0, y1 = -18.6, -2.6, 98, 110; sh = rr(x0, y0, x1, y1, (0, 2., 0, 0)); g.skirt('red@.03', sh, [(0, 0), (0, 4.2)], (True, True)); [g.box('panew', x, y0 - .03, 1., x + 1.9, y0, 3.2) for x in (-17.4, -14.2, -11.0, -7.8)]; q = T.fascia(g, sh, 4.2, 1.2, (('cream', .2, 0), ('red', .8, .05), ('cream', .18, 0), ('red', .9, .3), ('cream', .2, .2)), 'red2'); g.add('roof', [(x, y, q) for x, y in sh(.8)], [tuple(range(len(sh(.8))))]); T.awning(g, -17, y0 - .05, -9, y0 - .05, 3.9, 2.0, ('uyel', 'ured')); T.tubeloop(g, 'neony', sh(1.24), 4.9, .05); T.tubeloop(g, 'neony', sh(.94), 5.8, .05); g.box('cream@.1', -16.4, 100.6, q, -4.8, 101.2, q + 4.5); g.box('red@.1', -16.9, 101, q, -4.3, 101.8, q + 5.0); DIN = q
    # 一片小店：近的两排单独摆，后面成片
    ROW = [(-41, 116, 12, 9, 7.5, 'mint', 'cream', 2, True), (-26.5, 106, 9, 8, 6.6, 'yellow', 'cream', 2, True), (-23.6, 97, 6.4, 6, 3.9, 'mint', 'coral', 1, True), (-34.5, 101, 8, 8, 5.4, 'aqua', 'cream', 1, True), (24.5, 113, 8, 8, 6.8, 'mint', 'cream', 2, False), (15.5, 119, 13, 9, 9.4, 'coral', 'cream', 2, True), (31.5, 137, 15, 9, 10.5, 'cream', 'orange', 3, False), (12, 137, 11, 10, 12, 'pink', 'cream', 3, True), (-7, 146, 10, 9, 13.5, 'orange', 'cream', 3, False), (-61, 126, 16, 12, 9, 'coral', 'cream', 2, True), (46, 128, 15, 12, 9, 'aqua', 'cream', 2, True), (-24, 128, 12, 9, 8.2, 'pink', 'aqua', 2, True), (-39, 134, 11, 8, 8.8, 'sand', 'cream', 2, False), (-54, 144, 13, 9, 11, 'aqua', 'cream', 3, True)]
    for i, (x, y, w, d, h, a, b, f, ter) in enumerate(ROW): T.shop(g, r, x, y, w, d, h, a, b, f, r.choice((1.2, 2.4, .6)), None, ter, r.choice((None, ('ured', 'ucream'), ('uyel', 'ucream'))))
    g.put(MAT, '对岸', smooth=('ucream', 'ured')); letters('DINER', -10.6, 100.35, DIN + .35, 3.7, 'neonr' if DUSK else 'red', 'cream', 'impact', .5, 1.12)
    [T.palm(h := G(), x, y, 0, H, sd, ln, 1.05) or h.put(MAT, f'棕榈{sd}', smooth=('trunk', 'frond')) for x, y, H, sd, ln in PALMS]
PALMS = [(-1.8, 96.4, 8.6, 1, (.01, 0)), (5.0, 96, 7.4, 2, (.04, 0)), (-19.6, 95.5, 9.6, 3, (-.05, 0)), (-37.5, 103, 11, 4, (.03, 0)), (30, 83, 12, 5, (-.03, 0)), (19.8, 84, 7.4, 6, (-.10, 0)), (-29, 92, 9.4, 7, (-.04, 0)), (21.6, 33.4, 12.6, 8, (-.08, 0)), (-28.2, 70.5, 13.0, 9, (.10, 0)), (37, 114, 12, 10, (.02, 0)), (-9.5, 131, 11, 11, (0, 0)), (-31, 119, 10, 12, (0, 0)), (40, 84, 14, 13, (-.05, 0)), (-52, 116, 12, 14, (.05, 0))]
shore()

# ── 新街和市中心的“火山”楼群 ──
def city():
    r = random.Random(5); g = G(); K = ('bricka', 'brickb', 'brickc', 'brickd', 'bricke')
    for row, (y, h0, h1) in enumerate(((176, 11, 17), (196, 13, 21), (220, 14, 24), (250, 16, 27), (286, 18, 30))):
        x = -y * .66
        while x < y * .66: w = r.uniform(11, 20); T.block(g, r, x + w / 2, y + r.uniform(-3, 3), w, 13, r.uniform(h0, h1) * (.62 if 6 < x + w / 2 < 62 else 1), r.choice(K)); x += w + r.choice((.3, .3, .3, 5.))
    g.put(MAT, '新街'); g = G(); cx, cy = -22, 480; n = 13
    for i in range(n):
        th = 2 * PI * i / n + r.uniform(-.06, .06); front = math.sin(th) < -.35; H = r.uniform(50, 66) if front else r.uniform(80, 116); T.tower(g, r, cx, cy, th, 46, H, r.uniform(12.5, 16), 11)
    g.put(MAT, '楼群')
city()

# ── 天边的火山：山脊一道道下来，顶上一圈白灰 ──
def mountain():
    from mathutils import noise as nz
    cx, cy, H, B = 660, 3700, 372, 1420; n, m = 260, 70; P = []
    for i in range(m + 1):
        t = i / m; row = []
        for j in range(n + 1):
            a = 2 * PI * j / n; rad = 150 + (B - 150) * t ** 1.18; z = H * (1 - t) ** 1.75 + 10 * (1 - t); q = nz.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, t * 1.5))) + .6 * nz.noise(Vector((math.cos(a) * 13, math.sin(a) * 13, t * 3))) + .3 * nz.noise(Vector((math.cos(a) * 31, math.sin(a) * 31, t * 7))); z += q * 95 * math.sin(PI * min(1, t * 1.05)) ** .8 * (1 - t * .55); z = z if i else H + 14 * nz.noise(Vector((a * 2, 0, 0))); row.append((cx + rad * math.cos(a) * 1.12, cy + rad * math.sin(a), max(z, -2)))
        P.append(row)
    P.insert(0, [(cx + 90 * math.cos(2 * PI * j / n), cy + 90 * math.sin(2 * PI * j / n), H - 70) for j in range(n + 1)]); g = G(); g.grid('mount', P[::-1]); k = N('山'); x, y, z = k.split(k.pos); f = k.noise(60, 6, .65); c = k.ramp(k.add(k.op('DIVIDE', z, H), k.mul(k.sub(f, .5), .55)), (.10, '#4d5170' if not DUSK else '#4a3352'), (.62, '#6f6e88' if not DUSK else '#6d4a6c'), (.98, '#d9d3da')); MAT['mount'] = k.done(c, .95, k.bump(f, 8), 0, 0, k.add(.40 if not DUSK else .26, k.mul(k.op('MAXIMUM', k.sub(1, k.op('DIVIDE', z, H)), 0), .34 if not DUSK else .52)))
    [o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)) for o in g.put(MAT, '火山')]
    g = G(); g.box('sea', -9000, 900, -3, 9000, 9000, -2.5); k = N('海'); b = k.bump(k.noise(30, 4, .6, None, (.35, 1, 1)), 1.2); MAT['sea'] = k.done('#2b8fa8' if not DUSK else '#7a4a86', .22, b, 0, .6, .38); g.put(MAT, '海')
mountain()

# ── 前景 ──
def front():
    g = G(); g.box('kerb@.08', -19.5, 25.5, 0, -6.2, 27.3, .46); g.box('kerb@.05', -19.7, 25.3, .46, -6.0, 27.5, .58); r = random.Random(2)
    for i in range(9): x = -18.6 + i * 1.42; (T.agave(g, x, 26.4 + r.uniform(-.3, .3), .60, r.uniform(.8, 1.1), 60 + i) if i % 3 == 1 else T.bush(g, x, 26.4 + r.uniform(-.3, .3), .62, r.uniform(.6, .9), 40 + i, 'flower' if i % 3 == 0 else 'bush')); T.bush(g, x + .6, 26.4 + r.uniform(-.5, .5), .60, .5, 80 + i)
    for x, y, h_, sd in ((19.5, 11, 11, 31), (26, 12, 13, 32), (9, 4, 11, 33)): q = G(); T.palm(q, x, y, 0, h_, sd, (-.05, .05), 1.25); q.put(MAT, '画外的棕榈')
    T.car(g, 14.3, 26.9, 2.75)
    T.lounger(g, 17.6, 33.6, 0, 1.75, 'white', 'uyel'); T.ring(g, 1.2, 36.2, -1.05, .55, .17); T.ring(g, 9.8, 34.6, -1.05, .50, .16, 'uyel', 'ucream'); T.ring(g, -4.4, 80.4, -.25, .6, .18, 'coral', 'ucream'); g.put(MAT, '前景', smooth=('ured', 'ucream', 'uyel', 'coral', 'white'))
front()

# ── 路牌：一人一块，正对镜头 ──
def hexa(cx, cz, r): return [(cx + r * math.sin(PI * i / 3), cz + r * math.cos(PI * i / 3)) for i in range(6)]
def signs(F, lit):
    S = json.load(open(F)); f = F_; GR = {'house': 'black', 'city': 'cream', 'volcano': 'red', 'street': 'yellow'}; NE = {'house': 'neont', 'city': 'neont', 'volcano': 'neonr', 'street': 'neony'}
    for name, q in S.items():
        (px, py), r, w, y, base = q['at'], q['r'], q['w'], q['y'], q['base']; k = y / f; X = lambda a: (a - CX_) * k; Z = lambda b: H_ - (b - HY) * k; on = lit == 'all' or name in lit; g = G(); face = GR[q['group']]; cx, cz = X(px), Z(py); ne = NE[q['group']] if on or not DUSK else 'neonoff'
        def slab(m, P, y0, y1): g.loft(m, [[(a, y1, b) for a, b in P], [(a, y0, b) for a, b in P]])
        slab(face + '@%.3f' % (1.2 * k), hexa(cx, cz, (r + 5) * k), y - 2 * k, y + 5 * k); slab('dark', hexa(cx, cz, (r - 1.5) * k), y - 2.6 * k, y - 1.9 * k); H = hexa(cx, cz, (r + 1.8) * k); g.tube(ne, [(a, y - 3.6 * k, b) for a, b in H + H[:2]], 1.15 * k, 6)
        top, bot = py + r + 4, py + r + 4 + q['h']; pl = rr(X(px - w / 2), Z(bot), X(px + w / 2), Z(top), 5 * k, 4); slab(face + '@%.3f' % (1.0 * k), pl(2.2 * k), y - 1.4 * k, y + 5 * k); slab('letterboard' if on or not DUSK else 'boardoff', pl(0), y - 2.2 * k, y - 1.3 * k)
        for e in ((-.30, .30) if q['legs'] == 2 else (0,)): g.tube('dark', [(X(px + e * w), y + 3 * k, base), (X(px + e * w), y + 3 * k, Z(py - r * .2))], 1.7 * k, 7); g.cbox('dark', X(px + e * w), y + 3 * k, base, 9 * k, 9 * k, 1.6 * k)
        g.put(MAT, '牌' + name, smooth=('neon', 'dark'))
        if DUSK and on: lamp = bpy.data.lights.new('牌灯', 'AREA'); lamp.energy = 30 * (y / 40) ** 2; lamp.color = {'neonr': (1, .35, .25), 'neony': (1, .75, .35), 'neont': (.5, 1, .92)}[NE[q['group']]]; lamp.size = 60 * k; o = bpy.data.objects.new('牌灯', lamp); o.location = (cx, y - 10 * k, cz); o.rotation_euler = (PI / 2, 0, 0); s.collection.objects.link(o)
MAT.update(letterboard=glow('字板', '#fff1d6', E_(1., 5), E_(.96, 1.15)), boardoff=plain('字板灭', '#6d5a68', .6), neonoff=plain('灯管灭', '#a58a95', .3))


def spots(F):
    """每块牌子的杆子踩在哪几个点：名字、数据、[(x, y)]、一个 1440 像素等于几米"""
    for name, q in json.load(open(F)).items(): k = q['y'] / F_; yield name, q, [((q['at'][0] + e * q['w'] - CX_) * k, q['y'] + 3 * k) for e in ((-.30, .30) if q['legs'] == 2 else (0,))], k
def standing(F):
    """立牌子之前查：脚下真的有东西托着吗"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for name, q, feet, _ in spots(F):
        for x, y in feet:
            hit, at, _n, _i, ob, _m = s.ray_cast(dg, Vector((x, y, q['base'] + 1.2)), Vector((0, 0, -1)))
            if not hit or abs(at.z - q['base']) > .12: print('面数 悬空', name, '该踩', q['base'], '实际', round(x, 1), round(at.z, 2) if hit else None, ob.name if hit else '')
def seen(F):
    """立好以后查：从镜头看过去，头像和名字有没有被别的东西挡住"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C = Vector((0, 0, H_))
    for name, q, _, k in spots(F):
        px, py = q['at']; r, w = q['r'], q['w']; who = set()
        for a, b in [(px + r * .9 * math.sin(i * PI / 3), py - r * .9 * math.cos(i * PI / 3)) for i in range(6)] + [(px - w * .48 + a, py + r + 6 + b * (q['h'] - 4)) for a in range(0, int(w * .96), 3) for b in (0, .25, .5, .75, 1)]:
            d = Vector(((a - CX_) * k, q['y'] - 4 * k, H_ - (b - HY) * k)) - C; hit, _a, _n, _i, ob, _m = s.ray_cast(dg, C, d.normalized(), distance=d.length - .05); who |= {ob.name} if hit else set()
        who.discard('店招面')                                       # 店招那张贴图四角是透明的，不算
        if who: print('面数 被挡', name, who)
if '--signs' in A: standing(opt('--signs', ''))
if '--signs' in A: signs(opt('--signs', ''), opt('--lit', 'all').split(',') if opt('--lit', 'all') not in ('all',) else 'all')
if '--signs' in A: seen(opt('--signs', ''))

# ── 光 ──
def light(kind, at, to, e, col, **k):
    l = bpy.data.lights.new('灯', kind); l.energy = e; l.color = col; [setattr(l, a, v) for a, v in k.items()]; o = bpy.data.objects.new('灯', l); o.location = at; o.rotation_euler = (Vector(at) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o); return o
SUN = Vector((.62, -.52, .60)) if not DUSK else Vector((.40, .90, .13))
light('SUN', SUN.normalized() * 200, (0, 0, 0), 5.2 if not DUSK else 2.4, (1, .93, .80) if not DUSK else (1, .52, .55), angle=math.radians(.6 if not DUSK else 5))
wd = bpy.data.worlds.new('天'); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']; co = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Generated'], sp.inputs[0]); rp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sp.outputs[2], rp.inputs[0]); stops = ((0., '#dbeefb'), (.10, '#a9d3f3'), (.35, '#4c93e0'), (1., '#1f57b8')) if not DUSK else ((0., '#ffb6b8'), (.08, '#f48fb4'), (.28, '#a45fb0'), (.62, '#4c3a8c'), (1., '#2a2566'))
e = rp.color_ramp.elements
while len(e) < len(stops): e.new(.5)
for q, (a, c) in zip(e, stops): q.position = a; q.color = (*lin(c), 1)
nn = nt.nodes.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 3.2; nn.inputs['Detail'].default_value = 6; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); nt.links.new(co.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], nn.inputs['Vector']); cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = .52, .66; nt.links.new(nn.outputs[0], cr.inputs[0]); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(cr.outputs[0], mx.inputs[0]); nt.links.new(rp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*lin('#ffffff' if not DUSK else '#ffc9d4'), 1); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .95 if not DUSK else .55
warm = (1, .70, .42)
for i in range(4): light('AREA', (-30 + i * 3.6, 52, 3.7), (-30 + i * 3.6, 52, 0), 160 if not DUSK else 420, warm, size=2.6, size_y=6, shape='RECTANGLE')
light('AREA', (-26, 60, 3.6), (-26, 63, 1), 120 if not DUSK else 300, warm, size=10, size_y=2, shape='RECTANGLE'); light('AREA', (20.6, 43, 3.9), (20.6, 43, 0), 120 if not DUSK else 420, warm, size=6, size_y=5, shape='RECTANGLE'); light('AREA', (20, 65, 3.3), (20, 65, 0), 110 if not DUSK else 420, warm, size=3, size_y=12, shape='RECTANGLE')

# ── 镜头 ──
cam = bpy.data.cameras.new('镜头'); co = bpy.data.objects.new('镜头', cam); s.collection.objects.link(co); s.camera = co; co.location = (0, 0, H_); co.rotation_euler = (PI / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.angle = 2 * math.atan(FW / 2 / F_); cam.shift_x = (X0 + FW / 2 - CX_) / FW; cam.shift_y = -(Y0 + FH / 2 - HY) / FW; cam.clip_end = 20000
if MASK:                                                                         # 说明图：红是水面，绿是会被风吹动的树叶，蓝是楼群亮着的玻璃；别的全黑，挡在前面的照样挡
    def flat(name, c): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); t.links.new(e.outputs[0], next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0]); return m
    KIND = {'water': flat('记水', (1, 0, 0)), 'frond': flat('记叶', (0, 1, 0)), 'frond2': flat('记叶2', (0, 1, 0)), 'frondd': flat('记叶3', (0, 1, 0))}; BACK = flat('记黑', (0, 0, 0)); clear = {MAT[k].name for k in ('glass', 'glassb', 'carglass')}
    for o in list(bpy.data.objects):
        if o.type in ('MESH', 'CURVE'):
            for sl in o.material_slots: key = next((k for k in KIND if sl.material and sl.material == MAT[k]), None); sl.material = KIND[key] if key else BACK
        elif o.type == 'LIGHT': bpy.data.objects.remove(o)
    nt.nodes['Background'].inputs[1].default_value = 0; s.cycles.max_bounces = 0; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Raw'
s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; s.render.filepath = str(OUT); print('面数', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')); bpy.ops.render.render(write_still=True); print('出图', OUT)
