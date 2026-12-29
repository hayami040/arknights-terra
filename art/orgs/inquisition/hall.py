"""灯塔内壁：浇筑混凝土的墙、三段楼梯、铁门、窄窗、铁柱、链子、九盏灯。照愚人号先导 PV 0:33 到 0:36.8。
每盏灯单独拍一张它照出来的光，再拍一张谁都没点的底（只有窄窗和塔顶漏下来的冷光）、一张只有火苗的、一张料子本来颜色的；网页按每盏灯当时的亮度加起来，所以灯能单独亮灭。
<Blender> -b --factory-startup --python art/orgs/inquisition/hall.py -- wide|tall 宽 输出文件夹 [只拍哪几张,…] [每点几次]"""
import bpy, sys, math, pathlib, random
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import kit; from kit import box, boxes, rod, ring, lathe, mat, worn, lantern, rapier; from place import plan  # noqa: E402,E702
a = sys.argv[sys.argv.index('--') + 1:]; NAME, W, OUT = a[0], int(a[1]), pathlib.Path(a[2]); ONLY = a[3].split(',') if len(a) > 3 and a[3] != 'all' else None; SPP = int(a[4]) if len(a) > 4 else 64
P = plan(NAME); H, S, SW, SH, X, Z, HW, HH, POST, GY, SL, tread = (P[k] for k in ('H', 'S', 'SW', 'SH', 'X', 'Z', 'HW', 'HH', 'POST', 'GY', 'slope', 'tread')); TEX = HERE.parents[2] / 'out/orgs/inquisition/tex'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; OUT.mkdir(parents=True, exist_ok=True); rnd = random.Random(11)

# ---------- 料子 ----------
iron = worn(mat('iron', (.03, .028, .034), .5, .6), 7, rusty=.35); edge = worn(mat('edge', (.1, .09, .1), .4, .85), 9, (.05, .046, .054), (.16, .145, .165), rusty=.25); rail = worn(mat('rail', (.1, .1, .11), .4, .5), 5, (.045, .043, .050), (.115, .108, .122), rusty=.45)
step_ = worn(mat('step', (.08, .08, .09), .7, .5), 6, (.040, .040, .046), (.120, .115, .125), rusty=.5); pipe = worn(mat('pipe', (.05, .05, .06), .5, .4), 6, (.045, .044, .050), (.13, .125, .135), rusty=.75); door = worn(mat('door', (.1, .1, .1), .5, .3), 2.2, (.060, .062, .068), (.125, .125, .135), (.14, .065, .035), .35, .012, .7)
steel = worn(mat('steel', (.5, .47, .53), .28, .45), 14, (.34, .32, .34), (.74, .71, .75), rusty=.35, bump=.12); grip = worn(mat('grip', (.1, .07, .06), .8), 30, (.05, .035, .030), (.14, .10, .08), rusty=.2, bump=.5)
wall = mat('wall', (.3, .3, .3), .8); t = wall.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .42
def img(name, data=True): n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX / name)); n.image.colorspace_settings.name = 'Non-Color'; n.interpolation = 'Cubic'; n.extension = 'EXTEND'; return n
c = img(f'{NAME}_色.png'); r = img(f'{NAME}_糙.png'); f = img(f'{NAME}_细.png'); u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .9; u.inputs['Distance'].default_value = .03; t.links.new(c.outputs[0], b.inputs['Base Color']); t.links.new(r.outputs[0], b.inputs['Roughness']); t.links.new(f.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])

# ---------- 墙：微微内凹，按高低图真的顶起来 ----------
R, Y0 = 26., 1.3; wy = lambda x: Y0 - (R - math.sqrt(R * R - x * x))
h = np.load(TEX / f'{NAME}_高.npy'); q = 2; h = h[:h.shape[0] // q * q, :h.shape[1] // q * q]; h = h.reshape(h.shape[0] // q, q, h.shape[1] // q, q).mean((1, 3)); n, m = h.shape
xs = (np.arange(m) + .5) / m * 2 * HW - HW; zs = HH - (np.arange(n) + .5) / n * 2 * HH; gx, gz = np.meshgrid(xs, zs); co = np.empty((n * m, 3), np.float32); co[:, 0] = gx.ravel(); co[:, 2] = gz.ravel(); co[:, 1] = (Y0 - (R - np.sqrt(R * R - gx * gx)) - h).ravel()
i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); quads = np.stack([i, i + m, i + m + 1, i + 1], 1).astype(np.int32)
me = bpy.data.meshes.new('wall'); me.vertices.add(n * m); me.vertices.foreach_set('co', co.ravel()); me.loops.add(quads.size); me.loops.foreach_set('vertex_index', quads.ravel()); me.polygons.add(len(quads)); me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(quads), 4, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(quads), bool))
uv = me.uv_layers.new(name='uv'); v = np.stack([(co[:, 0] + HW) / (2 * HW), (co[:, 2] + HH) / (2 * HH)], 1)[quads.ravel()]; uv.data.foreach_set('uv', v.astype(np.float32).ravel()); me.update(); me.materials.append(wall); WALL = bpy.data.objects.new('wall', me)          # 几百万个点，最后才挂进场景，不然每加一样东西都要把它重算一遍

