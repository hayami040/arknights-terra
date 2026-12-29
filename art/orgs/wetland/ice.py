"""档案那层的冰面，和沉在水底的旧酒壶，都从正上方拍。冰：霜、雪粒、几道冻住的白裂纹，侧面一道低光。壶：官方没有图，照原文“陈旧”“铭刻”做最普通的扁壶，暗，只有上沿一点冷光。
用法：<Blender> -b --factory-startup --python art/orgs/wetland/ice.py -- ice|flask 输出.png [--w 2400]"""
import bpy, sys, math, pathlib, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]; what, out = A[:2]; W = int(A[A.index('--w') + 1]) if '--w' in A else 2400
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.resolution_x = W
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', True) for d in p.devices]; S.cycles.device = 'GPU'
except Exception as e: print('用处理器渲', e)
S.view_settings.view_transform = 'Standard'; lin = lambda c: tuple(((int(c[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co; co.location = (0, 0, 10)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
def sun(az, el, e, col, ang=2.): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = lin(col); l.angle = math.radians(ang); o = bpy.data.objects.new('s', l); S.collection.objects.link(o); a, b = math.radians(az), math.radians(el); o.rotation_euler = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))).to_track_quat('Z', 'Y').to_euler()
def fbm(n, m, cell, seed, o=5, st=1.):
    r = np.random.default_rng(seed); X, Y = np.meshgrid(np.arange(m), np.arange(n)); t = np.zeros((n, m)); a = 1
    for _ in range(o):
        q = r.normal(size=(int(n / cell) + 3, int(m / cell / st) + 3)); x, y = X / cell / st, Y / cell; i, j = y.astype(int), x.astype(int); u, v = x - j, y - i; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); t += a * ((q[i, j] * (1 - u) + q[i, j + 1] * u) * (1 - v) + (q[i + 1, j] * (1 - u) + q[i + 1, j + 1] * u) * v); a *= .55; cell = max(1.5, cell / 2)
    return t
def grid(z, w, h, m):
    n, k = z.shape; X, Y = np.meshgrid(np.linspace(-w / 2, w / 2, k), np.linspace(h / 2, -h / 2, n)); me = bpy.data.meshes.new('g'); me.vertices.add(n * k); me.vertices.foreach_set('co', np.stack([X, Y, z], -1).astype(np.float32).ravel()); i = np.arange(n * k).reshape(n, k); q = np.stack([i[1:, :-1], i[1:, 1:], i[:-1, 1:], i[:-1, :-1]], -1).reshape(-1, 4); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth(); o = bpy.data.objects.new('g', me); S.collection.objects.link(o); me.materials.append(m); return me
if what == 'ice':
    S.render.resolution_y = round(W * .625); cam.ortho_scale = 16; n, k = 1000, 1600; r = np.random.default_rng(5); X, Y = np.meshgrid(np.linspace(-8, 8, k), np.linspace(5, -5, n)); drift = fbm(n, k, 190, 1, 4, 2.2); grain = fbm(n, k, 7, 2, 3); fine = fbm(n, k, 34, 3, 5, 2.4); C = np.zeros((n, k)); G = np.zeros((n, k))
    for _ in range(6):          # 冻住的旧裂纹：长、直里带一点拐，边上鼓起一道
        p = np.array([r.uniform(-8, 8), r.uniform(-5, 5)]); a = r.uniform(0, 3.14)
        for s in (1, -1):
            q = p.copy(); b = a if s > 0 else a + math.pi
            for _ in range(r.integers(4, 9)): b += r.normal() * .16; e = q + np.array([math.cos(b), math.sin(b)]) * r.uniform(.6, 1.6); d = e - q; t = np.clip(((X - q[0]) * d[0] + (Y - q[1]) * d[1]) / (d @ d), 0, 1); D = np.hypot(X - q[0] - t * d[0], Y - q[1] - t * d[1]); w_ = r.uniform(.012, .03); C = np.maximum(C, np.exp(-(D / w_) ** 2)); G = np.maximum(G, np.exp(-(D / (w_ * 5)) ** 2)); q = e
    snow = np.clip((drift + .35 * fine) * .8 - .1, 0, 1.4); z = snow * .10 + fine * .012 + grain * .006 * (.4 + snow) + G * .012 - C * .010; m = bpy.data.materials.new('ice'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .5; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'C'; nt.links.new(at.outputs[0], b.inputs['Base Color']); me = grid(z, 16, 10, m)
    t = np.clip(snow * .75 + .22 * fine * .5 + C * .34 + G * .06, 0, 1)[..., None]; col = np.array(lin('#93a7b9')) * (1 - t) + np.array(lin('#dfe7ed')) * t; a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((n, k, 1))], -1).astype(np.float32).ravel())
    bg.inputs[0].default_value = (*lin('#9fb4cc'), 1); bg.inputs[1].default_value = 1.05; sun(128, 20, 2.0, '#dbe8f6')
