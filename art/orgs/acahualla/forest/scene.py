"""阿卡胡拉俯瞰：把 land.npz 里的地形、树、水、瀑布搭起来打光渲染。镜头见 world.py。
用法：render.sh 输出.exr [--view wide|tall] [--over 四周多画一圈] [--mask fall|kind 只出遮罩] [--w 宽] [--spp 采样] [--crop x0,y0,x1,y1（0 到 1，y 从上往下）] [--no 树,水,房,旗]
出一个多层 exr：Combined、sun（只有太阳）、sky（只有天光）、Position、Normal。雾、天、云在 comp.py 里加。"""
import bpy, sys, math, pathlib, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(HERE)); from world import *; import plants
from kit import N, lin
A = sys.argv[sys.argv.index('--') + 1:]; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
OUT, WIDE, SPP, MASK = A[0], int(opt('--w', W)), int(opt('--spp', 32)), opt('--mask'); NO = set((opt('--no') or '').split(','))
S = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; L = np.load(ROOT / 'out/orgs/acahualla/forest/land.npz'); C = S.collection

def mesh(name, v, q, mats, attr={}, mat=None, smooth=True):
    k = q.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.reshape(-1).astype(np.float32)); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.reshape(-1).astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(q), smooth))
    if mat is not None: me.polygons.foreach_set('material_index', mat)
    for n, a in attr.items(): me.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a.astype(np.float32))
    [me.materials.append(m) for m in mats]; return bpy.data.objects.new(name, me)
def attr(n, name, kind='GEOMETRY'): x = n.new('ShaderNodeAttribute', attribute_type=kind, attribute_name=name); return x.outputs['Fac']
def translucent(n, colour, k):
    """叶子透一点光"""
    t = n.new('ShaderNodeBsdfTranslucent'); n.set(t.inputs[0], colour); m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], k); n.t.links.new(n.b.outputs[0], m.inputs[1]); n.t.links.new(t.outputs[0], m.inputs[2]); o = next(q for q in n.t.nodes if q.type == 'OUTPUT_MATERIAL'); n.t.links.new(m.outputs[0], o.inputs[0]); return n.m

# ── 料子 ───────────────────────────────────────────
def leaf(name, dark, mid, high, dry):
    n = N(name); tone = attr(n, 'tone'); one = attr(n, 'tint', 'INSTANCER'); c = n.ramp(tone, (.0, dark), (.45, mid), (.95, high)); c = n.mix(n.ramp(one, (.0, 0.), (.55, .10), (1., .85)), c, dry, 'MIX'); x, y, z = n.split(n.pos); patch = n.noise(70, 3, vec=n.join(x, y)); c = n.mix(n.ramp(patch, (.40, 0.), (.68, .55)), c, '#2c6b4a'); n.done(c, .62, spec=.25)
    return translucent(n, n.mix(.5, c, '#a4cc3a'), .34)
LEAF = leaf('叶', '#0a2a24', '#2c7434', '#8cbb38', '#b3c04a'); PALM = leaf('棕榈叶', '#14381f', '#3f8a3a', '#a3c653', '#b9c25a')
n = N('叶芯'); CORE = n.done('#0c2119', .95, spec=.05); n = N('树干'); TRUNK = n.done(n.ramp(n.noise(.6, 4, k=(1, 1, .2)), (.3, '#4a3d2e'), (.7, '#9a8a70')), .9)
def rock():
    n = N('石'); x, y, z = n.split(n.pos); up = n.split(n.nor)[2]; side = n.join(x, y, n.mul(z, .14)); a = n.noise(9, 6, .62, vec=side); b = n.noise(2.2, 5, .6, vec=side); c = n.ramp(n.add(n.mul(a, .62), n.mul(b, .38)), (.28, '#6b787c'), (.42, '#aeb6b1'), (.54, '#d8d8ca'), (.70, '#f6f1e0'))
    band = n.noise(30, 3, vec=n.join(n.mul(x, .3), n.mul(y, .3), n.mul(z, 4.))); c = n.mix(n.ramp(band, (.42, .45), (.6, 0.)), c, '#8a8878', 'MULTIPLY'); drip = n.noise(3.4, 5, .65, vec=n.join(x, y, n.mul(z, .05))); c = n.mix(n.ramp(drip, (.52, 0.), (.70, .72)), c, '#4c5a4c')
    for size, dark, wide in ((3.2, .55, .020), (1.1, .38, .024)): k = n.noise(size, 4, .55, vec=n.join(x, y, n.mul(z, .10)), warp=.4); c = n.mix(n.mul(n.sub(1, n.ramp(n.op('ABSOLUTE', n.sub(k, .5)), (0., 0.), (wide, 1.))), dark), c, '#3c4648')
    speck = n.noise(.7, 6, .7, vec=n.join(x, y, n.mul(z, .5))); c = n.mix(.5, c, n.mix(n.ramp(speck, (.35, 0.), (.65, 1.)), '#8f9694', '#ffffff'), 'MULTIPLY')
    moss = n.add(up, n.mul(n.sub(n.noise(5, 5), .5), 1.1)); c = n.mix(n.ramp(moss, (.20, 0.), (.52, 1.)), c, n.ramp(n.noise(2.4, 4), (.35, '#27502c'), (.65, '#5f8a3b'))); wet = n.ramp(z, (0., 0.), (1., 0.)); h = n.add(n.mul(a, 1.6), n.mul(b, .8), n.mul(n.noise(.8, 5, .65, vec=side), .5), n.mul(speck, .3)); return n.done(c, .86, n.bump(h, 1.6, .9), spec=.3)
