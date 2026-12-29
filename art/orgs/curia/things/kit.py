"""信物的共用工具：搭形、上记号、定镜头、一次拍出铅笔稿要的几层（明暗、法线、深浅、谁是谁、哪里是蓝的、纸上写的字）。
坐标：x 向右，y 向里，z 向上。单位随意，镜头自己找远近。"""
import bpy, json, math, pathlib, numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view
TAU, S, D = math.tau, bpy.context.scene, bpy.data
HERE = pathlib.Path(__file__).resolve().parent
OBJECTS, GUIDES, LOOKS = [], [], {}


# ---------- 料子：只分深浅，不管真材质；blue 是全画唯一的蓝；paper 是贴在面上的字（R 深色，B 蓝） ----------
def look(g, blue, paper):
    key = (g, blue, paper)
    if key in LOOKS: return LOOKS[key]
    m = D.materials.new('look'); m.use_nodes = True; N = m.node_tree; N.nodes.clear()
    new = N.nodes.new; out, d = new('ShaderNodeOutputMaterial'), new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (g, g, g, 1); N.links.new(d.outputs[0], out.inputs['Surface'])
    a, b = new('ShaderNodeOutputAOV'), new('ShaderNodeOutputAOV'); a.aov_name, b.aov_name = 'ink', 'blue'; b.inputs['Value'].default_value = float(blue)
    if paper:
        t, s = new('ShaderNodeTexImage'), new('ShaderNodeSeparateColor'); t.image = D.images.load(str(HERE / 'paper' / f'{paper}.png'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'
        N.links.new(t.outputs['Color'], s.inputs[0]); N.links.new(s.outputs[0], a.inputs['Value']); N.links.new(s.outputs[2], b.inputs['Value'])
    LOOKS[key] = m
    return m


def tag(o, g=.9, blue=0, paper=None, glass=False, like=None):
    """like：和谁算同一件，两者之间不画交界线"""
    o.data.materials.clear(); o.data.materials.append(look(g, blue, paper)); o['glass'] = glass
    if o not in OBJECTS: OBJECTS.append(o)
    o.pass_index = like.pass_index if like else 2 + OBJECTS.index(o)
    return o


# ---------- 搭形 ----------
def mesh(verts, faces, sharp=38, uv=None, **k):
    m = D.meshes.new('m'); m.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); m.validate(); m.update()
    if uv is not None:
        layer = m.uv_layers.new(); uv = np.asarray(uv, np.float32)
        layer.data.foreach_set('uv', uv[[l.vertex_index for l in m.loops]].ravel())
    m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(sharp)); o = D.objects.new('o', m); S.collection.objects.link(o)
    return tag(o, **k)


def move(o, at=(0, 0, 0), rot=(0, 0, 0), scale=1, about=None):
    """接着现在的位置再转、再挪；rot 是度"""
    s = (scale,) * 3 if np.isscalar(scale) else scale
    o.data.transform(Matrix.LocRotScale(Vector(at), Euler([math.radians(r) for r in rot]), Vector(s))); o.data.update()
    return o


def aim(o, a, b):
    """原来立在原点、朝上的东西，挪到 a、朝着 b"""
    a, b = Vector(a), Vector(b); o.data.transform(Matrix.Translation(a) @ (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.update()
    return o


def grid(f, nu, nv, wrap=(False, False), sharp=38, **k):
    """f(u, v) → 点，u、v 是 0…1 的数组"""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1)[:nu + (not wrap[0])], np.linspace(0, 1, nv + 1)[:nv + (not wrap[1])], indexing='ij'); p = np.stack(np.broadcast_arrays(*f(u, v)), -1); a, b = u.shape
    i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); q = lambda i, j: (i % a) * b + j % b
    return mesh(p.reshape(-1, 3), np.stack([q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], -1).reshape(-1, 4), sharp, uv=np.stack([u, v], -1).reshape(-1, 2), **k)


def lathe(profile, n=112, sharp=30, **k):
    """一条轮廓 [(半径, 高)…] 绕 z 转一圈"""
    p = np.asarray(profile, float); t = np.arange(n) * TAU / n; r = p[:, 0][:, None]
    v = np.stack([r * np.cos(t), r * np.sin(t), np.broadcast_to(p[:, 1][:, None], (len(p), n))], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(len(p) - 1), np.arange(n), indexing='ij'); q = lambda i, j: i * n + j % n
    f = np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], -1).reshape(-1, 4)
    return mesh(v, f, sharp, **k)


