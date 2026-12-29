"""进门那一下：黄昏里真的钢梁，远处是工厂和碎片大厦。照 references/orgs/glasgow/Avg_55_i13_1.png 的构图和光，城用推进那座城的同一个模型。梁上没有人，只有一只酒瓶、一只红杯子。
画面 1600×1000 个单位；上弦的中线在 y=640、厚 77、往右抬 2.34°，和书上放大 1.35 倍的蜡笔梁叠得住，竖条才能一条条换过去。
用法：<Blender> -b --factory-startup --python art/orgs/glasgow/dusk.py -- [宽 3200] [采样 64]      入口是 dusk.sh；天和合成在 dusk_look.py
产物 out/orgs/glasgow/dusk/{city,front}.npz（线性，带透明）"""
import importlib, json, math, pathlib, random, sys
import bpy, numpy as np, OpenImageIO as oiio
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path[:0] = [str(ROOT / 'art'), str(ROOT / 'art/near/common'), str(ROOT / 'art/near/_glasgow')]; import kit as K, citykit  # noqa: E402
A = sys.argv[sys.argv.index('--') + 1:]; WIDE, SAMPLES = int(A[0]), int(A[1]); OUT = ROOT / 'out/orgs/glasgow/dusk'; OUT.mkdir(parents=True, exist_ok=True)


def start():
    s = K.reset('CYCLES', SAMPLES); s.cycles.adaptive_threshold = .01; r = s.render; r.film_transparent = True; r.resolution_x, r.resolution_y, r.resolution_percentage = WIDE, round(WIDE * .625), 100; return s


def sun(s, way, energy, colour, sky, sky_colour, wide=3):
    d = bpy.data.lights.new('太阳', 'SUN'); d.energy = energy; d.color = K.lin(colour); d.angle = math.radians(wide); o = K.link(bpy.data.objects.new('太阳', d)); o.rotation_euler = (-Vector(way)).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*K.lin(sky_colour), 1); b.inputs[1].default_value = sky


def shoot(s, name, **more):
    v = s.view_layers[0]; v.use_pass_z = True; f = s.render.image_settings
    if hasattr(f, 'media_type'): f.media_type = 'MULTI_LAYER_IMAGE'
    f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '16'; raw = OUT / f'{name}.exr'; s.render.filepath = str(raw); bpy.ops.render.render(write_still=True); q = oiio.ImageInput.open(str(raw)); got = {}; k = 0
    while q.seek_subimage(k, 0):
        n = q.spec().channelnames; a = q.read_image(k, 0, 0, len(n), 'float'); k += 1
        for i, c in enumerate(n): got[c] = a[..., i]
    q.close(); raw.unlink(); pick = lambda end: next(v for c, v in got.items() if c.endswith(end)); rgba = np.stack([pick(f'Combined.{c}') for c in 'RGBA'], -1).astype(np.float32); np.savez(OUT / f'{name}.npz', rgba=rgba, depth=pick('Depth.V' if any(c.endswith('Depth.V') for c in got) else 'Depth.Z').astype(np.float32), **more); print('出图', name, rgba.shape)


def city():
    """远处的城：和推进时同一个模型，站在城外西南边高一点的地方往里看"""
    s = start(); mod = importlib.import_module('city_londinium'); m = citykit.M(); mod.build(m)
    for k, (v, f) in m.d.items(): K.mesh(k, v, f, K.paint(k, mod.MAT[k][0], rough=mod.MAT[k][1], vary=.03, emit=mod.MAT[k][2] * 1.2), None)
    c = bpy.data.cameras.new('镜头'); e = K.link(bpy.data.objects.new('镜头', c)); e.location = (-1.24, -2.86, .39); c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(45); look = Vector((-.26, .0, .60)) - e.location; e.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler(); s.camera = e; c.clip_start = .01; bpy.context.view_layer.update()
    sun(s, (-.93, .18, .20), 5.2, '#ffb163', .55, '#c98a78'); stacks = [tuple(world_to_camera_view(s, e, Vector((x, y, z - mod.UP)))) for x, y, z in mod.STACKS]; shoot(s, 'city', stacks=np.array(stacks, np.float32))