ROCK = rock()
def ground():
    n = N('地'); w, c = attr(n, 'shore'), attr(n, 'clear'); x, y, z = n.split(n.pos); wob = n.mul(n.sub(n.noise(6, 5), .5), 7); grass = n.ramp(n.noise(4, 6, .65), (.32, '#1d3a20'), (.5, '#3f6b30'), (.7, '#7d9a45')); sand = n.ramp(n.noise(3, 6, .6), (.3, '#d8c08c'), (.7, '#f6e8bf')); dirt = n.ramp(n.noise(3.2, 6, .65), (.32, '#8a6a44'), (.52, '#b8935f'), (.72, '#d9bb86')); tuft = n.add(n.mul(n.noise(9, 5, .6), .7), n.mul(n.noise(1.6, 5, .7), .3)); dirt = n.mix(n.ramp(tuft, (.47, 0.), (.56, .92)), dirt, n.ramp(n.noise(1.1, 5, .7), (.3, '#3b5f2c'), (.7, '#8ea650')))
    k = n.mul(n.add(c, wob), .1); q = n.mix(n.ramp(n.add(k, .5), (.36, 1.), (.62, 0.)), grass, dirt); q = n.mix(n.ramp(n.mul(n.add(w, n.mul(wob, .45)), .1), (.42, 1.), (.62, 0.)), q, sand); q = n.mix(n.ramp(n.mul(w, .1), (.0, .75), (.13, 0.)), q, '#8f7a50', 'MULTIPLY'); far = n.ramp(n.mul(y, .0001), (.10, 0.), (.40, 1.)); canopy = n.ramp(n.noise(34, 6, .7, vec=n.join(x, n.mul(y, .5))), (.34, '#1f5038'), (.5, '#3a7440'), (.68, '#86a94a')); q = n.mix(n.mul(far, n.ramp(n.mul(w, .1), (.7, 0.), (.9, 1.))), q, canopy)
    return n.done(q, .92, n.bump(n.noise(1.2, 6, .65), .35, .7), spec=.2)
def sea():
    n = N('水'); w, g = attr(n, 'shore'), attr(n, 'lip'); x, y, z = n.split(n.pos); wob = n.mul(n.sub(n.noise(16, 4), .5), 12); deep = n.ramp(n.mul(n.add(n.mul(w, -1), wob), .02), (.0, '#b4ead6'), (.09, '#62cfc6'), (.26, '#1f97ad'), (.70, '#0c5f8c'))
    rip = n.add(n.noise(2.6, 5, .6, vec=n.join(x, n.mul(y, .55))), n.mul(n.noise(.8, 4, .6), .4)); near = n.ramp(n.mul(y, .001), (.20, .55), (.9, .16), (1., .10))
    st_ = n.add(n.mul(n.noise(.9, 6, .68, vec=n.join(x, n.mul(y, .10)), warp=.5), .6), n.mul(n.noise(7, 4, .6, vec=n.join(x, n.mul(y, .35))), .4)); fast = n.ramp(n.mul(g, .02), (.0, 1.), (.16, .55), (.55, .10), (.80, 0.)); foam = n.mul(n.ramp(n.add(st_, n.mul(fast, .10)), (.50, 0.), (.66, 1.)), fast); foam = n.mul(foam, .22) if '瀑布' in NO else foam; edge = n.mul(n.ramp(n.mul(w, -.1), (.0, 1.), (.16, 0.)), n.ramp(n.noise(1.4, 4), (.45, 0.), (.62, .8))); foam = n.op('MAXIMUM', foam, n.mul(edge, .7))
    c = n.mix(foam, deep, '#f4fbfa'); n.done(c, n.add(.07, n.mul(foam, .6)), n.bump(n.mul(rip, near), .5, 1), spec=.5); n.b.inputs['IOR'].default_value = 1.33; o = next(q for q in n.t.nodes if q.type == 'OUTPUT_MATERIAL'); t = n.new('ShaderNodeBsdfTransparent'); m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], n.ramp(n.mul(n.add(g, 5), .1), (.50, 0.), (.60, 1.))); n.t.links.new(t.outputs[0], m.inputs[1]); n.t.links.new(n.b.outputs[0], m.inputs[2]); n.t.links.new(m.outputs[0], o.inputs[0]); return n.m
