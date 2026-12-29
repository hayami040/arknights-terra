"""旗：一块布左边三处绑在杆上，风从左边吹，模拟到绷直，从正前面拍。
用法（经 flag.sh）：<Blender> -b --factory-startup --python art/orgs/reunion/flag.py -- wide|tall 输出前缀 [--w 宽] [--frame 第几帧] [--test]
出 <前缀>_cloth.png（只有布，透明底）、<前缀>_pole.png（只有旗杆和绳，透明底）、<前缀>_shade.png（布换成中性灰，只剩明暗）"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; kind, out = a[:2]; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d
R = pathlib.Path(__file__).resolve().parents[3]; O = R / 'out/orgs/reunion'; F = json.load(open(O / f'{kind}.json')); W, H = (v / 900 for v in F['size'])          # 1 = 设计稿 900 像素
WIN = {'wide': (1530, 900), 'tall': (820, 1180)}[kind]; AT = {'wide': (30, 14), 'tall': (24, 14)}[kind]          # 整张图多大，布的左上角在哪
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 24 if '--test' in a else 96; S.cycles.use_denoising = True; S.view_settings.view_transform = 'Standard'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = True
    S.cycles.device = 'GPU'
except Exception as error: print('用处理器渲', error)
# 布：x 向右，z 向上，y 离镜头远近
NX, NY = (190, 112) if kind == 'wide' else (110, 162); u, v = np.meshgrid(np.linspace(0, 1, NX), np.linspace(0, 1, NY)); rng = np.random.default_rng(5); co = np.stack([u * W * .985, .020 * u * np.sin(u * 7 + v * 3.1) + .010 * u * np.sin(u * 15 - v * 8 + 1), -v * H], -1).reshape(-1, 3)
i = np.arange(NX * NY).reshape(NY, NX); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); me = bpy.data.meshes.new('旗'); me.from_pydata(co.tolist(), [], q.tolist()); uv = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); uv.data.foreach_set('uv', np.stack([u.ravel()[idx], 1 - v.ravel()[idx]], -1).ravel()); me.shade_smooth()
flag = bpy.data.objects.new('旗', me); S.collection.objects.link(flag); bpy.context.view_layer.objects.active = flag
g = flag.vertex_groups.new(name='绑'); TIES = (.016, .5, .984); hold = np.max([np.exp(-((v - t) / .011) ** 2) for t in TIES], 0) * np.exp(-(u / .006) ** 2)
for n, w in zip(i.ravel(), hold.ravel()):
    if w > .3: g.add([int(n)], 1., 'REPLACE')
c = flag.modifiers.new('布', 'CLOTH'); s = c.settings; s.quality = 7; s.mass = .22; s.tension_stiffness = s.compression_stiffness = 24; s.shear_stiffness = 9; s.bending_stiffness = 1.2; s.tension_damping = s.compression_damping = 8; s.shear_damping = 6; s.bending_damping = .8; s.air_damping = 1.2; s.vertex_group_mass = '绑'; s.pin_stiffness = 1; c.collision_settings.use_collision = False; s.effector_weights.gravity = opt('--gravity', .018)
wind = bpy.data.objects.new('风', None); S.collection.objects.link(wind); wind.rotation_euler = Vector((1, .13, .02)).to_track_quat('Z', 'Y').to_euler(); wind.location = (-2, -.3, -.5)
def field(o, kind_, strength, **k):
    bpy.context.view_layer.objects.active = o; [x.select_set(False) for x in S.objects]; o.select_set(True); bpy.ops.object.forcefield_toggle() if o.field is None or o.field.type == 'NONE' else None; o.field.type = kind_; o.field.strength = strength
    for n, x in k.items(): setattr(o.field, n, x)
field(wind, 'WIND', opt('--wind', 7.0), flow=.5, noise=.4); turb = bpy.data.objects.new('乱', None); S.collection.objects.link(turb); field(turb, 'TURBULENCE', opt('--turb', 1.3), size=.75, flow=.3, noise=.2)
reuse = '--reuse' in a          # 只改灯、颜色时不用重新模拟，用上回的形状
frame = 1 if reuse else opt('--frame', 120); S.frame_start, S.frame_end = 1, frame; c.point_cache.frame_end = max(2, frame)
for f in range(1, frame + 1): S.frame_set(f)
deps = bpy.context.evaluated_depsgraph_get(); e = flag.evaluated_get(deps).to_mesh(); P = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', P); P = P.reshape(NY, NX, 3); print('布停在', P.min((0, 1)).round(3), P.max((0, 1)).round(3))
flag.modifiers.remove(c)
# 把布按平铺的位置摆正（网页里名条、标志要对得上），只留起伏：前后全留，左右上下的挪动几乎不留
np.save(str(O / f'{kind}_raw.npy'), P) if not reuse else None; P = np.load(str(O / f'{kind}_raw.npy')) if reuse else P
flat = np.stack([u * W, np.zeros_like(u), -v * H], -1); keep = np.array([opt('--slip', .05), 1., opt('--slip', .05)]); P = flat + (P - flat) * keep; P[..., 1] *= opt('--deep', 1.7); np.save(str(O / f'{kind}_shape.npy'), P); me.vertices.foreach_set('co', P.ravel()); me.update()
m = flag.modifiers.new('细', 'SUBSURF'); m.levels = m.render_levels = 2
def cloth(name, grey=False, bare=''):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .88; b.inputs['Specular IOR Level'].default_value = .12; b.inputs['Sheen Weight'].default_value = 0 if grey else .10; b.inputs['Sheen Roughness'].default_value = .5
    def tex(f, data): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(O / f'{kind}_{f}.png')); t.interpolation = 'Cubic'; t.extension = 'EXTEND'; t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
    if grey: b.inputs['Base Color'].default_value = (.5, .5, .5, 1)
    else:
        L.new(tex('colour' + bare, 0).outputs[0], b.inputs['Base Color'])
    B = N.new('ShaderNodeBump'); B.inputs['Strength'].default_value = .35 if grey else 1; B.inputs['Distance'].default_value = .0042; L.new(tex('thick' + (bare or ('_bare' if grey else '')), 1).outputs[0], B.inputs['Height']); L.new(B.outputs[0], b.inputs['Normal'])
    # 透光：布薄，背后的光透过来一点
    tr = N.new('ShaderNodeBsdfTranslucent'); mix = N.new('ShaderNodeMixShader'); mix.inputs[0].default_value = .16
    if grey: tr.inputs[0].default_value = (.5, .5, .5, 1)
    else: L.new(N[[n.name for n in N if n.type == 'TEX_IMAGE'][0]].outputs[0], tr.inputs[0])
    L.new(b.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2]); clear = N.new('ShaderNodeBsdfTransparent'); end = N.new('ShaderNodeMixShader'); L.new(tex('cut', 1).outputs[0], end.inputs[0]); L.new(clear.outputs[0], end.inputs[1]); L.new(mix.outputs[0], end.inputs[2]); L.new(end.outputs[0], N['Material Output'].inputs['Surface']); return m
colour, grey = cloth('布'), cloth('灰', True); me.materials.append(colour)
# 旗杆和绳
def plain(name, rgb, rough, metal=0, bump=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if bump: n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 60; n.inputs['Detail'].default_value = 6; B = N.new('ShaderNodeBump'); B.inputs['Strength'].default_value = bump; B.inputs['Distance'].default_value = .002; L.new(n.outputs[0], B.inputs['Height']); L.new(B.outputs[0], b.inputs['Normal']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .42, .66; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*[c * .45 for c in rgb], 1), (*rgb, 1); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    return m
iron, rope = plain('铁', (.17, .175, .19), .42, .85, .5), plain('绳', (.56, .50, .40), .9); PX = -(AT[0] - 13) / 900 if kind == 'wide' else -(AT[0] - 11) / 900; rad = 7.5 / 900 if kind == 'wide' else 6.5 / 900
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=rad, depth=3, location=(PX, .004, -H / 2)); pole = bpy.context.object; pole.data.shade_smooth(); pole.data.materials.append(iron); hard = [pole]
for t in TIES:
    z = -t * H; edge = P[int(round(t * (NY - 1))), 0]
    for j, (dz, r2) in enumerate(((-.0075, .0025), (.0, .0026), (.0072, .0024))):          # 绕三圈，穿过布边上的扣眼
        cu = bpy.data.curves.new('绳', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r2; cu.bevel_resolution = 4; sp = cu.splines.new('NURBS'); far = edge[0] + .010 + .002 * j; pts = [(PX - rad - .003, 0, z + dz), (PX, -rad - .004, z + dz * .9 + .001), (PX + rad + .004, -rad * .8, z + dz * .6), (far, edge[1] - .004, z + dz * .35), (far + .003, edge[1], z + dz * .2), (far, edge[1] + .004, z - dz * .1), (PX + rad, rad + .004, z + dz * .5), (PX, rad + .006, z + dz)]
        sp.points.add(len(pts) - 1); [setattr(sp.points[n], 'co', (*x, 1)) for n, x in enumerate(pts)]; sp.use_cyclic_u = True; sp.order_u = 3; o = bpy.data.objects.new('绳', cu); S.collection.objects.link(o); cu.materials.append(rope); hard.append(o)
    for j, (dx, dz, L_) in enumerate(((.004, -.012, .040), (-.002, -.010, .030))):          # 两个绳头垂下来
        cu = bpy.data.curves.new('绳头', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0022; cu.bevel_resolution = 3; sp = cu.splines.new('NURBS'); pts = [(PX + .004, -rad - .004, z - .004), (PX + dx + .006, -rad - .008, z + dz), (PX + dx * 2 + .010, -rad - .007, z + dz - L_ * .5), (PX + dx * 3 + .012, -rad - .005, z + dz - L_)]; sp.points.add(3); [setattr(sp.points[n], 'co', (*x, 1)) for n, x in enumerate(pts)]; sp.use_endpoint_u = True; sp.order_u = 3; o = bpy.data.objects.new('绳头', cu); S.collection.objects.link(o); cu.materials.append(rope); hard.append(o)
# 镜头正对着布；光从左上方低低地扫过来，褶才立得起来
ww, wh = (v / 900 for v in WIN); cam = bpy.data.cameras.new('机'); cam.type = 'ORTHO'; cam.ortho_scale = max(ww, wh); o = bpy.data.objects.new('机', cam); o.location = (ww / 2 - AT[0] / 900, -4, -(wh / 2 - AT[1] / 900)); o.rotation_euler = (math.pi / 2, 0, 0); S.collection.objects.link(o); S.camera = o
def sun(d, e, angle, rgb=(1, 1, 1)): l = bpy.data.lights.new('光', 'SUN'); l.energy = e; l.angle = angle; l.color = rgb; o = bpy.data.objects.new('光', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
sun((.80, .52, -.50), 3.5, .10, (1, .97, .92)); sun((-.55, .75, .15), .45, .5, (.75, .85, 1)); sun((.2, -1, -.1), .8, .3, (1, .8, .6)); w = bpy.data.worlds.new('天'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.86, .92, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .46
width = opt('--w', 3060 if kind == 'wide' else 1640); S.render.resolution_x, S.render.resolution_y = width, round(width * WIN[1] / WIN[0]); S.render.film_transparent = True; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'
def shoot(n): S.render.filepath = f'{out}_{n}.png'; bpy.ops.render.render(write_still=True); print('出图', S.render.filepath)
for h in hard: h.visible_camera = False
shoot('cloth')
if '--test' not in a:
    me.materials[0] = cloth('光布', False, '_bare'); shoot('bare'); me.materials[0] = grey; shoot('shade'); me.materials[0] = colour
flag.visible_camera = False
for h in hard: h.visible_camera = True
shoot('pole')
