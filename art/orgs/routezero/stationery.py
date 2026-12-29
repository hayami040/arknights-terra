"""桌上的东西打光：木桌、信纸、照片的相纸、一捆信、打开的信封。都从正上方看，窗在左上方，光低、偏暖，影子往右下。
用法（在项目文件夹里）：<Blender> -b --factory-startup --python art/orgs/routezero/stationery.py -- 贴图文件夹 desk|sheet|print|bundle|open 出图文件夹 [--w 2400] [--samples 128]
出的都是没压过的线性图（.npy），收拾成网页用的在 assets_desk.py。单位：厘米。"""
import math, pathlib, random, sys
import bpy, numpy as np, OpenImageIO as oiio
from mathutils import Vector, noise
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import kit as K
A = sys.argv[sys.argv.index('--') + 1:]; take = lambda n, d: A[A.index(n) + 1] if n in A else d
TEX, kind, OUT = pathlib.Path(A[0]).resolve(), A[1], pathlib.Path(A[2]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
s = K.reset('CYCLES', int(take('--samples', '128'))); s.cycles.adaptive_threshold = .008
WINDOW = Vector((-1.0, .78, .72)).normalized()           # 窗在哪个方向


def image(nt, path, colour=True, coord=None):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(TEX / path)); t.interpolation = 'Cubic'
    if not colour: t.image.colorspace_settings.name = 'Non-Color'
    if coord: nt.links.new(coord, t.inputs[0])
    return t.outputs[0]


def surface(name, colour, height=None, rough=None, deep=.02, base=.8, spec=.35, coat=0, back=None):
    """贴一套图的料子：颜色、高低、粗糙；back 是另一面的颜色图"""
    m, nt, b, _ = K._nodes(name); L = nt.links.new
    b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Roughness'].default_value = base; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .32
    if isinstance(colour, tuple): b.inputs['Base Color'].default_value = (*colour, 1)
    else: L(image(nt, colour), b.inputs['Base Color'])
    if rough: L(image(nt, rough, False), b.inputs['Roughness'])
    if height: u = nt.nodes.new('ShaderNodeBump'); u.inputs['Distance'].default_value = deep; u.inputs['Strength'].default_value = 1; L(image(nt, height, False), u.inputs['Height']); L(u.outputs[0], b.inputs['Normal'])
    return m


def lights(key=1., fill=.34, sheen=0.):
    """窗光：一大块，很远，所以影子有软边、整张桌子明暗差得不多。天光补暗处。sheen 是漆面上那片发白的反光"""
    far = 260; at = WINDOW * far; d = bpy.data.lights.new('窗', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = 62, 90; d.energy = .92e6 * key; d.color = (1, .945, .86); o = K.link(bpy.data.objects.new('窗', d)); o.location = at; o.rotation_euler = at.to_track_quat('Z', 'Y').to_euler()
    if sheen: at = Vector((-46, 34, 74)); d = bpy.data.lights.new('反光', 'AREA'); d.size = 44; d.energy = 5200 * sheen; d.color = (.93, .96, 1); o = K.link(bpy.data.objects.new('反光', d)); o.location = at; o.rotation_euler = at.to_track_quat('Z', 'Y').to_euler()
    w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.90, .94, 1, 1); bg.inputs[1].default_value = fill


def camera(w, h, x=0, y=0, flat=True):
    c = bpy.data.cameras.new('镜头'); e = K.link(bpy.data.objects.new('镜头', c)); e.location = (x, y, 80); s.camera = e; c.clip_end = 500
    if flat: c.type = 'ORTHO'; c.ortho_scale = max(w, h)
    else: c.sensor_fit = 'HORIZONTAL'; c.angle = 2 * math.atan(w / 2 / 80)
    px = int(take('--w', '2400')); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, round(px * h / w), 100