def rod(a, b, r, r2=None, n=20, **k):
    h = (Vector(b) - Vector(a)).length; r2 = r if r2 is None else r2
    return aim(lathe([(1e-5, 0), (r, 0), (r2, h), (1e-5, h)], n, **k), a, b)


def smooth(points, each=10, closed=False):
    p = np.asarray(points, float); n = len(p); out = []
    at = (lambda i: p[i % n]) if closed else (lambda i: p[min(max(i, 0), n - 1)])
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2); t = (np.arange(each) / each)[:, None]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(out + ([] if closed else [p[-1:]]))


def tube(points, r, closed=False, n=14, flat=1., up=(0, 0, 1), sharp=50, **k):
    """沿一条线的管子；r 可以是一串，flat 是 up 方向压扁几成"""
    p = np.asarray(points, float); m = len(p); r = np.broadcast_to(np.asarray(r, float), (m,)) if np.ndim(r) == 0 or len(r) == m else np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    up = np.asarray(up, float); side = np.cross(t, up); bad = np.linalg.norm(side, axis=1) < 1e-3; side[bad] = np.cross(t[bad], [.3, 1, .1]); side /= np.linalg.norm(side, axis=1, keepdims=True); top = np.cross(side, t)
    a = np.arange(n) * TAU / n; v = (p[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * side[:, None] + flat * np.sin(a)[None, :, None] * top[:, None])).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(m if closed else m - 1), np.arange(n), indexing='ij'); q = lambda i, j: (i % m) * n + j % n; f = [tuple(x) for x in np.stack([q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)], -1).reshape(-1, 4)]
    if not closed: f += [tuple(range(n))[::-1], tuple((m - 1) * n + np.arange(n))]
    return mesh(v, f, sharp, **k)


def ring(R, r, at=(0, 0, 0), rot=(0, 0, 0), n=120, flat=1., **k):
    a = np.arange(n) * TAU / n
    return move(tube(np.stack([R * np.cos(a), R * np.sin(a), a * 0], -1), r, True, 16, flat, **k), at, rot)


def ball(r, at=(0, 0, 0), scale=(1, 1, 1), n=64, **k):
    a = np.linspace(0, math.pi, n // 2 + 1)
    return move(lathe(np.stack([np.maximum(r * np.sin(a), 1e-5), -r * np.cos(a)], -1), n, 80, **k), at, scale=scale)


def bevelled(o, w, seg=3, angle=30):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = False
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); new = D.meshes.new_from_object(e); o.modifiers.clear(); o.data = new; new.shade_smooth(); new.set_sharp_from_angle(angle=math.radians(38))
    return o


def box(a, b, r=0., **k):
    (x0, y0, z0), (x1, y1, z1) = a, b; v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    o = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], **k); bpy.context.view_layer.update()
    return bevelled(o, r) if r else o


def plate(outline, depth, r=0., holes=(), sharp=30, **k):
    """一块照轮廓切的板，画在 x-z 面上，厚度朝 y；r 是边上倒多少圆"""
    c = D.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(depth / 2 - r, 1e-5); c.bevel_depth = r; c.bevel_resolution = 3; c.offset = -r
    for pts in (outline, *holes):
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for q, (x, z) in zip(s.points, pts): q.co = (x, z, 0, 1)
    t = D.objects.new('t', c); S.collection.objects.link(t); bpy.context.view_layer.update(); m = D.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(t)
    m.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(sharp)); o = D.objects.new('o', m); S.collection.objects.link(o)
    return tag(o, **k)


def cones(list_, n=5, **k):
    """一大把刺合成一件：[(根, 尖, 粗)…]"""
    v, f = [], []
    for a, b, r in list_:
        a, b = np.asarray(a, float), np.asarray(b, float); t = b - a; s = np.cross(t, [.31, .2, .93]); s /= np.linalg.norm(s) + 1e-9; w = np.cross(s, t); w /= np.linalg.norm(w) + 1e-9; k0 = len(v)
        v += [a + r * (math.cos(i * TAU / n) * s + math.sin(i * TAU / n) * w) for i in range(n)] + [b]; f += [(k0 + i, k0 + (i + 1) % n, k0 + n) for i in range(n)]
    return mesh(v, f, 80, **k)


