"""档案里的几样实物：提到跟前的那盏灯、吊着它的链子、摊开的经卷。经卷照 模组_厚重的经卷.png（同书 5_086）：黑皮封面，厚厚一叠发黄的书口，象牙白的纸，一条打了孔的黑皮书签。
<Blender> -b --factory-startup --python art/orgs/inquisition/things.py -- lamp|chain|book|page 宽 输出文件夹 [每点几次]
lamp 分四张：灯身（只有屋里的冷光）、火光（火照亮的铁和玻璃）、罩（玻璃露在外面的地方，火苗只画在这里）、整（合好的一张，没有显卡画布时用）。book 横的经卷，光从左边来，透明底。page 竖窗用的，只有一页，光从右上来。"""
import bpy, sys, math, pathlib, random
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); from kit import *  # noqa: E402,F403
a = sys.argv[sys.argv.index('--') + 1:]; WHAT, W, OUT = a[0], int(a[1]), pathlib.Path(a[2]); SPP = int(a[3]) if len(a) > 3 else 128; TEX = HERE.parents[2] / 'out/orgs/inquisition/tex'; OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(5)
def light(at, power, colour, size=.1, area=None, aim=None):
    l = bpy.data.lights.new('l', 'AREA' if area else 'POINT'); l.energy = power; l.color = colour
    if area: l.shape = 'RECTANGLE'; l.size, l.size_y = area
    else: l.shadow_soft_size = size
    o = bpy.data.objects.new('l', l); o.location = at; sc.collection.objects.link(o)
    if aim: o.rotation_euler = (Vector(aim) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    return l
def painted(name, colour, height, rough, deep, spec=.3, gamma=1.):
    m = mat(name, (1, 1, 1), rough); t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = spec
    def img(f): n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX / f)); n.image.colorspace_settings.name = 'Non-Color'; n.interpolation = 'Cubic'; n.extension = 'EXTEND'; return n.outputs[0]
    g = t.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = gamma; t.links.new(img(colour), g.inputs[0]); t.links.new(g.outputs[0], b.inputs['Base Color']); u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = 1; u.inputs['Distance'].default_value = deep; t.links.new(img(height), u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal']); return m
def mesh(name, co, m, uv, material):
    """n 行 m 列的点铺成一张曲面，uv 同样大"""
    n = len(co) // m; i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); q = np.stack([i, i + m, i + m + 1, i + 1], 1); me = bpy.data.meshes.new(name); me.from_pydata(co.tolist(), [], q.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(q)); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', uv[q.ravel()].astype(np.float32).ravel()); me.materials.append(material); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def bumps(x, y, seed, n=9, low=.8, high=2.6):
    """纸受潮以后的起伏：几列方向不一的缓波加起来"""
    r = np.random.default_rng(seed); z = 0
    for _ in range(n): k = 2 * math.pi / r.uniform(low, high); t = r.uniform(0, math.pi); z = z + np.sin(k * (x * math.cos(t) + y * math.sin(t)) + r.uniform(0, 6.28)) / n ** .5
    return z
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True; cy.transparent_max_bounces = 16; sc.render.film_transparent = True
try: pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'METAL'; pf.get_devices(); [setattr(d, 'use', True) for d in pf.devices]; cy.device = 'GPU'
except Exception as e: print('没有显卡', e)
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = W; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '16'
def shoot(name, ratio): sc.render.resolution_y = round(W * ratio); sc.render.filepath = str(OUT / f'{name}.png'); bpy.ops.render.render(write_still=True); print('拍好', name, flush=True)

if WHAT in ('lamp', 'chain'):
    iron = worn(mat('iron', (.03, .028, .034), .42, .7), 7, (.016, .013, .017), (.085, .074, .086), (.24, .088, .034), .6, .014, .85); edge = worn(mat('edge', (.26, .235, .28), .34, .9), 11, (.10, .088, .104), (.36, .32, .37), (.20, .095, .052), .3, .007, .5)
    cool = [light((-1.7, -2.0, 2.0), 44, (.66, .72, 1.), area=(.7, 1.6), aim=(0, 0, .5)), light((1.9, .5, 1.3), 60, (.58, .66, .95), area=(.35, 1.8), aim=(0, 0, .5)), light((.2, -3.2, -.8), 11, (.9, .72, .92), area=(2, .6), aim=(0, 0, .3))]; bg.inputs[0].default_value = (.10, .10, .15, 1); bg.inputs[1].default_value = .5
    cam.type = 'PERSP'; cam.sensor_fit = 'VERTICAL'
if WHAT == 'chain':          # 一节可以上下接着铺的链子：两只环一个来回
    P_ = .118; [ring((0, 0, k * P_ / 2), .037, .0095, edge, (math.pi / 2, 0, (k % 2) * math.pi / 2), (.66, 1.22, 1), 40) for k in range(-6, 7)]; cam.type = 'ORTHO'; cam.ortho_scale = P_; co.location = (0, -4, 0); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_fit = 'VERTICAL'; shoot('链', 1.)
if WHAT == 'lamp':
    glass = bpy.data.materials.new('glass'); glass.use_nodes = True; t = glass.node_tree; N = t.nodes.new; link = t.links.new; t.nodes.remove(t.nodes['Principled BSDF']); out = t.nodes['Material Output']
    tc = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); link(tc.outputs['Object'], sp.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .19, .60; link(sp.outputs[2], mr.inputs[0]); r = N('ShaderNodeValToRGB'); link(mr.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.80, .50, .66, 1); e[1].position, e[1].color = 1, (.085, .045, .095, 1); e.new(.16).color = (1., .74, .88, 1); e.new(.36).color = (.62, .40, .60, 1); e.new(.66).color = (.27, .165, .29, 1)          # 靠近火的一圈最亮，往上紫下去，顶上熏黑
    soot = N('ShaderNodeTexNoise'); soot.inputs['Scale'].default_value = 7; soot.inputs['Detail'].default_value = 9; soot.inputs['Roughness'].default_value = .68; link(tc.outputs['Object'], soot.inputs['Vector']); sr = N('ShaderNodeMapRange'); sr.inputs['From Min'].default_value, sr.inputs['From Max'].default_value, sr.inputs['To Min'].default_value, sr.inputs['To Max'].default_value = .32, .66, .74, 1.12; link(soot.outputs[0], sr.inputs[0])          # 玻璃不匀：有灰，有水印
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fa = N('ShaderNodeMapRange'); fa.inputs['To Min'].default_value, fa.inputs['To Max'].default_value = 1., .30; link(lw.outputs['Facing'], fa.inputs[0]); m1 = N('ShaderNodeMath'); m1.operation = 'MULTIPLY'; link(sr.outputs[0], m1.inputs[0]); link(fa.outputs[0], m1.inputs[1]); power = N('ShaderNodeValue'); m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; link(m1.outputs[0], m2.inputs[0]); link(power.outputs[0], m2.inputs[1])
    em = N('ShaderNodeEmission'); link(r.outputs[0], em.inputs[0]); link(m2.outputs[0], em.inputs[1]); tr = N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.72, .68, .74, 1); gl = N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .16; fr = N('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.6; x1 = N('ShaderNodeMixShader'); link(fr.outputs[0], x1.inputs[0]); link(tr.outputs[0], x1.inputs[1]); link(gl.outputs[0], x1.inputs[2]); fog = N('ShaderNodeBsdfDiffuse'); fog.inputs[0].default_value = (.34, .31, .36, 1); x2 = N('ShaderNodeMixShader'); x2.inputs[0].default_value = .22; link(x1.outputs[0], x2.inputs[1]); link(fog.outputs[0], x2.inputs[2]); ad = N('ShaderNodeAddShader'); link(x2.outputs[0], ad.inputs[0]); link(em.outputs[0], ad.inputs[1]); link(ad.outputs[0], out.inputs[0])
    flame = mat('flame', (0, 0, 0), 1); lace = mat('lace', (.05, .04, .05), .6, 0, (1, .70, .88), 0.); g, f, bars = lantern((0, 0, 0), 1, iron, edge, glass, flame, True, lace); f.hide_render = True          # 火苗在网页里画，活的
    fire = light((0, 0, .29), 0, (1, .66, .84), .035); cold = [l.energy for l in cool]; H_ = 1.1625; co.location = (0, -4.9, .98); aim = Vector((0, 0, .5205)); co.rotation_euler = (aim - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.angle = 2 * math.atan(H_ / 2 / (aim - co.location).length); R = 1050 / 560
    power.outputs[0].default_value = 0; shoot('灯身', R)
    for l in cool: l.energy = 0
    bg.inputs[1].default_value = 0; power.outputs[0].default_value = .40; fire.energy = 7.; lace.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .5; sc.render.film_transparent = False; shoot('火光', R)
    # 罩：玻璃纯白，别的全黑
    white, black = mat('white', (0, 0, 0), 1, 0, (1, 1, 1), 1.), mat('black', (0, 0, 0), 1); fire.energy = 0; cy.samples = 32
    for o in sc.objects:
        if o.type in ('MESH', 'CURVE') and o is not g: put(o, black)
    put(g, white); shoot('罩', R)
elif WHAT in ('book', 'page'):
    ONE = WHAT == 'page'; BW, BH = (7.4, 8.84) if ONE else (12., 8.1); ratio = (BH + .9) / (BW + .9); half = BW / 2
    brass = worn(mat('brass', (.34, .27, .20), .35, .9), 6, (.10, .075, .050), (.36, .28, .18), (.05, .06, .045), .3, .01, .3); ribbon = worn(mat('ribbon', (.012, .012, .014), .6), 7, (.006, .005, .006), (.022, .018, .019), (.045, .030, .026), .7, .02, .2); ribbon.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .25; cord = mat('cord', (.030, .022, .024), .8); skin = painted('skin', 'skin_色.png', 'skin_高.png', .46, .06, .5, 2.)
    # 封面：一块板，四角包铜，边上磨毛
    n, k = 240, 170; gx, gy = np.meshgrid(np.linspace(-half, half, n), np.linspace(-BH / 2, BH / 2, k), indexing='ij'); d = np.minimum(half - np.abs(gx), BH / 2 - np.abs(gy)); z = -.34 - .13 * np.clip(1 - d / .07, 0, 1) ** 2.2 + .004 * bumps(gx, gy, 3); corner = np.hypot(np.clip(np.abs(gx) - half + .10, 0, None), np.clip(np.abs(gy) - BH / 2 + .10, 0, None)) > .10; z[corner] = -.60
    mesh('cover', np.stack([gx, gy, z], 2).reshape(-1, 3), k, np.stack([gx / BW + .5, gy / BH + .5], 2).reshape(-1, 2), skin); box((0, 0, -.52), (BW - .06, BH - .06, .14), ribbon)
    for p in (-1, 1):
        if ONE and p < 0: continue
        for q in (-1, 1):
            c = lambda u, v, h=0.: (p * (half - u), q * (BH / 2 - v), -.325 + h); me = bpy.data.meshes.new('corner'); me.from_pydata([c(-.012, -.012), c(.62, -.012), c(.50, .13), (c(.24, .24)), c(.13, .50), c(-.012, .62)], [], [(0, 1, 2, 3, 4, 5) if p * q < 0 else (5, 4, 3, 2, 1, 0)]); me.materials.append(brass); o = bpy.data.objects.new('corner', me); sc.collection.objects.link(o); s_ = o.modifiers.new('s', 'SOLIDIFY'); s_.thickness = .035; s_.offset = 1 if p * q > 0 else -1; b_ = o.modifiers.new('b', 'BEVEL'); b_.width = .012; b_.segments = 3; [ball(c(u, v, .025), .026, brass, 14) for u, v in ((.07, .07), (.42, .05), (.05, .42))]
    block = mat('block', (.6, .5, .4), .95); t = block.node_tree; oi = t.nodes.new('ShaderNodeObjectInfo'); rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (.30, .215, .135, 1), (.74, .64, .48, 1); t.links.new(oi.outputs['Random'], rp.inputs[0]); t.links.new(rp.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
    ey = (BH - .42) / 2; ground = lambda u, wide: .24 * np.sin(math.pi * np.minimum(1, u * 1.01)) ** .8 * (1 - u * .62) - .34 * np.exp(-u * 12)          # 一页的侧面：书脊那里陷下去，再拱起来，往外慢慢平
    def leafs(x0, x1, material, seed):
        n, k = 260, 190; sg = 1 if x1 > x0 else -1; wide = abs(x1 - x0); u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij'); r = np.random.default_rng(seed)
        def page_(out=0., drop=0., rough_=1., wave=1., m=None, tall=0.):          # 往外多伸 out，往下沉 drop；纸边是手撕的毛边
            fray = .0055 * rough_ * bumps(v * 7.7, v * 0, seed + int(drop * 999), 14, .08, .7) * np.clip((u - .9) / .1, 0, 1); x = x0 + sg * (wide + out) * u + sg * fray; y = (v - .5) * 2 * (ey + tall) + .005 * rough_ * bumps(u * 5.7, u * 0, seed + 5 + int(drop * 777), 14, .08, .7) * np.clip((np.abs(v - .5) - .46) / .04, 0, 1)
            z = ground(u, wide) - drop + wave * (.017 * bumps(x, y, seed, 9, 1.1, 3.4) * np.clip(u * 3, 0, 1) + .006 * bumps(x, y, seed + 9, 9, .35, .9) * np.clip(u * 3, 0, 1)); lift = np.clip(1 - np.hypot((1 - u) * wide / .85, (v if sg > 0 else 1 - v) * 7.7 / .8), 0, 1); z = z + wave * .11 * lift ** 1.6; uv = np.stack([u if sg > 0 else 1 - u, v], 2)
            return mesh('leaf', np.stack([x, y, z], 2).reshape(-1, 3), k, uv.reshape(-1, 2), m or material)
        page_()
        for i in range(1, 27): page_(.0055 * i + r.uniform(-.006, .012), .0125 * i, 1.4, max(0, 1 - i / 7), block, r.uniform(-.004, .008) + .0006 * i)          # 底下一叠，一张比一张多露一线
    if ONE: leafs(-half + .16, half - .46, painted('paper', '单页_色.png', '单页_高.png', .92, .06, .12), 5)
    else: leafs(0, -half + .46, painted('paperL', '左页_色.png', '左页_高.png', .92, .06, .12), 5); leafs(0, half - .46, painted('paperR', '右页_色.png', '右页_高.png', .92, .06, .12), 6)
    if not ONE:          # 书签：一条黑皮，上头打孔穿绳，搭在书脊右边的凹处
        n, k = 60, 8; L_ = 2.5; bx = .30; w_ = .115; s_, t_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, k), indexing='ij'); x = bx + .05 * s_ + w_ * t_; y = BH / 2 - .52 - L_ * s_; h = ground(x / (half - .46), 1) + .030 + .012 * np.sin(s_ * 7); o = mesh('mark', np.stack([x, y, h], 2).reshape(-1, 3), k, np.stack([s_, t_], 2).reshape(-1, 2), ribbon); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .022; q.offset = 1
        top = lambda dx, dy, dz=.05: (bx + dx, BH / 2 - .52 - dy, float(ground(np.float64(bx / (half - .46)), 1)) + dz); ring(top(0, .11, .062), .036, .011, brass, n=28); rod([top(0, .11, .07), top(-.03, -.10, .09), top(-.07, -.30, .10), top(-.05, -.46, .02), top(.02, -.62, -.20), top(.05, -.95, -.30)], .013, cord, True); rod([top(.01, .11, .075), top(.06, -.08, .10), top(.05, -.28, .11), top(.09, -.45, .04), top(.12, -.62, -.18), top(.20, -.90, -.30)], .013, cord, True)
    side = 1 if ONE else -1; lx = side * (half + (-.6 if ONE else 1.0)); ly = BH / 2 + 1.0 if ONE else .55
    light((lx + side * .7, ly, 2.0), 330, (1, .70, .82), .20); light((lx + side * 1.8, ly, 3.8), 560, (1, .83, .87), .5); light((-side * 4, 4, 11), 1150, (1., .93, .86), area=(7, 7), aim=(0, 0, 0)); bg.inputs[0].default_value = (.20, .18, .18, 1); bg.inputs[1].default_value = .45
    cam.type = 'ORTHO'; cam.ortho_scale = max(BW + .9, BH + .9); co.location = (0, 0, 20); shoot(WHAT, ratio)
