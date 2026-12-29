"""巴伦基地的料子：把 barron_ship.py 里占位的平色换成旧军舰的钢。冷黑的漆、一块板一个深浅、从缝里往下淌的锈水、磨亮的棱、缝里的积黑，船舷上刷着磨损的白 BS。
坐标先挪到船心、除以城的半径、转回船自己的朝向，下面的数和 barron_ship.py 同一把尺子。做法照 art/near/_furnace/furnace_skin.py。
BS 的遮罩 bs_mask.png 由 bs_mask.py 从 art/orgs/blacksteel/logo.py 的矢量出。"""
import bpy, math, pathlib
import barron_ship as ship
HERE = pathlib.Path(__file__).resolve().parent
lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))
SUN = (.280, .770, .574)          # 太阳：北偏东 20°，高 35°。照到的面会一片惨白，压暗一档，黑钢才是黑的


class Mat:
    def __init__(q, name, centre, size, turn):
        q.m = bpy.data.materials.new(name); q.m.use_nodes = True; q.t = q.m.node_tree; q.b = q.t.nodes['Principled BSDF']; g = q.n('ShaderNodeNewGeometry'); q.isle = g.outputs['Random Per Island']; q.normal = g.outputs['Normal']; q.size = size
        a = q.n('ShaderNodeVectorMath', operation='SUBTRACT'); q.put(a.inputs[0], g.outputs['Position']); a.inputs[1].default_value = centre; b = q.n('ShaderNodeVectorMath', operation='SCALE'); q.put(b.inputs[0], a.outputs[0]); b.inputs['Scale'].default_value = 1 / size; e = q.n('ShaderNodeVectorRotate', rotation_type='Z_AXIS'); q.put(e.inputs['Vector'], b.outputs[0]); e.inputs['Angle'].default_value = -turn; q.p = e.outputs[0]
        q.x, q.y, q.z = q.n('ShaderNodeSeparateXYZ', Vector=q.p).outputs
    def n(q, kind, **kw):
        e = q.t.nodes.new(kind)
        for k, v in kw.items(): q.put(e.inputs[k], v) if k in e.inputs else setattr(e, k, v)
        return e
    def put(q, i, v): q.t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def f(q, op, a, b=0., c=0.): e = q.n('ShaderNodeMath', operation=op); [q.put(e.inputs[i], v) for i, v in enumerate((a, b, c)[:len(e.inputs)])]; return e.outputs[0]
    def step(q, v, a, b, lo=0., hi=1.): e = q.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [q.put(e.inputs[i], x) for i, x in enumerate((v, a, b, lo, hi))]; return e.outputs[0]
    def noise(q, v, scale, detail=6, rough=.6, warp=0.): return q.n('ShaderNodeTexNoise', Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=warp).outputs[0]
    def vec(q, a, b, c): e = q.n('ShaderNodeCombineXYZ'); [q.put(e.inputs[i], v) for i, v in enumerate((a, b, c))]; return e.outputs[0]
    def dot(q, a, b): e = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.put(e.inputs[0], a); q.put(e.inputs[1], b); return e.outputs['Value']
    def mix(q, k, a, b, blend='MIX'):
        e = q.n('ShaderNodeMix', data_type='RGBA', blend_type=blend); q.put(e.inputs[0], k); [q.put(e.inputs[i], v if isinstance(v, bpy.types.NodeSocket) else (*lin(v), 1)) for i, v in ((6, a), (7, b))]; return e.outputs[2]


def letters(q):
    """船舷那一面上的 BS：这一点在不在字里（0～1）。只认朝着船舷法线、贴着那个平面的点"""
    F = ship.flank(); o = F.q[0]; u = ship.unit(ship.sub(F.q[1], o)); v = ship.unit(ship.sub(F.q[3], o)); v = ship.unit(ship.sub(v, ship.mul(u, ship.dot(u, v)))); x0, b0, w = ship.BS; a0 = (x0 - ship.X0) * F.A / (ship.X1 - ship.X0); h = w * 249.4 / 428
    d = q.n('ShaderNodeVectorMath', operation='SUBTRACT'); q.put(d.inputs[0], q.p); d.inputs[1].default_value = o; a, b, c = (q.dot(d.outputs[0], e) for e in (u, v, F.n)); g = q.n('ShaderNodeTexImage', extension='CLIP'); g.image = bpy.data.images.load(str(HERE / 'bs_mask.png'), check_existing=True); g.image.colorspace_settings.name = 'Non-Color'; q.put(g.inputs[0], q.vec(q.f('DIVIDE', q.f('SUBTRACT', a, a0), w), q.f('DIVIDE', q.f('SUBTRACT', b, b0), h), 0.))
    return q.f('MULTIPLY', g.outputs[0], q.f('MULTIPLY', q.step(c, -.004, -.002), q.step(c, .016, .012)))