def circle(r, n=64, at=(0, 0), a0=0., a1=TAU):
    a = a0 + np.arange(n) * (a1 - a0) / n
    return [(at[0] + r * math.cos(t), at[1] + r * math.sin(t)) for t in a]


def ground(o=None, z=None):
    """把整件东西落到地上"""
    low = min(min(v.co.z for v in x.data.vertices) for x in OBJECTS) if z is None else z
    for x in OBJECTS: x.data.transform(Matrix.Translation((0, 0, -low))); x.data.update()


# ---------- 辅助线：中轴、点线圆、关节小圈，照《众生行记》白页 ----------
def guide(points, kind='axis'): GUIDES.append({'kind': kind, 'points': [list(map(float, p)) for p in points]})
def joint(p, r=12): GUIDES.append({'kind': 'joint', 'points': [list(map(float, p))], 'r': r})


# ---------- 拍 ----------
def shoot(out, az, el, wide=2600, lens=70, roll=0., floor=True, sun=(-.55, -.62, 1.), samples=48, pad=.1, crop=None, sky=.42, shadow=.62):
    """az 从正面往右转几度，el 抬高几度。镜头自己退到装得下为止。sky 是四周的亮度，小了影子就实；shadow 是影子画多重"""
    out = pathlib.Path(out); r = S.render; r.engine = 'CYCLES'; c = S.cycles; c.samples = samples; c.use_denoising = False; c.max_bounces = 3
    try:
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; c.device = 'GPU'
    except Exception as e: print('用 CPU', e)
    P = np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in OBJECTS]); mid = (P.min(0) + P.max(0)) / 2; a, e = math.radians(az), math.radians(el)
    way = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); cam = D.objects.new('cam', D.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = lens; cam.data.sensor_width = 36
    q = Vector(way).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(math.radians(roll), 3, 'Z'); right, up = np.array(q.col[0]), np.array(q.col[1]); tan = 18 / lens; far = np.ptp(P, 0).max() * 3
    for _ in range(12):                                                    # 找中心和远近：左右、上下都正好贴边
        at = mid + way * far; d = (at - P) @ way; x, y = (P - at) @ right / d, (P - at) @ up / d
        mid = mid + (right * (x.max() + x.min()) + up * (y.max() + y.min())) / 2 * far; aspect = np.ptp(y) / np.ptp(x); far *= np.ptp(x) * (1 + 2 * pad) / (2 * tan)
    cam.matrix_world = Matrix.Translation(Vector(mid + way * far)) @ q.to_4x4(); cam.data.clip_start = far * .02; cam.data.clip_end = far * 20
    grow = (aspect + 2 * pad) / (1 + 2 * pad); r.resolution_x, r.resolution_y = (wide, round(wide * grow)) if grow <= 1 else (round(wide / grow), wide); r.resolution_percentage = 100
    if grow > 1: cam.data.sensor_fit = 'HORIZONTAL'
    r.film_transparent = True; r.filter_size = 1.2; w = D.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = sky
    l = D.objects.new('sun', D.lights.new('sun', 'SUN')); S.collection.objects.link(l); l.data.energy = 2.0; l.data.angle = math.radians(9); v = right * sun[0] + way * -sun[1] + np.array([0, 0, 1]) * sun[2]; l.rotation_euler = Vector(v).to_track_quat('Z', 'Y').to_euler()
    L = bpy.context.view_layer; L.use_pass_normal = L.use_pass_z = L.use_pass_object_index = True
    for n in ('ink', 'blue'): x = L.aovs.add(); x.name = n; x.type = 'VALUE'
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=far * 8, location=(*mid[:2], P[:, 2].min() - 1e-4)); g = bpy.context.object; g.data.materials.append(look(.9, 0, None)); g.pass_index = 1
    i = r.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'ZIP'
    glass = [o for o in OBJECTS if o['glass']]
    for name, hide in [('solid', glass)] + ([('glass', [o for o in S.objects if o.type == 'MESH' and o not in glass])] if glass else []):
        for o in S.objects: o.hide_render = o in hide
        r.filepath = str(out) + f'.{name}.exr'; bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update()
    for g in GUIDES: g['points'] = [[*world_to_camera_view(S, cam, Vector(p))[:2]] for p in g['points']]
    pathlib.Path(str(out) + '.json').write_text(json.dumps({'shadow': shadow, 'guides': GUIDES, 'size': [r.resolution_x, r.resolution_y]}))
    print('拍好', out.name, r.resolution_x, r.resolution_y, len(P), '点')
