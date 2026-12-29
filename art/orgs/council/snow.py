"""雪地和雪里的家徽，Blender 渲染。用法：art/orgs/council/snow.sh wide|tall <家徽|-> [每 u 几个像素，正式 2] [采样]    产物 out/orgs/council/snow/render_<mode>_<家徽>.npz（线性亮度）
镜头是正交的，往下看、略微偏一点，坑壁才看得见；世界的 y 拉长了同样的比例，所以圆还是圆的。1 个单位 = 100u。"""
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
ROOT = pathlib.Path(__file__).resolve().parents[3]; A = sys.argv[sys.argv.index('--') + 1:]; mode, key, q, samples = A[0], A[1], float(A[2]), int(A[3]); OUT = ROOT / 'out/orgs/council/snow'; D = np.load(OUT / f'mesh_{mode}_{key}.npz'); K = {'wide': 1., 'tall': 210 / 380}[mode]
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection; TILT = math.radians(13); C, SN = math.cos(TILT), math.sin(TILT)
def mesh(name, v, f, n): 
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, n, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), n, np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); return me
FLOOR = {'browntail': (.535, .615, .69, 1)}                                                    # 松鼠那道缝和日光同向，影子落不进去，坑底压得更实、更暗，靠明暗分开
# ---------- 料子：光钻进去一点再出来，红的吃得多，所以透出来的是蓝的 ----------
def snow(name, unit, through=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = b.inputs; i['Base Color'].default_value = (.965, .972, .982, 1) if through > .3 else (.945, .960, .985, 1); i['Roughness'].default_value = .62; i['Specular IOR Level'].default_value = .25; i['Subsurface Weight'].default_value = 1 if through > .3 else 0; i['Subsurface Radius'].default_value = (.70, .88, 1.15); i['Subsurface Scale'].default_value = .015 * unit * through; i['Subsurface Anisotropy'].default_value = .35
    g = t.nodes.new('ShaderNodeNewGeometry'); h = None
    for f, d in ((75, .0075), (190, .0042), (430, .0020)):                                                      # 颗粒：大小三档
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = f / unit; n.inputs['Detail'].default_value = 2; t.links.new(g.outputs['Position'], n.inputs['Vector']); u = t.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = d * unit; u.inputs['Strength'].default_value = .8; t.links.new(n.outputs[0], u.inputs['Height'])
        if h: t.links.new(h.outputs[0], u.inputs['Normal'])
        h = u
    t.links.new(h.outputs[0], i['Normal'])
    if name == 'snow':                                                                                      # 坑底的雪压实了，比松雪暗一点、蓝一点
        a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'pit'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; t.links.new(a.outputs['Fac'], x.inputs[0]); x.inputs[6].default_value = i['Base Color'].default_value; x.inputs[7].default_value = FLOOR.get(key, (.80, .855, .915, 1)); t.links.new(x.outputs[2], i['Base Color'])
    return m
SNOW = snow('snow', K); BITS = [snow(f'bit{n}', K, f) for n, f in enumerate((.75, .45, .22))]                      # 雪块越小，光钻得越浅，不然小块会发黄发黑
xs, ys, z = D['xs'], D['ys'], D['z']; X, Y = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys); i = np.arange((ny - 1) * nx).reshape(ny - 1, nx)[:, :-1].ravel(); ground = mesh('ground', np.stack([X * .01, -Y * .01 / C, z * .01], -1).reshape(-1, 3), np.stack([i, i + nx, i + nx + 1, i + 1], -1), 4); ground.materials.append(SNOW); ground.attributes.new('pit', 'FLOAT', 'POINT').data.foreach_set('value', (D['pit'] if key != '-' else np.zeros(z.shape)).astype(np.float32).ravel()); col.objects.link(bpy.data.objects.new('ground', ground))
if key != '-':
    shapes = []
    for n, v in enumerate(D['shapes']): 
        for bit in BITS: me = mesh(f'clod{n}', v, D['faces'], 3); me.materials.append(bit); shapes.append(me)
    g = np.random.default_rng(5)
    for x, y, r, sink, inside, h in D['clods']:
        o = bpy.data.objects.new('c', shapes[g.integers(len(shapes) // 3) * 3 + (0 if r / K > 8 else 1 if r / K > 4.4 else 2)]); s = r * .01; o.location = (x * .01, -y * .01 / C, h * .01 + s * (.72 - sink * 1.35)); o.scale = (s,) * 3; o.rotation_euler = (g.uniform(-.5, .5), g.uniform(-.5, .5), g.uniform(0, 6.3)); col.objects.link(o)
# ---------- 光：左上低低的日头，加一片冷蓝的天 ----------
d = bpy.data.lights.new('sun', 'SUN'); d.energy = 4.7; d.color = (1, .945, .87); d.angle = math.radians(2.6); o = bpy.data.objects.new('sun', d); col.objects.link(o); e = math.radians(29); o.rotation_euler = Vector((.62 * math.cos(e), -.785 * math.cos(e), -math.sin(e))).to_track_quat('-Z', 'Y').to_euler()
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.50, .66, .90, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .56
# ---------- 镜头 ----------
x0, y0, w, h = D['rect']; c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); col.objects.link(cam); S.camera = cam; c.type = 'ORTHO'; c.ortho_scale = max(w, h) * .01; c.clip_end = 100; look = Vector((0, SN, -C)); centre = Vector(((x0 + w / 2) * .01, -(y0 + h / 2) * .01 / C, 0)); cam.location = centre - look * 30; cam.rotation_euler = look.to_track_quat('-Z', 'Y').to_euler()
r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = round(w * q), round(h * q); r.resolution_percentage = 100; y = S.cycles; y.samples = samples; y.use_denoising = True; y.max_bounces = 10; y.diffuse_bounces = 6; y.glossy_bounces = 2; y.seed = 4; y.sample_clamp_indirect = 8; y.use_adaptive_sampling = True; y.adaptive_threshold = .012; S.view_settings.view_transform = 'Raw' if 'Raw' in [k.name for k in S.view_settings.bl_rna.properties['view_transform'].enum_items] else S.view_settings.view_transform
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(k, 'use', True) for k in p.devices]; y.device = 'GPU'
except Exception as err: print('用处理器渲', err)
im = r.image_settings; im.file_format = 'OPEN_EXR'; im.color_mode = 'RGB'; im.color_depth = '32'; f = OUT / f'render_{mode}_{key}.exr'; r.filepath = str(f); bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio
b = oiio.ImageBuf(str(f)); np.savez(f.with_suffix('.npz'), colour=b.get_pixels(oiio.FLOAT)[..., :3].astype(np.float32), rect=D['rect']); print('出图', f, r.resolution_x, r.resolution_y)
