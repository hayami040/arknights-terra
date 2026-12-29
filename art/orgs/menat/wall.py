"""灰泥墙的起伏：在 Blender 里摆一块不平的灰泥板，右上角打一道窄光，正上方拍。不带颜色，只留明暗，网页和试做图再往上压颜料。
两件：plaster 整面灰泥（宽 2000 高 1200 个设计稿像素）；lip 壁画下沿崩掉的那一条（宽 2000 高 170，上沿往下 60 是壁画的底边）
用法：<Blender> -b --factory-startup --python art/orgs/menat/wall.py -- plaster|lip|tile 输出文件夹"""
import sys

import bpy
import numpy as np
from mathutils import Vector

kind, out = sys.argv[sys.argv.index('--') + 1:][:2]
W, H = {'plaster': (2000, 1200), 'lip': (2000, 170), 'tile': (720, 720)}[kind]      # tile 四边接得上，网页拿它铺满整面墙
STEP = 1.0 if kind == 'plaster' else .5
rng = np.random.default_rng({'plaster': 7, 'lip': 12, 'tile': 21}[kind])
nx, ny = int(W / STEP), int(H / STEP)


def noise(sx, sy, octaves=1, gain=.5):
    """平滑的随机起伏，sx、sy 是一个包大约多宽、多高（像素）。走频率那一边做，没有横平竖直的格子印"""
    fy, fx = np.fft.fftfreq(ny, STEP)[:, None], np.fft.rfftfreq(nx, STEP)[None]
    total = np.zeros((ny, nx))
    for o in range(octaves):
        k = 2 ** o
        g = np.fft.rfft2(rng.normal(size=(ny, nx))) * np.exp(-((fx * sx / k) ** 2 + (fy * sy / k) ** 2) * 6)
        g = np.fft.irfft2(g, s=(ny, nx))
        total += g / g.std() * gain ** o
    return total


yy, xx = np.mgrid[0:ny, 0:nx] * STEP
h = noise(300, 220, 3) * 1.5                                   # 抹得不平
h += noise(170, 12, 2) * .16 + noise(70, 50, 2) * .16          # 抹刀走过的长条
h += noise(7, 7, 2) * .17 + noise(3, 3) * .10 + rng.normal(size=(ny, nx)) * .05     # 沙粒
pits = noise(16, 14, 2)
h -= np.clip(pits - 3.1, 0, .6) * 2.6                          # 小坑
if kind == 'lip':
    def line(size, octaves=4, gain=.55):
        t = np.zeros(nx)
        for o in range(octaves):
            c = size / 2 ** o / STEP
            g = rng.normal(size=int(nx / c) + 3)
            x = np.arange(nx) / c
            i = x.astype(int)
            t += (g[i] * (1 - x + i) + g[i + 1] * (x - i)) * gain ** o
        return t
    h *= .55
    edge = 60 + np.clip(line(150), -1.4, 2.2) * 2.2 + line(9, 2) * .5      # 底边本来是直的，磨得有点毛
    for at, wide, deep in ((310, 80, 13), (860, 46, 9), (905, 24, 16), (1240, 120, 15), (1310, 40, 30), (1720, 60, 10)):   # 崩掉的几口
        d = np.abs(np.arange(nx) * STEP - at) / wide
        edge -= np.clip(np.clip(1 - d ** 2, 0, 1) ** .5 * deep * (1 + .22 * line(22, 3)), 0, 40)
    np.save(f'{out}/lip_edge.npy', edge)                                     # 上色时要知道颜料到哪为止
    under = yy - edge[None]
    h += np.where(under < 0, 4.6, 0)                                        # 颜料层厚出来的一截
    h += np.where((under >= 0) & (yy < 82), 2.0 + noise(220, 9, 2) * .28, 0)   # 底下一条石线脚
    for at, end, side in ((1322, 168, 24), (880, 140, -20), (300, 150, 12)):       # 往下裂开的缝
        t = np.clip((yy[:, 0] - 40) / (end - 40), 0, 1)
        path = at + side * t + sum(np.interp(yy[:, 0], np.linspace(0, H, k), rng.normal(size=k)) * a for k, a in ((6, 9), (15, 3.5), (45, 1.2)))
        w = 1.5 * (1 - t) + .25
        d = np.abs(xx - path[:, None])
        h -= np.where((yy > 40) & (yy < end), np.clip(1 - d / w[:, None], 0, 1) * 6, 0)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples, scene.cycles.use_denoising = 40, False
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    scene.cycles.device = 'GPU'
except Exception as error:
    print('用处理器渲', error)
mesh = bpy.data.meshes.new('墙')
co = np.stack([(xx - W / 2) / 100, (H / 2 - yy) / 100, h / 100], -1).reshape(-1, 3)
i = np.arange(nx * ny).reshape(ny, nx)
q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
mesh.vertices.add(len(co)); mesh.vertices.foreach_set('co', co.ravel().astype('f'))
mesh.loops.add(q.size); mesh.loops.foreach_set('vertex_index', q.ravel().astype('i'))
mesh.polygons.add(len(q)); mesh.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i'))
mesh.update(); mesh.shade_smooth()
wall = bpy.data.objects.new('墙', mesh)
scene.collection.objects.link(wall)
m = bpy.data.materials.new('灰泥'); m.use_nodes = True
b = m.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (.55, .55, .55, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = .1
mesh.materials.append(m)
sun = bpy.data.lights.new('光', 'SUN'); sun.energy, sun.angle = 3.0, .05
o = bpy.data.objects.new('光', sun)
o.rotation_euler = (Vector((0, 0, 0)) - Vector((1.6, 1.1, .75))).to_track_quat('-Z', 'Y').to_euler()      # 右上来，贴着墙面
scene.collection.objects.link(o)
world = bpy.data.worlds.new('天'); world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); world.node_tree.nodes['Background'].inputs[1].default_value = .42
scene.world = world
cam = bpy.data.cameras.new('镜头'); cam.type, cam.ortho_scale = 'ORTHO', W / 100
c = bpy.data.objects.new('镜头', cam); c.location = (0, 0, 10)
scene.collection.objects.link(c); scene.camera = c
scene.render.resolution_x, scene.render.resolution_y = int(W * (2 if kind == 'tile' else 1.5)), int(H * (2 if kind == 'tile' else 1.5))
scene.view_settings.view_transform = 'Raw'
scene.render.image_settings.file_format, scene.render.image_settings.color_mode, scene.render.image_settings.color_depth = 'PNG', 'BW', '16'
scene.render.filepath = f'{out}/{kind}.png'
bpy.ops.render.render(write_still=True)