# ---------- 门：退在墙里，铁皮包的，一圈铆钉，三只合页，一根长把手 ----------
x0, x1, z0, z1 = P['door']; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2; y = wy(mx) + .10
box((mx, y + .03, mz), (x1 - x0 + .02, .05, z1 - z0 + .02), door); F = .055
for q in (x0 + F / 2, x1 - F / 2): box((q, y - .02, mz), (F, .07, z1 - z0), iron, round_=.006)
box((mx, y - .02, z1 - F / 2), (x1 - x0, .07, F), iron, round_=.006)
for zz in (z0 + .22, mz + .10, z1 - .22): box((mx, y - .006, zz), (x1 - x0 - 2 * F, .022, .085), door, round_=.004); [kit.ball((x0 + F + .05 + k * (x1 - x0 - 2 * F - .10) / 6, y - .018, zz), .013, edge, 12) for k in range(7)]
for zz in (z0 + .34, z1 - .34): rod([(x0 + F, y - .045, zz - .07), (x0 + F, y - .045, zz + .07)], .018, edge)
rod([(x1 - F - .10, y - .02, mz - .13), (x1 - F - .10, y - .075, mz - .13), (x1 - F - .10, y - .075, mz + .13), (x1 - F - .10, y - .02, mz + .13)], .011, edge); box((x1 - F - .10, y - .006, mz - .22), (.07, .02, .10), edge, round_=.005)

# ---------- 窄窗：墙很厚，窗在最里面，外面是夜里的天 ----------
x0, x1, z0, z1 = P['slit']; mx = (x0 + x1) / 2; sky = mat('sky', (0, 0, 0), 1, 0, (.46, .66, .80), 0.); box((mx, wy(mx) + .50, (z0 + z1) / 2), (x1 - x0 + .06, .02, z1 - z0 + .06), sky)
t = sky.node_tree; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.2, 1, 7.5); ns = t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1; ns.inputs['Detail'].default_value = 8; ns.inputs['Roughness'].default_value = .58; rp = t.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position, e[0].color = .34, (.10, .17, .23, 1); e[1].position, e[1].color = .68, (.62, .84, .95, 1); t.links.new(tc.outputs['Object'], mp.inputs[0]); t.links.new(mp.outputs[0], ns.inputs['Vector']); t.links.new(ns.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], t.nodes['Principled BSDF'].inputs['Emission Color'])          # 窗外是夜里翻着的云
rod([(mx, wy(mx) + .34, z0), (mx, wy(mx) + .34, z1)], .012, iron); [rod([(x0, wy(mx) + .34, z0 + (z1 - z0) * k / 4), (x1, wy(mx) + .34, z0 + (z1 - z0) * k / 4)], .010, iron) for k in (1, 2, 3)]; box((mx, wy(mx) - .03, z0 - .035), (x1 - x0 + .16, .16, .06), step_, round_=.01)

# ---------- 贴墙的管子 ----------
for x, z0, z1 in P['pipes']:
    y = wy(x) - .10; rod([(x, y, z1), (x, y, z0), (x + .05, y, z0 - .10), (x + .26, y, z0 - .20), (x + .33, y + .02, z0 - .24), (x + .36, y + .14, z0 - .25)], .036, pipe, False, res=6)
    for z in (z0 + .5, (z0 + min(z1, HH)) / 2, z1 - .3): box((x, y + .03, z), (.150, .075, .045), pipe, round_=.006); lathe((x, y, z + .10), [(.036, 0), (.052, .004), (.052, .030), (.036, .034)], pipe, 20); [box((x + d, y - .012, z), (.020, .02, .020), edge) for d in (-.058, .058)]