def fall():
    """瀑布：一缕缕往下拉长的白水，边上碎，越往下越散"""
    n = N('瀑布'); u, v, side, layer = (attr(n, k) for k in ('u', 'v', 'side', 'layer')); fine = n.noise(1, 5, .62, vec=n.join(n.mul(u, .95), n.mul(v, .040), layer), warp=.35); wide = n.noise(1, 4, .6, vec=n.join(n.mul(u, .21), n.mul(v, .020), layer)); clump = n.noise(1, 5, .6, vec=n.join(n.mul(u, .30), n.mul(v, .12), layer), warp=.8)
    s = n.add(n.mul(fine, .55), n.mul(wide, .45)); body = n.add(s, n.mul(clump, .22)); cut = n.add(.50, n.mul(layer, .030), n.mul(n.op('MINIMUM', n.mul(v, .008), 1), .03)); alpha = n.ramp(n.add(n.mul(n.sub(body, cut), 4.2), .5), (.28, 0.), (.72, 1.)); alpha = n.mul(alpha, n.ramp(n.add(n.mul(side, .22), n.mul(n.sub(fine, .5), 1.4)), (.05, 0.), (.55, 1.)))
    c = n.ramp(s, (.32, '#b4d9e6'), (.44, '#e6f4f8'), (.56, '#ffffff')); n.done(c, .55, n.bump(n.add(fine, clump), 1.2, .6), spec=.3); n.set(n.b.inputs['Emission Color'], c); n.b.inputs['Emission Strength'].default_value = .16; translucent(n, '#f2fafc', .5); o = next(q for q in n.t.nodes if q.type == 'OUTPUT_MATERIAL'); was = o.inputs[0].links[0].from_socket; t = n.new('ShaderNodeBsdfTransparent'); m = n.new('ShaderNodeMixShader'); n.set(m.inputs[0], alpha); n.t.links.new(t.outputs[0], m.inputs[1]); n.t.links.new(was, m.inputs[2]); n.t.links.new(m.outputs[0], o.inputs[0]); return n.m

# ── 摆放 ───────────────────────────────────────────
v = L['ground_v']; C.objects.link(mesh('地', v, L['ground_q'], [ground()], dict(shore=L['ground_w'], clear=L['ground_c']))); C.objects.link(mesh('石', L['rock_v'], L['rock_f'], [ROCK]))
if '水' not in NO:
    q = L['water_q']; u, i = np.unique(q, return_inverse=True); z = v[u].copy(); z[:, 2] = 0; C.objects.link(mesh('水', z, i.reshape(-1, 4), [sea()], dict(shore=L['ground_w'][u], lip=L['ground_g'][u]))); U = L['fall_u']; V = L['fall_v']; sx, sy = CX + F * V[:, 0] / V[:, 1], HOR + F * (CAM - V[:, 2]) / V[:, 1]; one = np.zeros(len(V)); two = one.copy(); go = L['fall_next']; dv = np.maximum(U[go, 1] - U[:, 1], .3); one = (sx[go] - sx) / dv; two = (sy[go] - sy) / dv
    if '瀑布' not in NO: C.objects.link(mesh('瀑布', V, L['fall_q'], [fall()], dict(u=U[:, 0], v=U[:, 1], side=U[:, 2], layer=U[:, 3], fx=one / 12 + .5, fy=two / 12 + .5)))