def steel(q, base, rust='#4a2c1f', wear='#8d979b', rough=.55, metal=.35, eaten=.60, drip=.45, vary=.22, shade=.62, sign=False, soil=1., tread=False, wet=0., spec=.4, glint=.12):
    sh = q.f('MULTIPLY', q.isle, 37.); v = q.vec(q.f('ADD', q.x, sh), q.y, q.f('ADD', q.z, sh)); big = q.noise(v, 11, 8, .64, .5); fine = q.noise(v, 120, 6, .64); pit = q.noise(v, 420, 3, .55)
    run = q.noise(q.vec(q.f('MULTIPLY', q.x, 95.), q.f('MULTIPLY', q.y, 95.), q.f('MULTIPLY', q.z, 9.)), 1., 7, .72, .9)          # 往下淌的水痕：横着细，竖着长
    bit = q.f('ADD', q.f('ADD', big, q.f('MULTIPLY', q.f('SUBTRACT', fine, .5), .55)), q.f('MULTIPLY', q.f('SUBTRACT', run, .5), drip)); rusty = q.step(bit, eaten, eaten + .14)
    bev = q.n('ShaderNodeBevel', samples=4); bev.inputs['Radius'].default_value = .0011 * q.size; edge = q.f('SUBTRACT', 1., q.dot(bev.outputs[0], q.normal)); worn = q.f('MULTIPLY', q.step(edge, .012, .16), q.step(fine, .36, .58))
    ao = q.n('ShaderNodeAmbientOcclusion', samples=4); ao.inputs['Distance'].default_value = .012 * q.size; dirt = q.step(ao.outputs['AO'], .15, .95, 1. - .72 * soil, 1.); tint = q.step(q.isle, 0., 1., 1 - vary, 1 + vary)
    c = q.mix(q.step(q.f('ADD', big, q.f('MULTIPLY', q.f('SUBTRACT', run, .5), .7)), .32, .74), q.mix(1., base, '#b9c2c6', 'MULTIPLY'), q.mix(.10, base, wear))
    white = None
    if sign: white = q.f('MULTIPLY', letters(q), q.step(q.f('ADD', fine, q.f('MULTIPLY', q.f('SUBTRACT', run, .5), .5)), .22, .38, .35, 1.)); c = q.mix(white, c, q.mix(q.step(run, .35, .72), '#a9b3b5', '#e2e8e7'))
    c = q.mix(q.f('MULTIPLY', rusty, .82), c, q.mix(q.step(fine, .3, .7), q.mix(.5, rust, '#14100f'), rust)); c = q.mix(q.f('MULTIPLY', worn, .75), c, wear)
    tone = q.f('MULTIPLY', q.f('MULTIPLY', dirt, tint), q.step(q.dot(q.normal, SUN), .05, .60, 1., shade)); q.put(q.b.inputs['Base Color'], q.mix(1., c, q.vec(tone, tone, tone), 'MULTIPLY'))
    ro = q.f('ADD', rough, q.f('ADD', q.f('MULTIPLY', q.f('SUBTRACT', fine, .5), .35), q.f('MULTIPLY', rusty, .25))); ro = q.f('SUBTRACT', ro, q.f('ADD', q.f('MULTIPLY', worn, .15), q.f('MULTIPLY', q.step(big, .42, .60), wet))); e = q.n('ShaderNodeClamp', Value=ro, Min=.30, Max=.95); q.put(q.b.inputs['Roughness'], e.outputs[0]); matt = q.step(q.n('ShaderNodeSeparateXYZ', Vector=q.normal).outputs[2], .25, .75, 1., glint); q.put(q.b.inputs['Metallic'], q.f('MULTIPLY', q.f('MULTIPLY', metal, matt), q.f('SUBTRACT', 1., q.f('MULTIPLY', rusty, .8)))); q.put(q.b.inputs['Specular IOR Level'], q.f('MULTIPLY', matt, spec))          # 太阳在正对面、和镜头差不多高，朝天的面正好反光，不压下去甲板就是一片白；glint 是朝天的面留几成反光
    h = q.f('ADD', q.f('MULTIPLY', fine, .6), q.f('ADD', q.f('MULTIPLY', pit, .25), q.f('ADD', q.f('MULTIPLY', rusty, .5), q.f('MULTIPLY', run, .25))))
    if tread: a, w = q.f('MULTIPLY', q.x, 900.), q.f('MULTIPLY', q.y, 900.); h = q.f('ADD', h, q.f('MULTIPLY', q.step(q.f('MULTIPLY', q.f('SINE', q.f('ADD', a, w)), q.f('SINE', q.f('SUBTRACT', a, w))), .35, .75), 1.0))
    e = q.n('ShaderNodeBump', Strength=.5, Height=h); e.inputs['Distance'].default_value = .0006 * q.size; q.put(q.b.inputs['Normal'], e.outputs[0])