else:
    S.render.resolution_y = round(W * 1.5); S.render.film_transparent = True; cam.ortho_scale = 6; bg.inputs[0].default_value = (*lin('#5f7d92'), 1); bg.inputs[1].default_value = .30; sun(110, 28, 2.4, '#b9dcee', 6)
    n, k = 720, 480; X, Y = np.meshgrid(np.linspace(-2, 2, k), np.linspace(3, -3, n)); ax = np.linspace(-3, 3, 1201); prof = np.interp(ax, [-2.72, -2.70, -2.55, -2.2, -1.5, -.6, .25, .85, 1.25, 1.55, 1.75, 2.28, 2.30, 2.72, 2.76], [0, .30, .74, 1.10, 1.36, 1.42, 1.28, .98, .66, .40, .31, .30, .37, .37, 0]); ker = np.exp(-(np.arange(-90, 91) / 34.) ** 2); soft_ = np.convolve(np.pad(prof, 90, 'edge'), ker / ker.sum(), 'valid'); q_ = np.clip((ax - 1.62) / .16, 0, 1); prof = np.where(ax < -2.70, 0, soft_ * (1 - q_) + prof * q_); body = np.interp(Y, ax, prof); u = np.abs(X) / np.maximum(body, 1e-3); inside = u < 1; z = np.where(inside, np.sqrt(np.clip(1 - u ** 2.4, 0, 1)) * np.minimum(body, 1.1) * .62, -1)
    r = np.random.default_rng(3); dent = fbm(n, k, 120, 4, 3); z += np.where(inside, dent * .035, 0)
    for y0 in (2.30, 1.70, -1.5, .55): z += np.where(inside, .035 * np.exp(-((Y - y0) / .035) ** 2), 0)          # 箍和两道边线，字刻在中间
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import types; sys.modules.setdefault('cv2', types.ModuleType('cv2')); import runes
    g = np.zeros((n, k)); 
    for row, (t, y0) in enumerate((('SKRV', .02), ('ENIT', -.52), ('RAUN', -1.06))):          # 只取字母的笔画，磨掉一半，不成词
        x0 = -.92
        for c in t:
            for q in runes.lines(c):
                for a, b_ in zip(q[:-1], q[1:]):
                    if r.random() < .34: continue
                    a, b_ = (np.array([x0 + v[0] * .0040, y0 + .17 - v[1] * .0040]) for v in (a, b_)); d = b_ - a; s = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1); g = np.maximum(g, np.exp(-(np.hypot(X - a[0] - s * d[0], Y - a[1] - s * d[1]) / .017) ** 2))
            x0 += .50
    z -= g * .045 * inside; m = bpy.data.materials.new('tin'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = .55; b.inputs['Roughness'].default_value = .52; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'C'; nt.links.new(at.outputs[0], b.inputs['Base Color']); me = grid(z, 4, 6, m); rust = np.clip(fbm(n, k, 60, 9, 5) * .6 + .1 * dent, 0, 1)[..., None]; col = np.array(lin('#8a9aa2')) * (1 - rust) + np.array(lin('#4c5a5c')) * rust; col = col * (1 - .55 * g[..., None]); a = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([col, np.ones((n, k, 1))], -1).astype(np.float32).ravel())
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) < -.3], context='FACES'); bm.to_mesh(me); bm.free()
r = S.render; r.image_settings.file_format = 'PNG'; r.filepath = str(pathlib.Path(out).resolve()); bpy.ops.render.render(write_still=True); print('拍好', out)