if '--sheet' in A or MASK == 'front':                                                      # 平滑的水幕，网页里的水就贴着它落（fall_lip.py、site/orgs/acahualla/fall.js 同一条抛物线）。--sheet：白水面照得到多少太阳和天光；--mask front：哪里看得见它，前面有树有石头的地方是黑的
    J = np.load(ROOT / 'out/orgs/acahualla/fall/lip.npz'); n_ = N('水幕'); n_.done('#e6e6e6', 1., spec=0.); out = float(opt('--out', 4.2))
    for i in range(int(J['n'])):
        r = J[f'r{i}']; r = np.concatenate([r[:1] - np.r_[(r[1] - r[0])[:2] * 5, 0, 0, 0], r, r[-1:] + np.r_[(r[-1] - r[-2])[:2] * 5, 0, 0, 0]]); t = np.concatenate([np.linspace(-5, 0, 8)[:-1], np.linspace(0, 5.2, 60)]); d = np.where(t < 0, t * 4., t * out)[:, None]; X, Y = r[None, :, 0] + r[None, :, 2] * d, r[None, :, 1] + r[None, :, 3] * d; Z = (.25 - np.where(t > 0, 4.9 * t * t, 0))[:, None] + 0 * X; k = np.arange(X.size).reshape(X.shape); C.objects.link(mesh(f'水幕{i}', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]], -1).reshape(-1, 4), [n_.m]))
def scatter(name, models, P, mats):
    """models 是几种模型，P 每行 x y z 大小 转角 颜色；用几何节点摆，几万棵只占一份模型"""
    kind = (np.abs(np.sin(P[:, 0] * 12.9898 + P[:, 1] * 78.233) * 43758.5453) % 1 * len(models)).astype(int)
    for k, M in enumerate(models):
        src = mesh(f'{name}模{k}', M[0], M[1], mats, dict(tone=M[2]), M[3], smooth=False); hid = bpy.data.collections.new(f'{name}{k}'); hid.objects.link(src); p = P[kind == k]
        if not len(p): continue
        o = mesh(f'{name}点{k}', p[:, :3], np.zeros((0, 4), np.int32), [], dict(size=p[:, 3], turn=p[:, 4], tint=p[:, 5])); C.objects.link(o); G = bpy.data.node_groups.new(f'{name}{k}', 'GeometryNodeTree'); G.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); G.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); w = G.nodes.new; k_ = G.links.new
        a, b, i, f = w('NodeGroupInput'), w('NodeGroupOutput'), w('GeometryNodeInstanceOnPoints'), w('GeometryNodeObjectInfo'); f.inputs[0].default_value = src; f.inputs['As Instance'].default_value = True; e = w('ShaderNodeCombineXYZ'); r, s = w('GeometryNodeInputNamedAttribute'), w('GeometryNodeInputNamedAttribute'); r.inputs[0].default_value, s.inputs[0].default_value = 'turn', 'size'
        k_(a.outputs[0], i.inputs['Points']); k_(f.outputs['Geometry'], i.inputs['Instance']); k_(r.outputs[0], e.inputs[2]); k_(e.outputs[0], i.inputs['Rotation']); k_(s.outputs[0], i.inputs['Scale']); k_(i.outputs[0], b.inputs[0]); o.modifiers.new('摆', 'NODES').node_group = G
if '树' not in NO:
    MT = [LEAF, CORE, TRUNK]; Tn = L['trees']; close = Tn[:, 1] < 300; scatter('近树', [plants.tree(11, 'dome', 3.4, .50), plants.tree(12, 'dome', 3.4, .50), plants.tree(13, 'flat', 3.4, .50), plants.tree(14, 'dome', 3.4, .54)], Tn[close], MT); scatter('树', [plants.tree(1, 'dome'), plants.tree(2, 'dome'), plants.tree(3, 'dome'), plants.tree(4, 'flat'), plants.tree(5, 'tall'), plants.tree(6, 'dome')], Tn[~close], MT)
    scatter('灌木', [plants.bush(1), plants.bush(2), plants.fern(3)], L['bushes'], MT); scatter('岸边', [plants.palm(1, 9), plants.palm(2, 7), plants.palm(3, 11), plants.bush(4)], L['shore'], [PALM, CORE, TRUNK])

if '房' not in NO: import camp; camp.build(C.objects.link, '鸟' not in NO)

