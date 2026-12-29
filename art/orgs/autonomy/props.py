"""钉在墙上的八张撕边纸片：每个人一张，按他钉的位置受那团火照——影子背着火走，靠火那边偏暖。另有一枚钢珠图钉。
宽窗、竖窗位置不同，各拍一套。位置从 seats.json 来（layout.js 里的那份，lines.mjs 写出来的）。
用法：art/orgs/autonomy/render.sh props -- 贴图先跑 tools/site/orgs/autonomy_textures.py；拍完跑 props_web.py 转成网页图"""
import json, math, pathlib, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/autonomy'; PX = 4
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; cy = S.cycles; cy.samples = 72; cy.use_denoising = True; cy.denoising_prefilter = 'ACCURATE'; S.render.film_transparent = True
try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; cy.device = 'GPU'
except Exception as e: print('用处理器渲', e)
import stuff as K
def link(o): S.collection.objects.link(o); return o
bpy.ops.mesh.primitive_plane_add(size=12); wall = bpy.context.object; wall.is_shadow_catcher = True
c = bpy.data.cameras.new('镜头'); cam = link(bpy.data.objects.new('镜头', c)); S.camera = cam; c.type = 'ORTHO'; cam.location = (0, 0, 8)
r = S.render; S.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
STEEL = K.metal('钢', '#b8b4ae', '#f4f0e8', '#6b5a48', .20, .05, 1.)
def pin(at, r): v = [K.spin([(.001, r * .98), (r * .5, r * .86), (r * .86, r * .5), (r, 0), (r * .86, -r * .5), (r * .5, -r * .86), (.001, -r * .98)], STEEL, at, 40, smooth=180), K.spin([(r * .2, 0), (r * .2, at[2])], STEEL, (at[0], at[1], 0), 12)]; return v
def shot(name, wu, hu, k=PX): r.resolution_x, r.resolution_y = round(wu * k), round(hu * k); c.ortho_scale = max(wu, hu) / 100; f = str(OUT / f'{name}.exr'); r.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); np.save(OUT / f'{name}.npy', a.reshape(h, w, 4)[::-1].astype(np.float16)); bpy.data.images.remove(im); pathlib.Path(f).unlink(); print('出图', name)
def sheet_(i, seat):
    W, H, n, k = 1.44, 1.78, 60, 72; s = seat * 1.7; co = []                       # 顶上钉着，越往下越离墙，两个下角翘起来；每张翘得不一样
    for b in range(k + 1):
        for a in range(n + 1): x, y = (a / n - .5) * W, (b / k - .5) * H; u, v = x / W * 2, (.5 - b / k); dn = max(0, v + .32); side = 1 if seat % 2 else -1; co.append((x, y, .026 + .066 * dn ** 1.6 + (.10, .06, .12, .08)[seat % 4] * max(0, u * side) ** 2.4 * dn ** 1.5 + .045 * max(0, -u * side) ** 3 * dn + .010 * math.sin(x * 5.1 + s) * math.sin(y * 3.7 + s * 2) + .014 * abs(u) ** 3 * max(0, -v)))
    f = [(b * (n + 1) + a, b * (n + 1) + a + 1, (b + 1) * (n + 1) + a + 1, (b + 1) * (n + 1) + a) for b in range(k) for a in range(n)]; q = np.array(co); o = K.mesh('纸', q, f, None, 180, uv=np.c_[q[:, 0] / W + .5, q[:, 1] / H + .5]); m = bpy.data.materials.new('纸'); m.use_nodes = True; nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(OUT / f'scrap_{i}.png'), check_existing=True); b_ = nt.nodes['Principled BSDF']; nt.links.new(t.outputs[0], b_.inputs['Base Color']); nt.links.new(t.outputs[1], b_.inputs['Alpha']); b_.inputs['Roughness'].default_value = .95; b_.inputs['Specular IOR Level'].default_value = .1; o.data.materials.append(m); return o
D = json.loads((ROOT / 'art/orgs/autonomy/seats.json').read_text())
def lit(shape, spot):
    for l in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    K.LAMPS.clear(); F = dict(cx=410, floor=880, fx=372, top=62) if shape == 'tall' else dict(cx=720, floor=646, fx=514, top=62); X, Z = lambda x: (x - F['cx']) / 100, lambda y: (F['floor'] - y) / 100; K.room_lights(shape, X(F['fx']), 0, Z(F['top']), None if shape == 'tall' else (X(1086), -.92, Z(196) + .22), (X(spot[0]), Z(spot[1])))
    for _, q, e in K.LAMPS: setattr(q, 'energy' if isinstance(q, bpy.types.Light) else 'default_value', e)
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.visible_glossy = o.type == 'LIGHT' and o.data.type == 'POINT'
for shape in ('wide', 'tall'):
    for i, (name, x, y) in enumerate(D[shape]):
        lit(shape, (x, y)); o = sheet_(i % 4 + 1, i); P = pin((.02 * (i % 4 - 1.5), .735, .085), .046); shot(f'纸片_{shape}_{i + 1}', 184, 218); [bpy.data.objects.remove(q) for q in [o, *P]]
lit('wide', (720, 330)); pin((0, 0, .075), .05); shot('图钉', 32, 32, 12)