# ---------- 楼梯：两道梁夹着一格格踏板，栏杆是圆管，隔一段一根带底座的立柱 ----------
ang = math.atan(SL); RAIL = -1.08
for k in range(len(H['stairs']['y'])):
    I0, I1 = math.floor(-HW / .29), math.ceil(POST / .29); at = lambda x: tread(k, x)
    boxes([((i * .29, wy(i * .29) - .53, at(i * .29) - .025), (.315, 1.02, .030), 0) for i in range(I0, I1)] + [((i * .29 + .15, wy(i * .29) - .53, at(i * .29) - .045), (.018, 1.02, .060), 0) for i in range(I0, I1)], step_)          # 踏板和往下折的前沿
    n0, n1 = math.floor(-HW / .5), math.ceil(POST / .5); X_ = [-HW + (POST + .02 + HW) * i / 60 for i in range(61)]; line = lambda dz, dy=0.: [(x, wy(x) + RAIL + dy, at(x) + dz) for x in X_]; seg = [(p + q) / 2 for p, q in zip(X_, X_[1:])]; w = X_[1] - X_[0]
    for dy in (0, .98): boxes([((x, wy(x) + RAIL + dy, at(x) - .115), (w * 1.02, .018, .165), ang) for x in seg] + [((x, wy(x) + RAIL + dy - .022, at(x) - dz), (w * 1.02, .060, .014), ang) for x in seg for dz in (.036, .196)], iron)          # 梁是槽钢：一块腹板，上下两道翼缘
    boxes([((i * .5 + .1 + d, wy(i * .5) + RAIL - .012, at(i * .5 + .1 + d) - .115 + e), (.022, .016, .022), ang) for i in range(n0, n1) for d in (-.03, .03) for e in (-.03, .03)], edge)          # 梁上的螺栓
    rod(line(.62), .0215, rail, True, res=5); rod(line(.33), .0095, rail, True); rod(line(.085), .0125, rail, True)          # 扶手，中间一根，底下一根
    rod([[(x, wy(x) + RAIL, at(x) + .085), (x, wy(x) + RAIL, at(x) + .61)] for x in (i * .155 for i in range(math.floor(-HW / .155), math.ceil(POST / .155))) if round(x / .155) % 6], .0078, rail)
    posts = [i * .93 for i in range(math.floor(-HW / .93), math.ceil(POST / .93))]; rod([[(x, wy(x) + RAIL, at(x) - .19), (x, wy(x) + RAIL, at(x) + .615)] for x in posts], .0185, rail, res=5); [box((x, wy(x) + RAIL - .024, at(x) - .02), (.075, .020, .10), edge, round_=.004) for x in posts]
    for x in [s + d for s in P['seams'] for d in (-.62, .62) if s + d < POST - .5]:          # 底下的三角撑：墙上一块钢板，两根斜杆往上分开，顶着梁
        y = wy(x) - .05; foot = at(x) - .66; boxes([((x, wy(x) - .52, at(x) - .215), (.05, 1.0, .05), 0)], iron); box((x, y + .02, foot), (.17, .035, .23), iron, round_=.008); [box((x + d, y - .006, foot + e), (.022, .018, .022), edge) for d in (-.055, .055) for e in (-.08, .08)]
        for d in (-1, 1): rod([(x + d * .02, y - .03, foot + .03), (x + d * .40, wy(x + d * .4) - .92, at(x + d * .40) - .20)], .018, iron)
    box((POST + .02, wy(POST) + RAIL + .02, at(POST) - .11), (.10, .10, .24), iron, round_=.008)
