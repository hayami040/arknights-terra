"""给 fields.py 出的“地形图”拍照：每个格点真的有高低，光、阴影、反光都是算出来的，不是画的。从正上方拍，底透明。
用法（经 shoot.sh 排队）：shoot.py -- <清单.json> [第几张]
清单：{"light": {...}, "jobs": [{"npz": 地形, "out": 图, "px": 像素, "samples": 96, "only": 不写就是全部；"diffuse" 不要反光；"shadow" 只要落在平地上的影子}]}
光：主光从屏幕左上来（方位 130°，y 朝上），另有一条长灯只给釉面照出一道柔光。平着的陶面拍出来正好等于它自己的颜色。"""
import json, math, sys
import bpy
import numpy as np

ARGS = sys.argv[sys.argv.index('--') + 1:]
plan = json.load(open(ARGS[0]))
if len(ARGS) > 1: plan['jobs'] = [plan['jobs'][int(ARGS[1])]]          # 只拍第几张
E, THICK = 1.1, .11
light = {'az': 130, 'el': 40, 'key': .84, 'sky': .22, 'soft': 7, 'sheen': 8.0, 'sheen_el': 75, 'sheen_size': [.95, 4.5]} | plan.get('light', {})

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = .006
s.cycles.max_bounces = 5
s.cycles.transparent_max_bounces = 12
s.cycles.filter_width = 1.1
s.render.film_transparent = True
s.view_settings.view_transform = 'Standard'
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.render.image_settings.color_depth = '16'
try:
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'
    p.get_devices()
    for d in p.devices: d.use = True
    s.cycles.device = 'GPU'
except Exception as e: print('用处理器', e)

c = bpy.data.cameras.new('镜头')
c.type = 'ORTHO'
c.ortho_scale = 2 * E
camera = bpy.data.objects.new('镜头', c)
camera.location = (0, 0, 10)
s.collection.objects.link(camera)
s.camera = camera


def aim(o, az, el, far=8):
    a, h = math.radians(az), math.radians(el)
    o.location = (far * math.cos(h) * math.cos(a), far * math.cos(h) * math.sin(a), far * math.sin(h))
    o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()


sun = bpy.data.lights.new('主光', 'SUN')
sun.energy = light['key'] * math.pi / math.sin(math.radians(light['el']))
sun.angle = math.radians(light['soft'])
sun.color = (1, .97, .92)
sun_o = bpy.data.objects.new('主光', sun)
s.collection.objects.link(sun_o)
aim(sun_o, light['az'], light['el'])
card = bpy.data.lights.new('长灯', 'AREA')
card.shape = 'RECTANGLE'
card.size, card.size_y = light['sheen_size']
card.energy = light['sheen'] * math.pi * card.size * card.size_y
card.color = (1, .98, .95)
card_o = bpy.data.objects.new('长灯', card)
s.collection.objects.link(card_o)
aim(card_o, light['az'], light['sheen_el'])
card_o.visible_diffuse = False
card_o.visible_camera = False
w = bpy.data.worlds.new('天')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.95, .99, 1.06, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = light['sky']
s.world = w


