"""新汐斯塔的盒墙：一只只有厚度的彩印纸盒，照嘉年华 PV 0:40.95（正面）和 0:41.6（背面）。
用法（从 art/orgs/volcano/render.sh 进，会排队）：
  <Blender> -b --factory-startup --python art/orgs/volcano/boxes.py -- 布局.json 输出.png [--side front|back] [--w 2400] [--samples 64]
布局.json：{ cols, rows, ratio 一格宽比高, front: [[颜色名…]每行], back: [[…]] }。颜色名见 INK。
顺手写 输出.json：每只盒子朝外那一面四个角在图上的位置（0～1，左上起），网页照它摆头像和字。"""
import json, math, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector, noise
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index('--') + 1:]
def flag(name, normal):
    return type(normal)(argv[argv.index('--' + name) + 1]) if '--' + name in argv else normal
layout, out = json.load(open(argv[0])), argv[1]
side, width, samples = flag('side', 'front'), flag('w', 1600), flag('samples', 48)
C, R, W = layout['cols'], layout['rows'], layout['ratio']
GAP, DEEP, FAR = .052, .62, layout.get('far', 10.5)

# 墨色：是成图上要看到的颜色；光照过以后会偏，下面用 expo 一起校
INK = dict(red='#c94251', black='#302d30', matte='#322e30', cream='#f6efe2', yellow='#efb95c', teal='#74b8b0', pool='#3f918b', far='#2f7c77', deep='#1d5653')
def lin(h):
    return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples, scene.cycles.use_denoising = samples, True
scene.cycles.max_bounces, scene.cycles.diffuse_bounces, scene.cycles.glossy_bounces = 6, 4, 3
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = 'GPU'
except Exception as error: print('用处理器渲', error)
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x, scene.render.resolution_y = width, round(width * R / (C * W))
if layout.get('crop'):                              # 画面比整面墙大一圈时：四边各露出半只
    scene.render.resolution_y = round(width * layout['crop'][1] / (layout['crop'][0] * W))

mats = {}
def ink(name, edge=False):
    """印在卡纸上的一种颜色：深浅格子，外面一层亮膜，膜上有竖着的细褶"""
    key = (name, edge)
    if key in mats: return mats[key]
    m = bpy.data.materials.new(name + ('边' if edge else '')); m.use_nodes = True
    t = m.node_tree; N, L = t.nodes, t.links; b = N['Principled BSDF']
    base = lin(INK[name])
    pos = N.new('ShaderNodeTexCoord').outputs['Object']
    if edge: b.inputs['Base Color'].default_value = (*base, 1)
    else:
        ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = 1
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / .080,) * 3; mp.inputs['Location'].default_value = (.25, .25, .5)
        L.new(pos, mp.inputs[0]); L.new(mp.outputs[0], ck.inputs['Vector'])
        # 反光的地方格子更清楚：两种格子的亮膜粗细也不一样
        k = dict(black=.80, cream=.975, matte=1).get(name, .885)
        ck.inputs['Color1'].default_value = (*base, 1); ck.inputs['Color2'].default_value = (*(c * k for c in base), 1)
        L.new(ck.outputs['Color'], b.inputs['Base Color'])
        mr = N.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .30, .42
        L.new(ck.outputs['Fac'], mr.inputs['Value']); L.new(mr.outputs[0], b.inputs['Roughness'])
        if name != 'matte':                           # 反光里也看得见格子
            cw = N.new('ShaderNodeMapRange'); cw.inputs['To Min'].default_value, cw.inputs['To Max'].default_value = .62, 1; L.new(ck.outputs['Fac'], cw.inputs['Value']); L.new(cw.outputs[0], b.inputs['Coat Weight'])
    b.inputs['Specular IOR Level'].default_value = .5
    b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = (.0 if edge or name == 'matte' else 1), .075
    # 膜的褶：竖的细、横的长，只动亮膜
    mv = N.new('ShaderNodeMapping'); mv.inputs['Scale'].default_value = (2.6, .30, 1); info = N.new('ShaderNodeObjectInfo')
    add = N.new('ShaderNodeVectorMath'); L.new(pos, add.inputs[0]); L.new(info.outputs['Random'], add.inputs[1])
    L.new(add.outputs[0], mv.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value, nz.inputs['Scale'].default_value, nz.inputs['Roughness'].default_value = 5, 1, .62
    L.new(mv.outputs[0], nz.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .055, .05
    L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Coat Normal'])
    mats[key] = m; return m

SIDE = dict(red='black', black='red', matte='red', cream='red', yellow='red', teal='red', pool='red', far='red', deep='black')     # 侧面是另一种颜色：官方的黑盒、青绿盒翻过去露出红边
def box(c, r, name, seed):
    rng = np.random.default_rng(seed)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    w, h = W - GAP, 1 - GAP
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, v.co.z * DEEP))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.008, segments=3, profile=.5, affect='EDGES')
    bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > .3], cuts=14, use_grid_fill=True)
    bend = rng.normal(0, .0040, 6)
    for v in bm.verts:                                # 纸盒不是铁盒：面微微鼓，棱不是一条死直线
        x, y = v.co.x / (w / 2), v.co.y / (h / 2)
        if v.co.z > DEEP * .3: v.co.z += .006 * (1 - x * x) * (1 - y * y) + bend[0] * x + bend[1] * y
        v.co.y += (bend[2] * (1 - x * x) + bend[3] * x) * (1 if y > 0 else -1)
        v.co.x += (bend[4] * (1 - y * y) + bend[5] * y) * (1 if x > 0 else -1)
        v.co += .0022 * noise.noise_vector(v.co * 3.1 + Vector((seed, 0, 0)))
    me = bpy.data.meshes.new('盒'); bm.to_mesh(me); bm.free()
    me.materials.append(ink(name)); me.materials.append(ink(SIDE[name], True))
    for p in me.polygons: p.material_index, p.use_smooth = (0 if p.normal.z > .7 else 1), True
    o = bpy.data.objects.new('盒', me); scene.collection.objects.link(o)
    wn = o.modifiers.new('面平棱圆', 'WEIGHTED_NORMAL'); wn.weight, wn.mode = 100, 'FACE_AREA_WITH_ANGLE'
    o.location = ((c - (C - 1) / 2) * W + rng.normal(0, .004), ((R - 1) / 2 - r) + rng.normal(0, .010), -DEEP / 2 + rng.normal(0, .045))
    o.rotation_euler = (rng.normal(0, .011), rng.normal(0, .007), rng.normal(0, .0022))
    return o

