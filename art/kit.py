"""首页教室的公用工具（Blender 5.3，Cycles）。单位是米，Z 朝上，教室里 X 往右、-Y 朝观众。
物件和教室都用这里的材质和造型函数，画出来才像同一个人画的。颜色一律写 '#rrggbb'（看到的颜色），函数里换算。"""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler, noise

# ---------- 颜色 ----------
def lin(h):
    if not isinstance(h, str): return tuple(h[:3])
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

# ---------- 场景 ----------
def reset(engine='CYCLES', samples=96):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = engine
    if engine == 'CYCLES':
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = d.type == 'METAL'
        c = s.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
        c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 8; c.diffuse_bounces = 5; c.transparent_max_bounces = 16
        c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.view_settings.view_transform = 'Standard'
    return s

def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o

def group(name, objs, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    """把几件归到一个空物体下面，返回它。rot 用度数"""
    e = bpy.data.objects.new(name, None); link(e)
    for o in objs:
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = [math.radians(a) for a in rot]; e.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return e

def family(root):
    out = [root]
    for c in root.children: out += family(c)
    return out

# ---------- 材质 ----------
def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    return m, nt, b, out

def _shuffle(nt, mp):
    i = nt.nodes.new('ShaderNodeObjectInfo'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[0].default_value = (13.7, 7.9, 21.3); nt.links.new(i.outputs['Random'], v.inputs['Scale']); nt.links.new(v.outputs[0], mp.inputs['Location'])

def _varied(nt, colour, vary, grain, stretch=(1, 1, 1), coord='Object'):
    """颜料一样深浅不匀的底色：大块慢变化加一点细碎的"""
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(tc.outputs[coord], mp.inputs[0]); _shuffle(nt, mp)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = grain; n.inputs['Detail'].default_value = 5; n.inputs['Roughness'].default_value = .6; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - vary; r.inputs['To Max'].default_value = 1 + vary; nt.links.new(n.outputs[0], r.inputs[0])
    v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; nt.links.new(r.outputs[0], v.inputs['Scale'])
    if isinstance(colour, bpy.types.NodeSocket): nt.links.new(colour, v.inputs[0])
    else: v.inputs[0].default_value = lin(colour)
    return v.outputs[0]

def paint(name, colour, rough=.75, vary=.06, grain=5, spec=.35, sheen=0, metal=0, sub=0, emit=0, alpha=1, coat=0):
    """最常用：一种颜色，像颜料刷的。rough 越小越亮；sheen 布料绒毛；sub 透光（米饭、皮肤、蜡）；emit 自发光"""
    m, nt, b, _ = _nodes(name); nt.links.new(_varied(nt, colour, vary, grain), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Metallic'].default_value = metal
    b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Coat Weight'].default_value = coat; b.inputs['Alpha'].default_value = alpha
    if sub: b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.02, .012, .008)
    if emit: b.inputs['Emission Color'].default_value = (*lin(colour), 1); b.inputs['Emission Strength'].default_value = emit
    return m

def wood(name, light, dark, rough=.5, along='x', ring=9, spec=.4, contrast=1.0):
    """木头：顺着 along 方向拉长的纹理，两种颜色之间过渡"""
    m, nt, b, _ = _nodes(name); s = {'x': (.35, 6, 6), 'y': (6, .35, 6), 'z': (6, 6, .35)}[along]
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = s; nt.links.new(tc.outputs['Object'], mp.inputs[0]); _shuffle(nt, mp)
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = ring; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .62; n.inputs['Distortion'].default_value = .5; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .5 - .16 / contrast; r.color_ramp.elements[1].position = .5 + .16 / contrast
    r.color_ramp.elements[0].color = (*lin(dark), 1); r.color_ramp.elements[1].color = (*lin(light), 1); nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    return m

def glow(name, colour, strength=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(colour), 1); e.inputs[1].default_value = strength; nt.links.new(e.outputs[0], o.inputs[0]); return m

def sheer(name, colour, through=.55, holes=.12):
    """薄窗帘：一部分光透过来，一点点直接看穿"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    o = N('ShaderNodeOutputMaterial'); d = N('ShaderNodeBsdfDiffuse'); t = N('ShaderNodeBsdfTranslucent'); h = N('ShaderNodeBsdfTransparent'); a = N('ShaderNodeMixShader'); b = N('ShaderNodeMixShader')
    d.inputs[0].default_value = t.inputs[0].default_value = (*lin(colour), 1); a.inputs[0].default_value = through; b.inputs[0].default_value = holes
    nt.links.new(d.outputs[0], a.inputs[1]); nt.links.new(t.outputs[0], a.inputs[2]); nt.links.new(a.outputs[0], b.inputs[1]); nt.links.new(h.outputs[0], b.inputs[2]); nt.links.new(b.outputs[0], o.inputs[0]); return m

def cellophane(name, tint='#f2fbff', body=.10, gloss=.12):
    """透明包装纸：基本看穿，带一点颜色和反光"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    o = N('ShaderNodeOutputMaterial'); h = N('ShaderNodeBsdfTransparent'); d = N('ShaderNodeBsdfDiffuse'); g = N('ShaderNodeBsdfGlossy'); a = N('ShaderNodeMixShader'); b = N('ShaderNodeMixShader'); f = N('ShaderNodeLayerWeight'); r = N('ShaderNodeMapRange')
    d.inputs[0].default_value = (*lin(tint), 1); g.inputs['Roughness'].default_value = gloss; h.inputs[0].default_value = (*lin(tint), 1); a.inputs[0].default_value = body; f.inputs[0].default_value = .35; r.inputs['To Min'].default_value = .05; r.inputs['To Max'].default_value = .75
    nt.links.new(h.outputs[0], a.inputs[1]); nt.links.new(d.outputs[0], a.inputs[2]); nt.links.new(f.outputs['Facing'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[0]); nt.links.new(a.outputs[0], b.inputs[1]); nt.links.new(g.outputs[0], b.inputs[2]); nt.links.new(b.outputs[0], o.inputs[0]); return m

def picture(name, path, rough=.85):
    """贴一张图（书法、名牌、画）。物体要有 UV：plane() 自带"""
    m, nt, b, _ = _nodes(name); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(t.outputs[0], b.inputs['Base Color']); nt.links.new(t.outputs[1], b.inputs['Alpha']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .2; return m

# ---------- 造型 ----------
def _obj(name, me, mat, smooth=None):
    o = link(bpy.data.objects.new(name, me))
    if mat: me.materials.append(mat)
    if smooth is not None: shade(o, smooth)
    return o

def shade(o, angle=40):
    """圆的地方平滑，折角保留"""
    me = o.data
    if hasattr(me, 'shade_smooth'): me.shade_smooth()
    if angle < 180 and hasattr(me, 'set_sharp_from_angle'): me.set_sharp_from_angle(angle=math.radians(angle))
    return o

def bevel(o, w=.004, seg=3, angle=35):
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(angle); b.harden_normals = False; return o

def subdiv(o, n=2): m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = n; return o
def solid(o, t=.002, off=0): m = o.modifiers.new('solid', 'SOLIDIFY'); m.thickness = t; m.offset = off; return o

def box(name, size, loc, mat, round=.004, rot=(0, 0, 0), seg=3):
    """方块。loc 是中心"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts); bm.to_mesh(me); bm.free()
    o = _obj(name, me, mat); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    if round: bevel(o, min(round, min(size) * .45), seg); shade(o, 50)
    return o

def mesh(name, verts, faces, mat, smooth=40, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata([Vector(v) for v in verts], [], faces); me.update()
    if uvs:
        l = me.uv_layers.new(name='UV')
        for f in me.polygons:
            for li in f.loop_indices: l.data[li].uv = uvs[me.loops[li].vertex_index]
    return _obj(name, me, mat, smooth)

def lathe(name, profile, mat, seg=64, loc=(0, 0, 0), smooth=50, squash=1):
    """旋转体（杯子、花盆、针插）：profile 是 [(半径, 高), …]，从下往上。squash 压扁 Y"""
    v, f = [], []; n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in profile: v.append((r * math.cos(a), r * math.sin(a) * squash, z))
    for i in range(seg):
        for j in range(n - 1):
            a, b = i * n + j, ((i + 1) % seg) * n + j; f.append((a, b, b + 1, a + 1))
    o = mesh(name, v, f, mat, smooth); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); shade(o, smooth); o.location = loc; return o

def tube(name, pts, r, mat, smooth=True, closed=False, taper=None, res=12, flat=None):
    """管子、绳子、缎带、铁丝。pts 是经过的点；taper 是每个点的粗细倍数；flat=(宽, 厚) 时是扁带子"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.resolution_u = res; c.use_fill_caps = True
    if flat:
        p = bpy.data.curves.new(name + '-截面', 'CURVE'); p.dimensions = '2D'; sp = p.splines.new('POLY'); w, t = flat[0] / 2, flat[1] / 2; sp.points.add(3)
        for q, xy in zip(sp.points, ((-w, -t), (w, -t), (w, t), (-w, t))): q.co = (*xy, 0, 1)
        sp.use_cyclic_u = True; po = bpy.data.objects.new(name + '-截面', p); link(po); po.hide_render = po.hide_viewport = True; c.bevel_mode = 'OBJECT'; c.bevel_object = po
    else: c.bevel_depth = r; c.bevel_resolution = 5
    s = c.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        s.bezier_points.add(len(pts) - 1)
        for i, (b, q) in enumerate(zip(s.bezier_points, pts)): b.co = q; b.handle_left_type = b.handle_right_type = 'AUTO'; b.radius = taper[i] if taper else 1
    else:
        s.points.add(len(pts) - 1)
        for i, (b, q) in enumerate(zip(s.points, pts)): b.co = (*q, 1); b.radius = taper[i] if taper else 1
    s.use_cyclic_u = closed; o = link(bpy.data.objects.new(name, c))
    if mat: c.materials.append(mat)
    return o

def ball(name, r, loc, mat, scale=(1, 1, 1), sub=4):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bm.to_mesh(me); bm.free(); o = _obj(name, me, mat, 180); o.location = loc; o.scale = scale; return o

def plane(name, w, h, loc, mat, rot=(0, 0, 0), nx=1, ny=1, bend=None):
    """一张纸、一块布：立着的，正面朝观众（-Y）。bend(u, v) 返回往外拱多少米。带 UV"""
    v, f, uv = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, t = i / nx, j / ny; v.append(((u - .5) * w, -(bend(u, t) if bend else 0), (t - .5) * h)); uv.append((u, t))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = mesh(name, v, f, mat, 180, uv); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; return o

def blob(name, parts, mat, res=.006, thresh=.6):
    """几个球揉成一团（饭团、面团、西兰花）：parts 是 [(x, y, z, 半径), …]"""
    m = bpy.data.metaballs.new(name); m.resolution = m.render_resolution = res; m.threshold = thresh
    for x, y, z, r in parts: e = m.elements.new(); e.co = (x, y, z); e.radius = r
    o = link(bpy.data.objects.new(name, m)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return _obj(name, me, mat, 180)

def ripple(o, amount=.002, scale=30, seed=0):
    """表面加一点手工的不平整（会真的改顶点，先做好细分）"""
    for v in o.data.vertices: v.co += v.normal * (noise.noise(v.co * scale + Vector((seed, seed * 2, 0))) * amount)
    o.data.update(); return o

# ---------- 出图：颜色和几张辅助图一起存成 .npz，交给 paint.py 画线、上手绘感 ----------
def passes_on():
    s = bpy.context.scene; v = s.view_layers[0]; v.use_pass_z = v.use_pass_normal = v.use_pass_object_index = v.use_pass_diffuse_color = v.use_pass_diffuse_direct = True
    n = 1
    for o in s.objects:
        if o.type in ('MESH', 'CURVE', 'META', 'FONT') and not o.pass_index and not o.get('noline'): o.pass_index = n; n += 1      # 标了 noline 的（窗外的天和树）之间不画线

def render(path, percent=100, samples=None, border=None):
    """渲染到 path（.npz）。border=(左, 上, 右, 下) 是画面比例，只出这一块"""
    import numpy as np, OpenEXR, os, time
    s = bpy.context.scene; r = s.render; passes_on(); r.resolution_percentage = percent
    if samples: s.cycles.samples = samples
    r.use_border = bool(border); r.use_crop_to_border = bool(border)
    if border: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border[0], border[2], 1 - border[3], 1 - border[1]
    im = r.image_settings
    if hasattr(im, 'media_type'): im.media_type = 'MULTI_LAYER_IMAGE'
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; r.filepath = path + '.exr'; t = time.time(); bpy.ops.render.render(write_still=True)
    f = path + '.exr'; f = f if os.path.exists(f) else path + '.exr.exr'; ch = {}
    with OpenEXR.File(f) as e:
        for part in e.parts:
            for k, c in part.channels.items():
                a = np.asarray(c.pixels, dtype=np.float32); ch[k] = a
    out = {}
    for k, a in ch.items():
        q = k.split('.'); name = q[-2] if len(q) > 1 and q[-1].lower() in ('rgb', 'rgba', 'xyz') else '.'.join(q[-2:]); out[name.replace(' ', '')] = a
    np.savez(path, **out); os.remove(f); print('出图', path.split('/')[-1], {k: v.shape for k, v in out.items()}, round(time.time() - t, 1), '秒'); return out