for q in (-.12, .12): y = wy(POST) - 1.14; boxes([((POST + .12 + q, y, 0), (.075, .016, 2 * HH), 0), ((POST + .12 + q + math.copysign(.030, q), y + .06, 0), (.014, .12, 2 * HH), 0)], iron)          # 铁柱：两根角钢，斜撑，节点板
for i in range(int(-HH / .36), int(HH / .36) + 1): d = 1 if i % 2 else -1; box((POST + .12, y + .012, i * .36), (.36, .010, .040), iron, (0, .82 * d, 0)); box((POST + .12 - d * .115, y - .014, i * .36 + .18), (.075, .008, .11), iron, round_=.003); [box((POST + .12 - d * .115 + e, y - .022, i * .36 + .18 + g), (.017, .012, .017), edge) for e in (-.020, .020) for g in (-.032, .032)]
# 地上一道石头台沿，台沿以下是水，网页里画（倒影）
curb = mat('curb', (.2, .2, .2), .7); t = curb.node_tree; g = t.nodes['Principled BSDF']; tc = t.nodes.new('ShaderNodeTexCoord'); ns = t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 7; ns.inputs['Detail'].default_value = 10; ns.inputs['Roughness'].default_value = .72; t.links.new(tc.outputs['Object'], ns.inputs['Vector']); rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = .3, (.05, .05, .053, 1); rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = .75, (.26, .25, .26, 1); t.links.new(ns.outputs[0], rp.inputs[0]); t.links.new(rp.outputs[0], g.inputs['Base Color']); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .03; t.links.new(ns.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], g.inputs['Normal'])
x = -HW
while x < HW: w = rnd.uniform(.9, 1.7); box((x + w / 2, -.1 + rnd.uniform(-.015, .015), GY - .5), (w - .012, 2.7, 1.0), curb, round_=.018); x += w