def picture(name, a):
    """把一张数字图放进 Blender，按数值用，不当颜色转"""
    n = a.shape[0]
    im = bpy.data.images.new(name, n, n, alpha=True, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    q = np.ones((n, n, 4), np.float32)
    if a.ndim == 3: q[..., :3] = a[::-1]
    else: q[..., :3] = a[::-1, :, None]
    im.pixels.foreach_set(q.ravel())
    im.update()
    return im


def soften(a, sigma):
    k = np.exp(-.5 * (np.arange(-int(3 * sigma), int(3 * sigma) + 1) / sigma) ** 2).astype(np.float32)
    k /= k.sum()
    pad = len(k) // 2
    for _ in range(2):
        wide = np.pad(np.maximum(a, -THICK), ((pad, pad), (0, 0)), mode='edge')
        a = sum(w * wide[i:i + a.shape[0]] for i, w in enumerate(k)).T
    return a


def solid(field, mesh_n):
    """地形铺成网：格点按高度抬起来，陶片外面的格子不要"""
    z, cover = field['z'], field['cover']
    n = z.shape[0]
    step = max(1, n // mesh_n)
    coarse = soften(z, 1.4 * step) if step > 1 else z          # 网比图粗时，网只管大的起伏，细处全交给凹凸贴图；不先抹一下，釉边会闪出锯齿
    zz = coarse[step // 2::step, step // 2::step]
    keep = cover[step // 2::step, step // 2::step] > -.012
    m = zz.shape[0]
    if step > 1:                                           # 网比地形粗：漏掉的细处交给凹凸贴图
        at = np.clip((np.arange(n) - step // 2) / step, 0, m - 1)
        i0 = np.minimum(at.astype(int), m - 2)
        f = (at - i0).astype(np.float32)
        rows = zz[i0] * (1 - f)[:, None] + zz[i0 + 1] * f[:, None]
        field['fine'] = np.clip(z - (rows[:, i0] * (1 - f) + rows[:, i0 + 1] * f), -.012, .012)
    a = ((np.arange(m) * step + step // 2 + .5) / n * 2 * E - E).astype(np.float32)
    X, Y = np.meshgrid(a, -a)
    co = np.stack([X, Y, np.maximum(zz, -THICK)], -1).reshape(-1, 3).astype(np.float32)
    q = keep[:-1, :-1] & keep[1:, :-1] & keep[:-1, 1:] & keep[1:, 1:]
    i = np.arange(m * m).reshape(m, m)
    quads = np.stack([i[1:, :-1][q], i[1:, 1:][q], i[:-1, 1:][q], i[:-1, :-1][q]], -1).astype(np.int32)
    used, back = np.unique(quads, return_inverse=True)
    co, quads = co[used], back.reshape(quads.shape).astype(np.int32)
    me = bpy.data.meshes.new('陶片')
    me.vertices.add(len(co))
    me.vertices.foreach_set('co', co.ravel())
    me.loops.add(quads.size)
    me.loops.foreach_set('vertex_index', quads.ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set('loop_start', np.arange(0, quads.size, 4, dtype=np.int32))
    uv = me.uv_layers.new()
    p = co[quads.ravel()]
    uv.data.foreach_set('uv', np.stack([(p[:, 0] + E) / (2 * E), (p[:, 1] + E) / (2 * E)], -1).astype(np.float32).ravel())
    me.update(calc_edges=True)
    me.shade_smooth()
    o = bpy.data.objects.new('陶片', me)
    s.collection.objects.link(o)
    return o


def edge_wall(field):
    """陶片的侧面和底：影子要靠它，不然光会从片子底下漏过去"""
    cover = field['cover']
    n = cover.shape[0]
    K = 1440
    V, F = [], []
    for sign in (1, -1):                                   # 外沿、中孔
        loop = []
        for i in range(K):
            t = 2 * math.pi * i / K
            r = np.arange(.12, 1.08, .0015) if sign < 0 else np.arange(1.08, .3, -.0015)
            x, y = ((r * math.cos(t) + E) / (2 * E) * n).astype(int), ((r * math.sin(t) + E) / (2 * E) * n).astype(int)
            hit = np.nonzero(cover[y, x] > 0)[0]
            if sign < 0 and cover[n // 2, n // 2] > 0: break
            loop.append(float(r[hit[0]]) if len(hit) else .5)
        if not loop: continue
        at = len(V)
        for i, r in enumerate(loop):
            t = 2 * math.pi * i / K
            V += [(r * math.cos(t), -r * math.sin(t), -.012), (r * math.cos(t), -r * math.sin(t), -THICK)]
        F += [(at + 2 * i, at + 2 * i + 1, at + 2 * ((i + 1) % K) + 1, at + 2 * ((i + 1) % K)) for i in range(K)]
        if sign > 0: outer = at
        else: F += [(outer + 2 * i + q, outer + 2 * ((i + 1) % K) + q, at + 2 * ((i + 1) % K) + q, at + 2 * i + q) for i in range(K) for q in (0, 1)]
    if len(V) == 2 * K: F += [tuple(range(0, 2 * K, 2)), tuple(range(1, 2 * K, 2))]
    me = bpy.data.meshes.new('侧面')
    me.from_pydata(V, [], F)
    o = bpy.data.objects.new('侧面', me)
    s.collection.objects.link(o)
    return o


def material(field, matte):
    m = bpy.data.materials.new('陶')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    out = N['Material Output']
    def tex(name, how='Cubic'):
        t = N.new('ShaderNodeTexImage')
        t.image = picture(name, field[name])
        t.interpolation = how
        t.extension = 'EXTEND'
        return t.outputs[0]
    L.new(tex('colour'), b.inputs['Base Color'])
    if matte:
        b.inputs['Specular IOR Level'].default_value = 0
        b.inputs['Roughness'].default_value = 1
    else:
        L.new(tex('rough'), b.inputs['Roughness'])
        g = N.new('ShaderNodeMapRange')
        g.inputs['To Min'].default_value, g.inputs['To Max'].default_value = .18, .62
        L.new(tex('gloss'), g.inputs['Value'])
        L.new(g.outputs[0], b.inputs['Specular IOR Level'])
    if 'fine' in field:
        bump = N.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value = 1
        bump.inputs['Distance'].default_value = 1
        L.new(tex('fine'), bump.inputs['Height'])
        L.new(bump.outputs[0], b.inputs['Normal'])
    cut = N.new('ShaderNodeMath')
    cut.operation = 'GREATER_THAN'
    cut.inputs[1].default_value = 0
    L.new(tex('cover', 'Linear'), cut.inputs[0])
    hole, blend = N.new('ShaderNodeBsdfTransparent'), N.new('ShaderNodeMixShader')
    L.new(cut.outputs[0], blend.inputs[0])
    L.new(hole.outputs[0], blend.inputs[1])
    L.new(b.outputs[0], blend.inputs[2])
    L.new(blend.outputs[0], out.inputs['Surface'])
    return m


for job in plan['jobs']:
    with np.load(job['npz']) as f: field = {k: f[k].astype(np.float32) for k in f.files}
    if job.get('only') == 'shadow':
        made = [edge_wall(field)]
        made[0].visible_camera = False
        bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -THICK - .001))
        plane = bpy.context.object
        plane.is_shadow_catcher = True
        made.append(plane)
        aim(sun_o, light['az'], light.get('shadow_el', 46))
    else:
        made = [solid(field, job.get('mesh', 1024))]
        made[0].data.materials.append(material(field, job.get('only') == 'diffuse'))
        aim(sun_o, light['az'], light['el'])
    s.cycles.samples = job.get('samples', 96)
    s.render.resolution_x = s.render.resolution_y = job['px']
    s.render.filepath = job['out']
    if job.get('crop'):                                    # 只拍一小块看看：[左, 上, 右, 下]，单位是陶片半径
        x0, y0, x1, y1 = [(v + E) / (2 * E) for v in job['crop']]
        s.render.use_border = s.render.use_crop_to_border = True
        s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x0, x1, 1 - y1, 1 - y0
    bpy.ops.render.render(write_still=True)
    print('出图', job['out'], flush=True)
    for o in made:
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.name != 'Render Result': bpy.data.images.remove(im)