def front():
    """跟前的钢梁。一个单位就是画面上一个单位；X 往右、Z 往上，画面中心是 (800, 500)"""
    s = start(); r = random.Random(5); tilt = math.radians(2.34); P = lambda x, y, d=0.: ((x - 800) * math.cos(tilt) + (y - 640) * math.sin(tilt), d, (x - 800) * math.sin(tilt) - (y - 640) * math.cos(tilt) + 500 - 640)          # x、y 顺着梁量，斜过来
    lit = K.paint('锈漆', '#b0683a', rough=.62, vary=.16, grain=.02, spec=.35); deep = K.paint('暗铁', '#5b4038', rough=.8, vary=.14, grain=.03); back = K.paint('后铁', '#3f3133', rough=.9, vary=.1, grain=.03); plate = K.paint('牌', '#d98a2c', rough=.6, vary=.14, grain=.012)
    web = K._nodes('腹板'); mt, nt, b, _ = web; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(OUT / 'rust.png')); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .68; u = nt.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = 1.6; h = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t.outputs[0], h.inputs[0]); nt.links.new(h.outputs[0], u.inputs['Height']); nt.links.new(u.outputs[0], b.inputs['Normal'])

    def bar(x0, y0, x1, y1, wide, d0, d1, mat):
        a, b_ = Vector(P(x0, y0)), Vector(P(x1, y1)); v = b_ - a; L = v.length; o = K.box('杆', (L, d1 - d0, wide), (a + b_) / 2 + Vector((0, (d0 + d1) / 2, 0)), mat, 1.6); o.rotation_euler = (0, -math.atan2(v.z, v.x), 0); return o
    far = (-80, 1680)
    v = [P(far[0], 606, -4), P(far[1], 606, -4), P(far[1], 674, -4), P(far[0], 674, -4)]; K.mesh('腹板', v, [(3, 2, 1, 0)], mt, None, [(0, 1), (1, 1), (1, 0), (0, 0)])
    bar(far[0], 606, far[1], 606, 9, -30, 60, lit); bar(far[0], 674, far[1], 674, 9, -30, 60, lit); bar(far[0], 640, far[1], 640, 60, -2, 10, deep)          # 上弦：两片翼缘夹着腹板
    for d, mat in ((0, None), (330, back)):
        for i, x in enumerate(range(48 if not d else 170, 1680, 252)):
            bar(x, 676, x, 1090, 24 if not d else 20, d - 8, d + 14, mat or lit); bar(x - 9, 676, x - 9, 1090, 5, d - 26, d - 6, mat or lit)
            if not d:
                for q in (-1, 1):                                                                      # 节点板和铆钉
                    o = bar(x - 40, 692, x + 40, 692, 34, -14, -8, lit)
                for n in range(6): K.ball('铆', 3.4, P(x - 30 + 12 * n, 688, -15), lit, (1, .6, 1), 2); K.ball('铆', 3.4, P(x - 30 + 12 * n, 700, -15), lit, (1, .6, 1), 2)
            for a, c, y0, y1 in ((x, x + 252, 690, 792), (x + 252, x, 690, 792), (x, x + 252, 852, 1090), (x + 252, x, 852, 1090)): bar(a, y0, c, y1, 15, d + 16, d + 26, mat or deep)
        bar(far[0], 806, far[1], 806, 8, d - 14, d + 40, mat or deep); bar(far[0], 846, far[1], 846, 8, d - 14, d + 40, mat or deep); bar(far[0], 826, far[1], 826, 36, d, d + 10, mat or deep)
    for i in range(0, 1700, 63): K.ball('铆', 3.0, P(i, 616, -6), lit, (1, .6, 1), 2); K.ball('铆', 3.0, P(i + 20, 664, -6), lit, (1, .6, 1), 2)
    bar(312, 906, 792, 900, 92, -40, -30, plate); [K.ball('铆', 4, P(x, y, -42), deep, (1, .6, 1), 2) for x in (328, 776) for y in (872, 936)]
    # 瓶子和杯子，站在上弦的上翼缘上
    glass = K.paint('瓶', '#2b2a22', rough=.18, vary=.05, spec=.7, coat=.6); red = K.paint('杯', '#c23a2a', rough=.4, vary=.05, coat=.3); stand = lambda x: Vector(P(x, 601, 14)); q = stand(1322); K.lathe('瓶', [(0, 0), (15, 0), (16, 3), (16, 44), (13, 52), (6.5, 62), (5.6, 76), (7, 77), (7, 82), (0, 82)], glass, 48, q); q = stand(1401); K.lathe('杯', [(0, 0), (17, 0), (18, 2), (21.5, 47), (22, 49), (20.5, 49), (17, 4), (0, 4)], red, 48, q)
    c = bpy.data.cameras.new('镜头'); e = K.link(bpy.data.objects.new('镜头', c)); e.location = (0, -5200, -60); c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(800 / 5200); c.shift_y = 60 / 1600; e.rotation_euler = (math.radians(90), 0, 0); s.camera = e; c.clip_end = 20000
    sun(s, (-.80, -.50, .34), 6.4, '#ffb054', .55, '#8f86a8', 2); shoot(s, 'front')


city(); front()