table, quads = layout[side], {}
cells = [(c, r) for r in range(-1, R + 1) for c in range(-1, C + 1)]
objects = {}
for c, r in cells:                                    # 画面外多摆一圈，边上的缝和影子才真
    name = table[min(max(r, 0), R - 1)][min(max(c, 0), C - 1)]
    objects[c, r] = box(c, r, name, 1000 + (r + 1) * 40 + c + 1 + (500 if side == 'back' else 0))
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -DEEP - .3)); back = bpy.context.object
m = bpy.data.materials.new('墙后'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.004, .004, .005, 1); back.data.materials.append(m)

def lamp(x, y, z, w, h, power, aim=(0, 0, 0), seen=True, bars=False):
    d = bpy.data.lights.new('灯', 'AREA'); d.shape, d.size, d.size_y, d.energy = 'RECTANGLE', w, h, power; d.color = (1, .965, .91)
    o = bpy.data.objects.new('灯', d); o.location = (x, y, z)
    o.rotation_euler = (Vector(aim) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler(); o.visible_glossy = seen
    scene.collection.objects.link(o)
half = (layout['crop'][0] if layout.get('crop') else C) * W / 2
size = half / 4
lamp(-2.5 * size, 5.5 * size, 9 * size, 7 * size, 5 * size, 800 * size ** 2, seen=False)          # 主光：左上前方，大而软，只管颜色
lamp(3 * size, -2 * size, 10 * size, 9 * size, 7 * size, 230 * size ** 2, seen=False)
# 两边的窗：只在外侧两列盒子的亮膜上看得见。窗格是几块发光的板，中间留出窗棂
def pane(x, y, w, h, s, z):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z)); o = bpy.context.object; o.scale = (w, h, 1); o.rotation_euler = (math.pi, 0, 0)
    m = bpy.data.materials.new('窗'); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    e = n.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, .98, .95, 1); e.inputs[1].default_value = s
    m.node_tree.links.new(e.outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0]); o.data.materials.append(m)
    o.visible_diffuse = False; o.visible_camera = False
z = FAR * .92; k = 1 + z / FAR                        # 镜面反射：墙上 x 处映出的是 x*k 处的东西
for s in (-1, 1):
    for i, (a, b) in enumerate([(.86, .90), (.915, .96), (.975, 1.12)]):
        for y0, y1, p in [(-1.2, -.30, .55), (-.22, .10, .8), (.16, .95, 1.0)]:
            pane(s * half * k * (a + b) / 2, (layout['crop'][1] if layout.get('crop') else R) / 2 * k * (y0 + y1) / 2, half * k * (b - a), (layout['crop'][1] if layout.get('crop') else R) / 2 * k * (y1 - y0), 4.2 * p * (.5 if s < 0 else 1.) * (.55, .8, 1)[i], z)
world = bpy.data.worlds.new('天'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .66, 1); world.node_tree.nodes['Background'].inputs[1].default_value = .16

cam = bpy.data.objects.new('镜头', bpy.data.cameras.new('镜头')); scene.collection.objects.link(cam); scene.camera = cam
cam.location = (0, 0, FAR); cam.data.sensor_fit = 'HORIZONTAL'
show = layout['crop'][0] if layout.get('crop') else C
cam.data.angle = 2 * math.atan(show * W / 2 / FAR)
bpy.context.view_layer.update()
for (c, r), o in objects.items():
    if 0 <= c < C and 0 <= r < R:
        w, h = (W - GAP) / 2, (1 - GAP) / 2; q = []
        for x, y in ((-w, h), (w, h), (w, -h), (-w, -h)):
            p = world_to_camera_view(scene, cam, o.matrix_world @ Vector((x, y, DEEP / 2))); q.append([round(p.x, 5), round(1 - p.y, 5)])
        quads[f'{c},{r}'] = q
json.dump(quads, open(out.rsplit('.', 1)[0] + '.json', 'w'))
scene.render.filepath = out; scene.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True); print('出图', out)