def shoot(name, film=False):
    r = s.render; r.film_transparent = film; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; raw = OUT / f'{name}.exr'; r.filepath = str(raw); bpy.ops.render.render(write_still=True)
    f = oiio.ImageInput.open(str(raw)); a = f.read_image(0, 0, 0, f.spec().nchannels, 'half'); f.close(); np.save(OUT / f'{name}.npy', a); raw.unlink(); print('出图', name, a.shape)


def in_two(name, things, table):
    """东西和影子分开出：影子 = 有它时的桌面 ÷ 没它时的桌面，这样没有影子的地方就是干净的 1"""
    table.hide_render = True; shoot(name, True)
    table.hide_render = False
    for o in things: o.visible_camera = False
    shoot(f'{name}_with')
    for o in things: o.hide_render = True
    shoot(f'{name}_bare')


def table():
    m, nt, b, _ = K._nodes('桌'); b.inputs['Base Color'].default_value = (.42, .30, .19, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    bpy.ops.mesh.primitive_plane_add(size=400); o = bpy.context.object; o.data.materials.append(m); return o


def paper(name, w, h, z, mat, nx=220, ny=150, thick=.02, rows=None, wave=.022):
    """平放的一张纸，z(u, v) 是离桌面多高；u 从左到右，v 从上到下。rows 指定竖向在哪些位置有折线"""
    vs = sorted({*(j / ny for j in range(ny + 1)), *(rows or ())}); us = [i / nx for i in range(nx + 1)]; n = nx + 1
    def at(u, v): e = z(u, v); a, b = (u - .5) * 2, (v - .5) * 2; pull = min(.10, .22 * e * e); return (u - .5) * w * (1 - pull / w * 2 * abs(a)) + wave * abs(a) ** 9 * noise.noise(Vector((v * h / 2.6, a, 3))), (.5 - v) * h * (1 - pull / h * 2 * abs(b)) + wave * abs(b) ** 9 * noise.noise(Vector((u * w / 2.6, b, 7))), e
    o = K.mesh(name, [at(u, v) for v in vs for u in us], [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(len(vs) - 1) for i in range(nx)], mat, 180, [(u, 1 - v) for v in vs for u in us]); K.solid(o, thick, 1); return o


rough = lambda x, y, size, seed: noise.fractal(Vector((x / size, y / size, seed)), .8, 2., 3)

if kind == 'desk':
    # 四块板，板和板之间留一道缝，边上倒了角；贴图按位置摊上去
    W, H, SCALE = 42., 26.25, 80.; m = surface('木', 'desk_colour.png', 'desk_height.png', 'desk_rough.png', deep=.028, spec=.45, coat=.22); rows = [0, 352, 1052, 1752, 2100]; r = random.Random(3)
    for a, b in zip(rows, rows[1:]):
        y1, y0 = H / 2 - a / SCALE - .024, H / 2 - b / SCALE + .024; tilt = r.uniform(-.012, .012); q = .085; prof = [(y0, -1.2), (y0, -q), (y0 + q * .3, -q * .3), (y0 + q, 0), (y1 - q, 0), (y1 - q * .3, -q * .3), (y1, -q), (y1, -1.2)]; X = [-W / 2 + W * i / 160 for i in range(161)]; n = len(prof)
        wob = lambda x, k, a=a: .026 * noise.noise(Vector((x / 3.1, k, a))) + .007 * noise.noise(Vector((x / .4, k, a + 9)))
        v = [(x, y + (wob(x, j // 4) if j not in (3, 4) else wob(x, j // 4) * 1.6), z + tilt * (y - y0)) for x in X for j, (y, z) in enumerate(prof)]
        o = K.mesh('板', v, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(160) for j in range(n - 1)], m, 60, [(x / W + .5, y / H + .5) for x, y, z in v])
    dust = K.paint('缝里', '#5c4029', rough=1, vary=.4, grain=2); K.plane('底', 60, 40, (0, 0, -.095), dust, (-90, 0, 0)); lights(sheen=1.); camera(40, 25, flat=False); s.cycles.use_denoising = False; s.cycles.samples = int(take('--samples', '128')) * 3; shoot('desk')          # 不降噪：降噪会把管孔和纤维抹平

elif kind == 'sheet':
    # 信纸折成三折从信封里取出来：上下两折翘着，中间贴桌；四角各翘各的
    W, H = 30., 18.9; f1, f2 = .337, .668
    def z(u, v):
        x, y = u * W, v * H; k = lambda c, w: math.exp(-(c / w) ** 2)
        if v < f1: t = (f1 - v) / f1; h = .78 * t ** 1.12 + .10 * math.sin(math.pi * t) * math.sin(u * 5 + 1)
        elif v < f2: t = (v - f1) / (f2 - f1); h = .15 * math.sin(math.pi * t) * (1.1 + .5 * math.sin(u * 4.2 + 2))
        else: t = (v - f2) / (1 - f2); h = .62 * t ** 1.15 + .08 * math.sin(math.pi * t) * math.sin(u * 4 + 4)
        h += .62 * max(0, u - .80) ** 2 / .04 * max(0, v - .72) ** 2 / .0784 + .30 * max(0, .14 - u) ** 2 / .0196 * max(0, v - .80) ** 2 / .04 + .34 * max(0, u - .88) ** 2 / .0144 * max(0, .16 - v) ** 2 / .0256
        crumple = sum(k((v - f) * H, .5) for f in (f1, f2)); return .015 + h + .045 * (rough(x, y, 7, 3) + .4) + .010 * rough(x, y, 2.4, 5) + crumple * .006 * rough(x, y, 1.6, 8)
    m = surface('纸', (.80, .80, .80), None, base=.92, spec=.15); o = paper('信纸', W, H, z, m, 260, 190, .014, (f1, f2, f1 - .0012, f1 + .0012, f2 - .0012, f2 + .0012)); lights(fill=.38); t = table(); camera(W * 1.16, H * 1.20, W * .02, -H * .025); in_two('sheet', [o], t)

elif kind == 'print':
    # 照片：厚一点的相纸，四角微微翘，中间略拱；面上有一层半亮的膜
    W, H = 12.4, 9.0
    def z(u, v): a, b = abs(u - .5) * 2, abs(v - .5) * 2; return .012 + .055 * (1 - a * a) + .10 * (a * b) ** 3 + .16 * max(0, u - .55) ** 2 / .2025 * max(0, v - .5) ** 2 / .25 + .012 * rough(u * W, v * H, 5, 2)
    m = surface('相纸', (.80, .80, .80), None, base=.42, spec=.4); o = paper('照片', W, H, z, m, 160, 120, .03, wave=.006); lights(fill=.38); t = table(); camera(W * 1.20, H * 1.26, W * .025, -H * .035); in_two('print', [o], t)

else:
    # 外形和摆法照原来的 envelope.py：信封 24×14.4
    W, H = 24., 14.4; front, front2, back = (surface(n, f'{n}.png', f'{n}_height.png', deep=.011, base=.86, spec=.22) for n in ('kraft', 'kraft2', 'inside')); white = K.paint('信纸', '#f1ede4', rough=.9, vary=.02); twine = [K.paint(f'麻{i}', c, rough=.95, vary=.22, grain=5) for i, c in enumerate(('#8a6a45', '#775836', '#9b7a52'))]
    things = []; keep = lambda o: (things.append(o), o)[1]

    def sheet(mat, x, y, z0, turn, seed, w=W, h=H, lift=.18, thick=.10):
        """一只略微拱着的信封：里面装着东西，中间鼓，边上压平，角有磕碰"""
        q = random.Random(seed); a, b, c, d = (q.uniform(-1, 1) for _ in range(4)); hit = [(cx, cy, q.uniform(.2, 1)) for cx in (0, 1) for cy in (0, 1)]
        def z(u, v): e = min(u, 1 - u) * w, min(v, 1 - v) * h; edge = 1 - math.exp(-min(e) / .55); return lift * (.55 + .35 * a * math.sin(u * 3.1 + b) + .35 * c * math.sin((1 - v) * 2.7 + d)) * edge + lift * .9 * (abs(u - .5) * 2) ** 5 * (.5 + .5 * a) * ((1 - v) if c > 0 else v) + .05 * rough(u * w, v * h, 4, seed) + sum(-.10 * k * math.exp(-(((u - cx) * w) ** 2 + ((v - cy) * h) ** 2) / .5) for cx, cy, k in hit)
        o = keep(paper('信封', w, h, z, mat, 150, 90, thick)); o.location = (x, y, z0); o.rotation_euler[2] = turn; K.bevel(o, .02, 2); return o

    def cord(pts, r, fuzz=70, seed=1):
        """两股拧在一起的麻绳，外面炸着细毛"""
        c = bpy.data.curves.new('路', 'CURVE'); c.dimensions = '3D'; c.resolution_u = 40; sp = c.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
        for b, p in zip(sp.bezier_points, pts): b.co = p; b.handle_left_type = b.handle_right_type = 'AUTO'
        o = bpy.data.objects.new('路', c); K.link(o); bpy.context.view_layer.update(); me = o.to_mesh(); P = [v.co.copy() for v in me.vertices]; o.to_mesh_clear(); bpy.data.objects.remove(o); run = [0.]
        for a, b in zip(P, P[1:]): run.append(run[-1] + (b - a).length)
        n = max(12, int(run[-1] / .09)); q = random.Random(seed); line = []
        j = 0
        for i in range(n + 1):
            d = run[-1] * i / n
            while j < len(P) - 2 and run[j + 1] < d: j += 1
            line.append(P[j].lerp(P[j + 1], (d - run[j]) / max(run[j + 1] - run[j], 1e-6)))
        frame = []
        for i, p in enumerate(line): d = (line[min(i + 1, n)] - line[max(i - 1, 0)]).normalized(); u = d.cross(Vector((0, 0, 1))); u = (u if u.length > .05 else Vector((1, 0, 0))).normalized(); frame.append((u, d.cross(u)))
        for k in range(3): keep(K.tube('股', [tuple(p + (u * math.cos(i * .62 + k * 2.09) + w * math.sin(i * .62 + k * 2.09)) * r * .50 * (1 + .12 * math.sin(i * .9 + k))) for i, (p, (u, w)) in enumerate(zip(line, frame))], r * .60, twine[k], smooth=False))
        for _ in range(int(fuzz * run[-1] / 6)):
            i = q.randrange(n); p, (u, w) = line[i], frame[i]; a = q.uniform(0, 6.28); d = u * math.cos(a) + w * math.sin(a); L = q.uniform(.15, .55); t = (line[min(i + 1, n)] - line[max(i - 1, 0)]).normalized() * q.uniform(-1, 1); keep(K.tube('毛', [tuple(p + d * r * .8), tuple(p + d * (r + L * .5) + t * L * .5), tuple(p + d * (r + L * .7) + t * L)], .011, twine[2], taper=[1, .8, .3], res=4))

    if kind == 'bundle':
        for i, (x, y, t) in enumerate(((.5, -.7, -2.4), (-.6, .3, 3.2), (.5, .3, -.8), (0, 0, .6))): sheet((front2, front, front2, front)[i], x, y, .1 + i * .42, math.radians(t), i + 2, lift=.24)
        top = 1.86
        cord([(-W / 2 - .45, .2, .1), (-W / 2 - .2, .2, top - .1), (-W / 4, .3, top + .12), (0, .35, top + .14), (W / 4, .2, top + .12), (W / 2 + .2, .1, top - .1), (W / 2 + .5, .1, .1)], .155, seed=2); cord([(-.8, -H / 2 - .7, .1), (-.8, -H / 2 - .3, top - .1), (-.75, -H / 4, top + .12), (-.7, 0, top + .16), (-.8, H / 4, top + .12), (-.9, H / 2 + .2, top - .1), (-.9, H / 2 + .5, .1)], .155, seed=3)
        for i, (a, b) in enumerate(((1.9, 1.3), (-1.7, 1.5))): cord([(-.75, .3, top + .42), (-.75 + a * .7, .3 + b, top + .62), (-.75 + a * 1.25, .3 + b * .35, top + .45), (-.75, .28, top + .46)], .14, seed=4 + i)
        cord([(-.75, .3, top + .42), (.4, -.9, top + .44), (1.6, -1.2, top + .28)], .13, 110, 6); cord([(-.75, .3, top + .42), (-1.6, -.9, top + .44), (-2.6, -1.7, top + .28)], .13, 110, 7)
        for i in range(4): a = i * 1.5; cord([(-.75 + .34 * math.cos(a + t) * (1 - .1 * i), .3 + .26 * math.sin(a + t), top + .40 + .06 * i + .05 * t) for t in (0, 1.2, 2.4, 3.6)], .12, 30, 8 + i)
    else:
        sheet(back, 0, 0, .1, 0, 9, lift=.05)                                                                    # 背板
        def bent(name, pts, mat, uvs, bow, thick=.08, n=26, seed=1):
            """四边形的一片舌：按两个方向细分，中间鼓、边上压着，纸面有起伏"""
            a, b, c, d = (Vector(p) for p in pts); P, U, F = [], [], []; ua, ub, uc, ud = (Vector(p) for p in uvs)
            for j in range(n + 1):
                for i in range(n + 1): u, v = i / n, j / n; p = a.lerp(b, u).lerp(d.lerp(c, u), v); p.z += bow * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.02)) + .018 * rough(p.x, p.y, 3.2, seed) + .05 * (1 - math.exp(-v * 9)); P.append(tuple(p)); U.append(tuple(ua.lerp(ub, u).lerp(ud.lerp(uc, u), v)))
            for j in range(n):
                for i in range(n): k = j * (n + 1) + i; F.append((k, k + 1, k + n + 2, k + n + 1))
            o = keep(K.mesh(name, P, F, mat, 180, U)); K.solid(o, thick, -1); return o
        bent('舌头', [(-W / 2, H / 2, .25), (W / 2, H / 2, .25), (1.6, H / 2 + 7.6, .95), (-1.6, H / 2 + 7.6, .95)], back, [(0, 1), (1, 1), (.56, .2), (.44, .2)], .42, seed=3)
        sheet(white, .2, .8, .52, math.radians(.5), 12, W * .945, H * .95, .08, .05)                               # 里面还有一张信纸，露个边
        z = .86; low = -.55
        bent('左舌', [(-W / 2, -H / 2, z - .1), (-W / 2, H / 2, z - .1), (-.1, -.3, z), (-.1, low - .4, z)], back, [(0, 0), (0, 1), (.49, .48), (.49, .45)], .22, seed=5); bent('右舌', [(W / 2, H / 2, z - .1), (W / 2, -H / 2, z - .1), (.1, low - .4, z), (.1, -.3, z)], back, [(1, 1), (1, 0), (.51, .45), (.51, .48)], .22, seed=6)
        bent('下舌', [(-W / 2, -H / 2, z), (W / 2, -H / 2, z), (1.4, .4, z + .34), (-1.4, .4, z + .34)], front, [(0, 0), (1, 0), (.56, .53), (.44, .53)], .34, .1, seed=8)
    lights(fill=.36); t = table(); camera(30 * 1.08, 30 * (.68 if kind == 'bundle' else .92) * 1.08, .6, (0 if kind == 'bundle' else 3.2) - .5); in_two(kind, things, t)