# ── 光、镜头、出图 ─────────────────────────────────────
sun = bpy.data.objects.new('太阳', bpy.data.lights.new('太阳', 'SUN')); C.objects.link(sun); sun.data.energy = 7.2; sun.data.angle = .012; sun.data.color = (1., .93, .80); az, el = math.radians(float(opt('--az', -62))), math.radians(float(opt('--el', 46))); from mathutils import Vector
sun.rotation_euler = Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), -math.sin(el))).to_track_quat('-Z', 'Y').to_euler()                 # az：从正前方（+Y）往右量，太阳在哪边
W_ = bpy.data.worlds.new('天'); S.world = W_; W_.use_nodes = True; t = W_.node_tree; bg = t.nodes['Background']; co = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeValToRGB'); t.links.new(co.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements; e[0].position, e[1].position = 0., 1.; e[0].color, e[1].color = (*lin('#cfeaf6'), 1), (*lin('#3f86d8'), 1); q = e.new(.30); q.color = (*lin('#86bff0'), 1); bg.inputs[1].default_value = .95
V0 = bpy.context.view_layer
for g in ('sun', 'sky'): V0.lightgroups.add(name=g)
sun.lightgroup = 'sun'; W_.lightgroup = 'sky'
cam = bpy.data.objects.new('镜头', bpy.data.cameras.new('镜头')); C.objects.link(cam); S.camera = cam; cam.location = (0, 0, CAM); cam.rotation_euler = (math.pi / 2, 0, 0); c = cam.data; c.sensor_width = 36; X0, Y0, OW, OH = OVER if '--over' in A else (0, 0, W, H); big = max(OW, OH); c.lens = 36 * F / big; c.shift_x = (X0 + OW / 2 - CX) / big; c.shift_y = -(Y0 + OH / 2 - HOR) / big; c.clip_end = 40000; c.clip_start = 1
R = S.render; R.engine = 'CYCLES'; R.resolution_x, R.resolution_y = WIDE, round(WIDE * OH / OW); R.film_transparent = True; Y = S.cycles; Y.samples = SPP; Y.use_adaptive_sampling = True; Y.adaptive_threshold = .02; Y.max_bounces = 7; Y.diffuse_bounces = 3; Y.glossy_bounces = 2; Y.transmission_bounces = 3; Y.transparent_max_bounces = 24; Y.caustics_reflective = Y.caustics_refractive = False; Y.sample_clamp_indirect = 6; Y.use_denoising = False; Y.seed = 3
P = bpy.context.preferences.addons['cycles'].preferences; P.compute_device_type = 'METAL'; P.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in P.devices]; Y.device = 'GPU'
V0.use_pass_position = V0.use_pass_normal = True; V0.cycles.denoising_store_passes = True
if opt('--crop'): x0, y0, x1, y1 = map(float, opt('--crop').split(',')); R.use_border = R.use_crop_to_border = True; R.border_min_x, R.border_max_x, R.border_min_y, R.border_max_y = x0, x1, 1 - y1, 1 - y0
R.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(R.image_settings, 'media_type') else R.image_settings.media_type; R.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; R.image_settings.color_depth = '32'; R.filepath = str(pathlib.Path(OUT).resolve())
if MASK:                                                                                     # 遮罩：每种东西发一种颜色的光。fall：瀑布每往下一米在画面上挪几个像素；kind：红 湖水，绿 会动的树叶，蓝 旗
    def glow(m, *rgb):
        n = m.node_tree; o = next(q for q in n.nodes if q.type == 'OUTPUT_MATERIAL'); e = n.nodes.new('ShaderNodeEmission'); j = n.nodes.new('ShaderNodeCombineXYZ')
        for i, v in enumerate(rgb):
            if isinstance(v, str): a = n.nodes.new('ShaderNodeAttribute'); a.attribute_name = v; n.links.new(a.outputs['Fac'], j.inputs[i])
            else: j.inputs[i].default_value = v
        n.links.new(j.outputs[0], e.inputs[0]); n.links.new(e.outputs[0], o.inputs[0])
    for m in bpy.data.materials:
        k = m.name.split('.')[0]; tree = k in ('叶', '棕榈叶', '叶芯'); glow(m, *(('fx', 'fy', 1.) if k == '瀑布' else (0, 0, 0)) if MASK == 'fall' else (float(k == '水幕'),) * 3 if MASK == 'front' else (float(k == '水'), float(tree), float(k.startswith('旗') and k != '旗杆')))
    [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.type == 'LIGHT']; bg.inputs[1].default_value = 0; Y.max_bounces = 0
bpy.ops.render.render(write_still=True); print('出图', OUT)