def glass(q): q.b.inputs['Base Color'].default_value = (*lin('#27424a'), 1); q.b.inputs['Roughness'].default_value = .18; q.b.inputs['Metallic'].default_value = .2
LOOK = {
    'hull': lambda q: steel(q, '#3d464d', sign=True), 'hull2': lambda q: steel(q, '#343d44', sign=True), 'hull3': lambda q: steel(q, '#49545a', sign=True, eaten=.57), 'under': lambda q: steel(q, '#232a2e', eaten=.62), 'trim': lambda q: steel(q, '#56626a', eaten=.60, vary=.12, sign=True), 'dark': lambda q: steel(q, '#12171a', eaten=.8, vary=.1),
    'deck': lambda q: steel(q, '#3f484d', shade=.95, tread=True, drip=.1, eaten=.62, metal=0, rough=.88), 'deck2': lambda q: steel(q, '#48535a', shade=.95, tread=True, drip=.1, eaten=.62, metal=0, rough=.88), 'road': lambda q: steel(q, '#262b2e', shade=.55, drip=.05, eaten=.78, metal=0, rough=.75, wet=.25),
    'pale': lambda q: steel(q, '#b4bcbb', '#6b4a38', '#e4e8e6', metal=0, shade=.62, eaten=.62, vary=.08), 'yellow': lambda q: steel(q, '#d39a22', '#5a3a22', '#f0c65a', metal=0, shade=.75, eaten=.64, vary=.05), 'rust': lambda q: steel(q, '#7a4630', '#4a2a1c', '#a8704e', eaten=.5, shade=.6), 'steel': lambda q: steel(q, '#7c8a90', eaten=.62, shade=.8, metal=.5, rough=.45, vary=.1, glint=.6), 'track': lambda q: steel(q, '#2a3033', '#4b3324', '#8a9294', eaten=.56, metal=.5, shade=.5), 'pipe': lambda q: steel(q, '#606b6c', '#6a3f2a', eaten=.55, vary=.25, shade=.55),
    'c1': lambda q: steel(q, '#5a6249', eaten=.6, metal=.05, shade=.6), 'c2': lambda q: steel(q, '#8a4c36', '#4c2a1d', eaten=.6, metal=.05, shade=.6), 'c3': lambda q: steel(q, '#4d5f68', eaten=.6, metal=.05, shade=.6), 'c4': lambda q: steel(q, '#a3aaa5', '#6b4a38', eaten=.6, metal=0, shade=.6), 'glass': glass}


def skin(api, city='barron'):
    q0 = {**api.L['cities'], **api.L['hamlets']}.get(city)
    if not q0 or api.only not in (None, city) or api.draft: return
    x, y = api.world(*q0['at']); centre = (x, y, api.base(q0))
    for o in list(api.scene.objects):
        k = o.name.split('.')[0][len(city):]
        if o.type != 'MESH' or not o.name.startswith(city): continue
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(32))
        if k in LOOK: q = Mat('黑船_' + k, centre, q0['r'], math.radians(q0.get('rot', 0))); LOOK[k](q); o.data.materials.clear(); o.data.materials.append(q.m)