# ---------- 灯 ----------
LAMPS = {}; GLOBES = []; FLAMES = []; SWORDS = []
def globe(name):
    """玻璃：近火的地方亮、发白，往上暗下去、偏紫；罩子半透，看得见里面的火和后面的铁"""
    m = bpy.data.materials.new('glass_' + name); m.use_nodes = True; t = m.node_tree; N = t.nodes.new; link = t.links.new; out = t.nodes['Material Output']; t.nodes.remove(t.nodes['Principled BSDF'])
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); link(tc.outputs['Object'], sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .16, .52; link(sp.outputs[2], mr.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.75, .75, .75, 1); e[1].position, e[1].color = 1, (.10, .10, .10, 1); e.new(.22).color = (1, 1, 1, 1); e.new(.52).color = (.42, .42, .42, 1); link(mr.outputs[0], r.inputs[0])
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .45; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; power = N('ShaderNodeValue'); power.outputs[0].default_value = 0; link(power.outputs[0], mu.inputs[0]); fa = N('ShaderNodeMapRange'); fa.inputs['To Min'].default_value, fa.inputs['To Max'].default_value = 1., .42; link(lw.outputs['Facing'], fa.inputs[0]); link(fa.outputs[0], mu.inputs[1])
    em = N('ShaderNodeEmission'); link(r.outputs[0], em.inputs[0]); link(mu.outputs[0], em.inputs[1]); tr = N('ShaderNodeBsdfTransparent'); gl = N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .12; fr = N('ShaderNodeFresnel'); m1 = N('ShaderNodeMixShader'); link(fr.outputs[0], m1.inputs[0]); link(tr.outputs[0], m1.inputs[1]); link(gl.outputs[0], m1.inputs[2]); ad = N('ShaderNodeAddShader'); link(m1.outputs[0], ad.inputs[0]); link(em.outputs[0], ad.inputs[1]); link(ad.outputs[0], out.inputs[0]); return m, power
for name, q in H['seat'].items():
    x = X(q[1]); shade, power = globe(name); flame = mat('flame_' + name, (0, 0, 0), 1, 0, (1, 1, 1), 0.)
    if q[0] == 'stair': s = .86; hook = tread(q[2], x) + .62; at = (x, wy(x) + RAIL - .16, hook + .035 - 1.030 * s); rod([(x, wy(x) + RAIL + .024, hook - .02), (x, wy(x) + RAIL + .018, hook + .030), (x, wy(x) + RAIL - .05, hook + .034), (x, at[1] - .015, hook + .010), (x, at[1] - .030, hook + .022), (x, at[1] - .034, hook + .046)], .0105, edge, True)          # 扶手上搭一只铁钩，提梁挂在钩里
    elif q[0] == 'chain':
        s = .86; at = (x, wy(x) - 1.0, Z(q[2]) - .33 * s); z = at[2] + 1.040 * s; k = 0
        while z < HH: ring((x, at[1], z + .040), .034, .0095, edge, (math.pi / 2, 0, (k % 2) * math.pi / 2), (.68, 1.25, 1), 16); z += .070; k += 1
    else: s = .92; at = (x, wy(x) - 1.0, GY); had = set(sc.objects); rapier((x + .34, wy(x) - .80, GY + .005), (x + .93, wy(x + .93) - .07, GY + 1.12), steel, iron, grip, 1.7); SWORDS += [o for o in sc.objects if o not in had]          # 剑尖抵着台面，剑首靠在墙上
    g, fire, _ = lantern(at, s, iron, edge, shade, flame); GLOBES.append(g); FLAMES.append(flame)
    p = bpy.data.lights.new('l', 'POINT'); p.energy = 0; p.color = (1, 1, 1); p.shadow_soft_size = .032 * s; lo = bpy.data.objects.new('l', p); lo.location = (x, at[1], at[2] + .30 * s); sc.collection.objects.link(lo); LAMPS[name] = (power, flame, p)

# ---------- 冷光：塔顶漏下来一点，贴着墙往下擦；窗里透进来一道 ----------
def area(at, aim, size, power, colour):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = colour; o = bpy.data.objects.new('a', l); o.location = at; o.rotation_euler = (kit.Vector(aim) - kit.Vector(at)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o); return l
COLD = [(area((-HW * .35, -1.6, HH + 2.6), (0, 1.2, -HH * .2), (HW * 1.6, .8), 1, (.56, .72, 1.)), 95.), (area((mx, wy(mx) - .1, (P['slit'][2] + P['slit'][3]) / 2), (mx + .4, -4, -HH), (.24, 1.2), 1, (.52, .74, .95)), 5.)]

# ---------- 拍 ----------
sc.collection.objects.link(WALL)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (.10, .13, .19, 1)
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(SW, SH) / S; co = bpy.data.objects.new('c', cam); co.location = (0, -20, 0); co.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5; cy.transparent_max_bounces = 12; cy.sample_clamp_indirect = 4; sc.render.use_persistent_data = True
try: pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', True) for d in pf.devices]; cy.device = 'GPU'
except Exception as e: print('没有显卡，用处理器', e)
sc.render.resolution_x = W; sc.render.resolution_y = round(W * SH / SW); im = sc.render.image_settings; im.file_format = 'OPEN_EXR'; im.color_depth = '16'; im.exr_codec = 'ZIP'
def to_npy(p):
    import OpenImageIO as oiio
    f = oiio.ImageInput.open(str(p)); q = f.spec(); np.save(p.with_suffix('.npy'), f.read_image(0, 0, 0, 3, 'half')); f.close(); p.unlink()
glow = lambda m, v: setattr(m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'], 'default_value', v)
for shot in ONLY or ['底', '火', '色', *LAMPS, '剑']:
    if shot == '剑':          # 放最后：剑全白、别的全黑，export.py 拿它把剑的钢面提亮，暗处也认得出
        white, black = mat('white', (0, 0, 0), 1, 0, (1, 1, 1), 1.), mat('black', (0, 0, 0), 1); [setattr(l, 'energy', 0.) for l, _ in COLD]; [setattr(p, 'energy', 0.) for *_, p in LAMPS.values()]; bg.inputs[1].default_value = 0.; cy.samples = 16; [setattr(o, 'hide_render', True) for o in GLOBES]
        for o in sc.objects:
            if o.type in ('MESH', 'CURVE'): kit.put(o, white if o in SWORDS else black)
        sc.render.filepath = str(OUT / f'{NAME}_{shot}.exr'); bpy.ops.render.render(write_still=True); to_npy(OUT / f'{NAME}_{shot}.exr'); print('拍好', NAME, shot, flush=True); continue
    base = shot == '底'; plain = shot == '色'; bg.inputs[1].default_value = .10 if base else 1. if plain else 0.; glow(sky, .20 if base else 0.); cy.samples = 16 if shot == '火' else SPP; [setattr(l, 'energy', v if base else 0.) for l, v in COLD]; [setattr(o, 'hide_render', shot == '火') for o in GLOBES]
    for name, (power, flame, p) in LAMPS.items(): on = name == shot; power.outputs[0].default_value = .15 if on else 0.; p.energy = 43. if on else 0.; glow(flame, 1.05 if on else 2.4 if shot == '火' else 0.)
    if plain:          # 只要料子的颜色：四面八方一样亮的白光
        bg.inputs[0].default_value = (1, 1, 1, 1); cy.samples = 24
    sc.render.filepath = str(OUT / f'{NAME}_{shot}.exr'); bpy.ops.render.render(write_still=True); to_npy(OUT / f'{NAME}_{shot}.exr'); bg.inputs[0].default_value = (.10, .13, .19, 1); print('拍好', NAME, shot, flush=True)
