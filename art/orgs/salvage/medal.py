"""六角牌：黑珐琅铜边，和烧过以后的香槟金；正中的大牌。样子照《昨日海》PV 1:35.8。
用法：SCRIPT=medal.py sky.sh <small|head|city> <black|gold> 输出.png [--in mark|frame] [--w 440]"""
import json, math, pathlib, sys
import bpy, bmesh, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; kind, tone, out = a[:3]; opt = lambda n, d: type(d)(a[a.index('--' + n) + 1]) if '--' + n in a else d
HERE = pathlib.Path(__file__).resolve().parent; R = 1 / math.sqrt(3); gold = tone == 'gold'; city = kind == 'city'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = opt('samples', 128); cy.use_denoising = True
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]; cy.device = 'GPU'
W, H = 1.12, 1.28; r = sc.render; w = opt('w', 440); r.resolution_x, r.resolution_y = w, round(w * H / W); r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = str(pathlib.Path(out).resolve()); sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('镜头', bpy.data.cameras.new('镜头')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, 0, 6); cam.data.type = 'ORTHO'; cam.data.ortho_scale = H
world = bpy.data.worlds.new('天'); sc.world = world; world.use_nodes = True; bg = world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .68, .78, 1); bg.inputs[1].default_value = .13
def area(x, y, z, sx, sy, e, c):
    d = bpy.data.lights.new('灯', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = sx, sy; d.energy = e; d.color = c; o = bpy.data.objects.new('灯', d); sc.collection.objects.link(o); o.location = (x, y, z); v = -np.array([x, y, z]); o.rotation_euler = (math.atan2(math.hypot(v[0], v[1]), -v[2]), 0, math.atan2(v[1], v[0]) - math.pi / 2)
area(1.7, 2.0, 2.1, 1.8, .6, 95, (1, .93, .78)); area(-2.2, .4, 1.6, .4, 2.2, 16, (.62, .82, 1)); area(.3, .5, 4.2, .9, 2.6, 58 if gold else 5, (1, .94, .82))
def mat(name, col, metal, rough, coat=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12; b.inputs['Base Color'].default_value = (*col, 1)
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    if metal > .2:
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 7; g = t.nodes.new('ShaderNodeNewGeometry'); t.links.new(g.outputs['Position'], n.inputs[0]); k = t.nodes.new('ShaderNodeMapRange'); k.inputs[3].default_value = rough - .10; k.inputs[4].default_value = rough + .14; t.links.new(n.outputs[0], k.inputs[0]); t.links.new(k.outputs[0], b.inputs['Roughness'])
    return m
if gold: M = dict(face=mat('面', (.56, .45, .27), .45, .44), ray=mat('纹', (.70, .59, .38), .5, .38), rim=mat('边', (.72, .58, .34), .8, .30), low=mat('底', (.26, .20, .13), .7, .45), sign=mat('记', (.12, .082, .030), .7, .40), line=mat('线', (.40, .33, .20), .7, .40))
else: M = dict(face=mat('面', (.0085, .0100, .0110), 0, .46, .22), ray=mat('纹', (.030, .046, .048), .2, .42, .3), rim=mat('边', (.36, .265, .185), .7, .34), low=mat('底', (.055, .042, .034), .6, .5), sign=mat('记', (.80, .68, .42), .55, .34), line=mat('线', (.20, .155, .115), .8, .36))
if city: M.update(teal=mat('青', (.020, .190, .200), .2, .42, .2), sea=mat('水', (.004, .040, .052), 0, .40, .25), bright=mat('水线', (.035, .40, .44), .2, .32, .4, .22), sun=mat('日', (.52, .40, .13), .75, .36), white=mat('帆', (.80, .77, .68), .1, .42), shade=mat('帆影', (.46, .45, .42), .1, .5), mirror=mat('倒影', (.10, .21, .27), .1, .4), cream=mat('字', (.80, .72, .52), .45, .34), face=mat('夜', (.0060, .0075, .0090), 0, .45, .2), rim=mat('边', (.52, .43, .25), .85, .28))
hexa = lambda s, c=(0, 0): [(c[0] + s * R * math.cos(math.pi / 2 - i * math.pi / 3), c[1] + s * R * math.sin(math.pi / 2 - i * math.pi / 3)) for i in range(6)][::-1]
def clip(P, C):
    for i in range(len(C)):                                       # C 逆时针的凸多边形
        A, B = np.array(C[i]), np.array(C[(i + 1) % len(C)]); f = lambda q: (B[0] - A[0]) * (q[1] - A[1]) - (B[1] - A[1]) * (q[0] - A[0]); Q = []
        for j in range(len(P)):
            u, v = P[j], P[(j + 1) % len(P)]; fu, fv = f(u), f(v)
            if fu >= 0: Q.append(u)
            if (fu >= 0) != (fv >= 0): t = fu / (fu - fv); Q.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
        P = Q
        if len(P) < 3: return []
    return P
def solid(k, polys, z0, z1, bevel=.004, holes=None):
    """一组多边形拉成片；倒个小角，边上才接得住光"""
    bm = bmesh.new()
    for i, P in enumerate(polys):
        if len(P) < 3: continue
        if holes: O = holes[i]; n = len(P); v0 = [[bm.verts.new((x, y, z)) for x, y in L] for z in (z0, z1) for L in (P, O)]; [bm.faces.new([A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]]) for A, B in ((v0[0], v0[2]), (v0[3], v0[1]), (v0[2], v0[3]), (v0[1], v0[0])) for j in range(n)]
        else:
            s = sum(P[j][0] * P[(j + 1) % len(P)][1] - P[(j + 1) % len(P)][0] * P[j][1] for j in range(len(P))); P = P if s > 0 else P[::-1]; n = len(P); lo = [bm.verts.new((x, y, z0)) for x, y in P]; hi = [bm.verts.new((x, y, z1)) for x, y in P]; bm.faces.new(hi); [bm.faces.new([lo[j], lo[(j + 1) % n], hi[(j + 1) % n], hi[j]]) for j in range(n)]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(k); bm.to_mesh(me); bm.free(); me.materials.append(M[k]); o = bpy.data.objects.new(k, me); sc.collection.objects.link(o)
    if bevel: q = o.modifiers.new('倒角', 'BEVEL'); q.width = bevel; q.segments = 3; q.limit_method = 'ANGLE'
    return o
E6 = hexa(.925); bar = lambda x0, y0, x1, y1, t: (lambda L, nx, ny: [(x0 + nx * t, y0 + ny * t), (x1 + nx * t, y1 + ny * t), (x1 - nx * t, y1 - ny * t), (x0 - nx * t, y0 - ny * t)])(1, *(lambda dx, dy: (-dy / math.hypot(dx, dy) / 2, dx / math.hypot(dx, dy) / 2))(x1 - x0, y1 - y0))
solid('low', [hexa(1.0)], -.05, .012, .006); solid('rim', [hexa(.995)], .0, .050, .011, [hexa(.925)]); solid('face', [E6], .0, .014, 0)
if not city:
    o = (0, -R * .52)
    for i in range(37):                                           # 放射细纹，隔一条粗一条细
        q = math.radians(-32 + i * 244 / 36); solid('ray', [clip(bar(o[0] + math.cos(q) * .10, o[1] + math.sin(q) * .10, o[0] + 1.4 * math.cos(q), o[1] + 1.4 * math.sin(q), .0085 if i % 2 else .0042), E6)], .012, .0185, .0015)
    solid('line', [hexa(.895)], .012, .024, .003, [hexa(.872)])
    if kind == 'head':                                            # 管事的牌两侧各四道翼纹，照中牌
        for s in (-1, 1):
            for i in range(4): y = .205 - i * .062; solid('rim', [[(s * .462, y - .012), (s * .462, y + .012), (s * .405, y + .016), (s * (.365 + i * .008), y - .006), (s * .400, y - .010)]], .014, .040, .004)
        solid('rim', [clip([(-.34, .335), (.30, .415), (.36, .392), (-.28, .312)], E6)], .014, .034, .003)
    c = (0, R * .13 if opt('in', 'mark') == 'frame' else R * .15)
    if opt('in', 'mark') == 'frame': solid('rim', [hexa(.70, c)], .012, .036, .005, [hexa(.655, c)])
    else:
        m = json.load(open(HERE / 'logo/mark.json'))['polys']; s = .60 / 1370; T = lambda P: [((x - 745) * s, c[1] - (y - 480) * s) for x, y in P]; cx, cy_, ro, ri, leg = m['arch']; q = np.linspace(0, math.pi, 40)
        ring = [(cx + ro, leg)] + [(cx + ro * math.cos(t), cy_ - ro * math.sin(t)) for t in q] + [(cx - ro, leg), (cx - ri, leg)] + [(cx - ri * math.cos(t), cy_ - ri * math.sin(t)) for t in q] + [(cx + ri, leg)]; x0, y0, x1, y1 = m['water']
        [solid('sign', [T(P)], .012, z, .005) for P, z in ((ring, .044), (m['arms'][0], .040), (m['arms'][1], .040), (m['key'], .054), ([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .038))]
else:
    G = lambda k, P, z0, z1, b=.003: solid(k, [clip(P, E6)], z0, z1, b); arc = lambda rad, c, n=60, t0=0, t1=math.pi: [(c[0] + rad * math.cos(t), c[1] + rad * math.sin(t)) for t in np.linspace(t0, t1, n)]; sea = -.085
    G('teal', arc(.60, (0, -.13)) + arc(.40, (0, -.17))[::-1], .012, .022)
    for i in range(13): q = math.radians(18 + i * 12); G('rim', bar(.20 * math.cos(q), sea + .20 * math.sin(q), .9 * math.cos(q), sea + .9 * math.sin(q), .0055), .012, .027, .002)
    solid('sun', [clip(arc(.225, (0, .065), 90, 0, 2 * math.pi)[:-1], [(-1, sea), (1, sea), (1, 1), (-1, 1)])], .012, .040, .006)
    for rad in (.085, .130): P = arc(rad, (0, .065), 60, .0, 2 * math.pi)[:-1]; solid('low', [P], .036, .0415, 0, [arc(rad - .004, (0, .065), 60, 0, 2 * math.pi)[:-1]])
    for i in range(10): q = i * math.pi / 5; solid('low', [bar(.085 * math.cos(q), .065 + .085 * math.sin(q), .215 * math.cos(q), .065 + .215 * math.sin(q), .004)], .036, .0415, 0)
    houses = np.random.default_rng(5); x = -.44
    while x < .44: wd = houses.uniform(.018, .042); h = houses.uniform(.02, .095) * (1 - abs(x) * .7); G('line', [(x, sea), (x + wd, sea), (x + wd, sea + h), (x + wd / 2, sea + h + (.014 if houses.random() < .3 else 0)), (x, sea + h)], .012, .046); x += wd + .004
    for s in (-1, 1):                                             # 两边各两座双臂起重机
        for x0, x1, y1, z in ((.215, .47, .115, .062), (.315, .50, .030, .072), (.335, .200, .080, .068)): L = bar(s * x0, sea + .005, s * x1, sea + y1 + .02, .030); G('white', L, .04, z, .004); G('low', bar(s * (x0 + (x1 - x0) * .12), sea + .005 + (y1 + .015) * .12, s * (x0 + (x1 - x0) * .9), sea + .005 + (y1 + .015) * .9, .006), z - .004, z + .002, 0)
        solid('sun', [arc(.030, (s * .325, sea + .012), 30, 0, 2 * math.pi)[:-1]], .05, .080, .004)
    prof = [(sea, .150), (-.02, .112), (.06, .083), (.14, .060), (.20, .047), (.225, .030), (.30, .020), (.36, .011), (.425, .003)]; wdt = lambda y: np.interp(y, [q[0] for q in prof], [q[1] for q in prof]); ys = np.linspace(sea, .425, 26)          # 白塔：一片片收拢的帆
    for i in range(9):
        u0, u1 = -1 + i * 2 / 9, -1 + (i + 1) * 2 / 9; um = (u0 + u1) / 2; solid('white', [[(wdt(y) * u0 * 1.0, y) for y in ys] + [(wdt(y) * (u0 * .35 + u1 * .65), y) for y in ys[::-1]]], .05, .100 - abs(um) * .035, .003); solid('shade', [[(wdt(y) * (u0 * .35 + u1 * .65), y) for y in ys] + [(wdt(y) * u1, y) for y in ys[::-1]]], .05, .088 - abs(um) * .035, .002)
    solid('sun', [[(-.052, .196), (.052, .196), (.046, .212), (-.046, .212)]], .08, .108, .003)
    G('sea', [(-1, sea), (1, sea), (1, -1), (-1, -1)], .012, .030, 0); G('bright', [(-1, sea + .006), (1, sea + .006), (1, sea - .022), (-1, sea - .022)], .02, .050)
    for i, (y0, y1) in enumerate(((.030, .052), (.060, .078), (.350, .362), (.385, .394))): k = 1 if i < 2 else .55; G('mirror', [(-.135 * k + .01 * i, sea - y0), (.135 * k, sea - y0), (.125 * k, sea - y1), (-.120 * k, sea - y1)], .026, .034, .002)
    t = json.load(open(HERE / 'out/title.json')); s = .755 / t['size'][0]; [solid('cream', [[((x - t['size'][0] / 2) * s, sea - .092 - y * s) for x, y in P]], .028, .050, .0022) for P in t['polys']]
    for y, k in ((-.385, .16), (-.412, .10), (-.436, .05)): solid('bright', [bar(-k, y, k, y, .0045)], .026, .034, .001)
bpy.ops.render.render(write_still=True); print('出图', out)
