"""一块压在地图上的布，在 Blender 里只拍明暗：布是中灰的，颜色和花纹由 cloth_paint.py 印上去。
用法（经 cloth.sh 排队）：<Blender> -b --factory-startup --python art/orgs/acahualla/cloth.py -- 轮廓.png 输出前缀 种子
轮廓图白的是布；四周留了边给影子。出 <前缀>_light.png（布的明暗，中灰是没有起伏的地方）和 <前缀>_shadow.png（影子，黑的浓度）"""
import sys
import bpy
import numpy as np
from mathutils import Vector

mask_path, out, seed = sys.argv[sys.argv.index('--') + 1:][:3]
rng = np.random.default_rng(int(seed))
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.samples = 64; S.cycles.use_denoising = True
S.view_settings.view_transform = 'Standard'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    S.cycles.device = 'GPU'
except Exception as error: print('用处理器渲', error)
img = bpy.data.images.load(mask_path); W, H = img.size
S.render.resolution_x, S.render.resolution_y = W, H; S.render.film_transparent = True
px = np.array(img.pixels[:]).reshape(H, W, 4)[..., 0]                      # 第一行在下
unit = 1 / 300                                                            # 300 个图像素 = 1
NX, NY = W // 3, H // 3; xs, ys = np.meshgrid(np.linspace(0, W - 1, NX), np.linspace(0, H - 1, NY)); m = px[ys.astype(int), xs.astype(int)] > .5
box = np.argwhere(m); (y0, x0), (y1, x1) = box.min(0), box.max(0); u = (np.arange(NX)[None] - x0) / (x1 - x0) * 2 - 1; v = (np.arange(NY)[:, None] - y0) / (y1 - y0) * 2 - 1; asp = (x1 - x0) / (y1 - y0)
u, v = np.broadcast_to(u, m.shape), np.broadcast_to(v, m.shape); a, b = u * asp ** .5, v / asp ** .5


def wave(size, n=10):
    t = np.zeros(m.shape)
    for _ in range(n):
        k = rng.normal(size=2) * size; t += np.sin(a * k[0] + b * k[1] + rng.uniform(0, 6.28))
    return t / n ** .5


z = .035 + .024 * wave(2.0) + .005 * wave(6)                               # 摊不平的大起伏
for _ in range(3):                                                         # 几道斜的软褶，从边上往里走，越往里越平
    t = rng.uniform(0, 6.28); c, s = np.cos(t), np.sin(t); p = rng.uniform(-.55, .55); d = a * c + b * s - p - .10 * np.sin(3 * (-a * s + b * c) + rng.uniform(0, 6)); along = -a * s + b * c
    z += rng.uniform(.045, .075) * np.exp(-(d / rng.uniform(.06, .11)) ** 2) * np.clip(.5 + .9 * along * rng.choice((-1, 1)), 0, 1)
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):                        # 四角翘
    r = np.hypot((u - sx) * asp ** .5, (v - sy) / asp ** .5); z += rng.uniform(.05, .17) * np.clip(1 - r / rng.uniform(.38, .62), 0, 1) ** 2
z += .022 * np.clip(np.maximum(np.abs(u), np.abs(v)) - .82, 0, 1) / .18 * (1 + .8 * wave(3))
z = np.maximum(z, .006)
co = np.stack([xs * unit, ys * unit, z], -1).reshape(-1, 3); i = np.arange(NX * NY).reshape(NY, NX); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
me = bpy.data.meshes.new('布'); me.from_pydata(co.tolist(), [], q.tolist()); me.shade_smooth(); uv = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx)
uv.data.foreach_set('uv', np.stack([co[idx, 0] / unit / (W - 1), co[idx, 1] / unit / (H - 1)], -1).ravel())
cloth = bpy.data.objects.new('布', me); S.collection.objects.link(cloth)
mat = bpy.data.materials.new('布'); mat.use_nodes = True; N, L = mat.node_tree.nodes, mat.node_tree.links; bs = N['Principled BSDF']; bs.inputs['Base Color'].default_value = (.5, .5, .5, 1); bs.inputs['Roughness'].default_value = .95; bs.inputs['Specular IOR Level'].default_value = .1
t = N.new('ShaderNodeTexImage'); t.image = img; img.colorspace_settings.name = 'Non-Color'; L.new(t.outputs['Color'], bs.inputs['Alpha']); me.materials.append(mat)
floor = bpy.data.meshes.new('地'); X, Y = W * unit, H * unit; floor.from_pydata([(-9, -9, 0), (X + 9, -9, 0), (X + 9, Y + 9, 0), (-9, Y + 9, 0)], [], [(0, 1, 2, 3)]); ground = bpy.data.objects.new('地', floor); S.collection.objects.link(ground)
cam = bpy.data.cameras.new('机'); cam.type = 'ORTHO'; cam.ortho_scale = max(W, H) * unit; o = bpy.data.objects.new('机', cam); o.location = (X / 2, Y / 2, 5); S.collection.objects.link(o); S.camera = o
sun = bpy.data.lights.new('光', 'SUN'); sun.energy = 2.6; sun.angle = .10; o = bpy.data.objects.new('光', sun); o.rotation_euler = Vector((.62, -.55, -.62)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(o)
w = bpy.data.worlds.new('天'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .42
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '16'
ground.hide_render = True; S.render.filepath = out + '_light.png'; bpy.ops.render.render(write_still=True)
ground.hide_render = False; ground.is_shadow_catcher = True; cloth.visible_camera = False; S.render.filepath = out + '_shadow.png'; bpy.ops.render.render(write_still=True)
