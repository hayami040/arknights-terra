"""正对着拍的小零件：end 钢缆头（焊在牌子边上的耳、卸扣、鸡心环、铝套，朝右），clip 工牌的夹子，ring 黄带底下的三角环。用法：<Blender> -b --factory-startup --python art/orgs/blacksteel/small2.py -- 文件夹 哪一件"""
import math, pathlib, sys
import bpy
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); A = sys.argv[sys.argv.index('--') + 1:]; D, WHAT = A[:2]; bpy.ops.wm.read_factory_settings(use_empty=True)
import kit2 as K, props2 as P  # noqa: E402,E401
from kit2 import add, box, rod, tube  # noqa: E402
S = bpy.context.scene; P.materials(); n = K.N('nickel'); q = n.noise(K.P3(n, 9.), 5, .66); br = n.noise(n.vec(n.x * 260., n.y * 40., n.z * 7.), 3, .7); n.done(n.ramp(q * .7 + br * .3, (.35, '#8b8f91'), (.65, '#d3d6d6')), q * .18 + br * .10 + .10, 1., h=br, deep=.0006, edge=.010)
def light(at, w, h, p, c=(1, 1, 1)): d = bpy.data.lights.new('灯', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = w, h; d.energy = p; d.color = c; o = bpy.data.objects.new('灯', d); o.location = at; o.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); K.col.objects.link(o)
def shoot(w, h, px): c = bpy.data.cameras.new('镜'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('镜', c); o.location = (0, -12, 0); o.rotation_euler = (math.pi / 2, 0, 0); K.col.objects.link(o); S.camera = o; S.render.resolution_x, S.render.resolution_y = round(w * px), round(h * px); S.render.filepath = f'{D}/{WHAT}.png'; bpy.ops.render.render(write_still=True)
S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.film_transparent = True; S.render.image_settings.color_mode = 'RGBA'
try:
    q = bpy.context.preferences.addons['cycles'].preferences; q.compute_device_type = 'METAL'; q.get_devices()
    for d in q.devices: d.use = d.type == 'METAL'
    S.cycles.device = 'GPU'
except Exception as e: print('没有显卡', e)
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.4; S.world = bpy.data.worlds.new('天'); S.world.use_nodes = True; b = S.world.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .54, .54, 1); b.inputs[1].default_value = .30
light((-4, -6, 6), 3, 1.4, 700, (1, .95, .88)); light((5, -4, 2), 1, 4, 240, (.85, .97, .97)); light((0, -8, -5), 6, 2, 60)
if WHAT == 'end':          # 0 点在牌子边上，往右 1.9 长。1 = 成品 14 像素
    box('lug', -.95, -.55, -.10, .16, -.36, .36, .03); tube('lug', [(-.62, 0, -.20), (-.36, 0, -.20)] + [(-.36 + .20 * math.sin(math.pi * j / 10), 0, -.20 * math.cos(math.pi * j / 10)) for j in range(11)] + [(-.62, 0, .20)], .075, 12)          # 焊上去的耳
    k = -.18; tube('lug', [(k - .10, 0, 0)] + [(k + .16 + .24 * math.cos(math.pi - 2 * math.pi * j / 26) * (1.25 if math.cos(math.pi - 2 * math.pi * j / 26) > 0 else 1), .02, .20 * math.sin(math.pi - 2 * math.pi * j / 26)) for j in range(1, 27)], .060, 12)          # 鸡心环
    rod('lug', (.22, 0, 0), (.98, 0, 0), .165, 24); [rod('plate steel', (x, 0, 0), (x + .05, 0, 0), .172, 24) for x in (.38, .56, .74)]; rod('lug', (.98, 0, 0), (1.12, 0, 0), .165, 24, .10); shoot(2.4, .9, 110)
elif WHAT == 'clip':          # 1 = 成品 100 像素
    b.inputs[1].default_value = .10; m = K.glow('soft', '#ffffff', 1.); g = m.ramp((m.z / 9. + .5) + (m.x * .05), (.12, .02), (.36, .10), (.50, .95), (.60, .22), (.80, .60), (.96, .04)); m.link(g, m.b.inputs['Emission Color']); m.b.inputs['Emission Strength'].default_value = 1.5; o = add('soft', [(-9, -13, -7), (9, -13, -7), (9, -13, 7), (-9, -13, 7)], [(0, 1, 2, 3)]); o.visible_camera = False          # 镜头背后一幅明暗相间的亮幕，给镀镍的面映
    W = lambda x0, z0, x1, z1, y0, y1, m='nickel', bev=.018: box(m, x0, x1, y0, y1, z0, z1, bev)
    tube('nickel', [(-.19, 0, .40), (.19, 0, .40), (.19, 0, .53), (-.19, 0, .53)], .026, 14, loop=True); W(-.075, .30, .075, .46, -.05, .05); rod('nickel', (-.12, -.02, .30), (.12, -.02, .30), .055, 24)          # 上头的方环和转轴
    W(-.20, -.34, .20, .27, -.12, -.075, bev=.022); W(-.20, -.34, .20, .20, .02, .06); [W(-.155, z, .155, z + .030, -.142, -.115, bev=.012) for z in (.10, .16)]; add('nickel', [(-.20, -.12, -.30), (.20, -.12, -.30), (.20, -.15, -.40), (-.20, -.15, -.40), (-.20, -.06, -.30), (.20, -.06, -.30), (.20, -.09, -.41), (-.20, -.09, -.41)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)], .012); [W(-.19 + .076 * j, -.425, -.14 + .076 * j, -.385, -.15, -.09, bev=.006) for j in range(5)]          # 夹板、防滑的两道、咬口的齿
    P.bolt('nickel', Vector((0, -.12, -.08)), .001, .001); o = K.turned('nickel', (0, 0, 0), [(.085, 0), (.085, .02), (.070, .034), (.030, .040), (.0, .041)], 40); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -.118, -.10); shoot(.7, 1.2, 500)
elif WHAT == 'ring': tube('nickel', [(-.44, 0, .16), (.44, 0, .16), (.44, 0, .02), (.12, 0, -.20), (-.12, 0, -.20), (-.44, 0, .02)], .045, 14, loop=True); shoot(1.1, .6, 300)
