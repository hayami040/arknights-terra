"""黑牌上的暗纹：在 Blender 里把一张黑色薄膜揉皱，侧面打几条窄光，从正上方拍。
用法：<Blender> -b --factory-startup --python art/orgs/rhine/film.py -- 输出.png [种子]"""
import math
import sys

import bpy
import numpy as np

out, *rest = sys.argv[sys.argv.index('--') + 1:]
seed = int(rest[0]) if rest else 4
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = scene.render.resolution_y = 1400
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = 'GPU'
except Exception as error:
    print('用处理器渲', error)

# 膜：几片大的平面互相压着，交界处折出一条利落的边。每片是一个斜面，取最高的那一片
n = 700
rng = np.random.default_rng(seed)
u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))


def smooth(size, o=3):
    total = np.zeros_like(u)
    for i in range(o):
        k = rng.normal(size=(12, 2)) * size * 1.8 ** i
        p = rng.uniform(0, 6.28, 12)
        total += sum(np.sin(a * u + b * v + c) for (a, b), c in zip(k, p)) / 12 / 1.7 ** i
    return total


wu, wv = u + smooth(1.6) * .22, v + smooth(1.6) * .22
sheets = []
for _ in range(9):
    a = rng.uniform(0, 6.28)
    x, y = rng.uniform(-1.1, 1.1, 2)
    slope = rng.uniform(.10, .34)
    bend = rng.uniform(.05, .30)
    s = (wu - x) * math.cos(a) + (wv - y) * math.sin(a)
    t = -(wu - x) * math.sin(a) + (wv - y) * math.cos(a)
    sheets.append(-slope * np.abs(s) * np.where(s > 0, 1, .35) - bend * t * t * .3 + rng.uniform(-.05, .05))
stack = np.sort(np.array(sheets), 0)
h = stack[-1] + smooth(5, 3) * .010
mesh = bpy.data.meshes.new('膜')
co = np.stack([u, v, h], -1).reshape(-1, 3)
i = np.arange(n * n).reshape(n, n)
q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
mesh.from_pydata(co.tolist(), [], q.tolist())
mesh.shade_smooth()
film = bpy.data.objects.new('膜', mesh)
scene.collection.objects.link(film)
m = bpy.data.materials.new('黑膜')
m.use_nodes = True
b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.004, .006, .006, 1)
b.inputs['Roughness'].default_value = .34
b.inputs['Specular IOR Level'].default_value = .55
mesh.materials.append(m)


def strip(x, y, z, w, l, power, aim=(0, 0, 0)):
    from mathutils import Vector
    d = bpy.data.lights.new('灯', 'AREA')
    d.shape, d.size, d.size_y, d.energy = 'RECTANGLE', w, l, power
    o = bpy.data.objects.new('灯', d)
    o.location = (x, y, z)
    o.rotation_euler = (Vector(aim) - Vector((x, y, z))).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(o)


strip(-1.6, 2.6, 2.6, .5, 2.4, 60)
strip(2.8, -.6, 2.2, .3, 1.8, 30)
strip(-2.6, -2.0, 1.8, .3, 1.2, 14)
cam = bpy.data.cameras.new('镜头')
cam.type, cam.ortho_scale = 'ORTHO', 1.62
o = bpy.data.objects.new('镜头', cam)
o.location = (0, 0, 5)
scene.collection.objects.link(o)
scene.camera = o
scene.view_settings.view_transform = 'Standard'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
