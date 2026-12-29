"""推进图里喀兰圣山的料子：木纹顺着每块板走，石头有斑和崩边，雪有细颗粒和风纹，花格窗是真的一格格透光。颜色还是 city_shengshan.py 里 MAT 那张表的，只在它上下浮动。
坐标用 fine.M 记的 lo（每块料自己的位置，第一个数顺着长边），单位和城一样（城的半径是 1）。"""
import bpy, numpy as np, kit as K, fine
R = 6.9          # 城的半径有几个地图单位：凹凸的高度要换成地图单位
WOOD = {'deep', 'dark', 'old', 'mid', 'red', 'red2', 'log', 'logd', 'beam', 'sign', 'sign2', 'sign3', 'crack', 'under'}; STONE = {'twall', 'tstone', 'tstone2', 'court', 'court2', 'rock', 'rock2'}; SNOW = {'snow', 'snow2', 'snowg'}
SMOOTH = {'snow': 66, 'snow2': 66, 'snowg': 66, 'ice': 80, 'gilt': 34, 'round': 40}


class N:
    def __init__(s, name): s.m, s.t, s.b, s.out = K._nodes(name); s.lo = s.new('Attribute', attribute_name='lo').outputs['Vector']; s.rand = s.new('NewGeometry').outputs['Random Per Island']
    def new(s, kind, **kw):
        n = s.t.nodes.new('ShaderNode' + kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def put(s, v, sock): s.t.links.new(v, sock) if isinstance(v, bpy.types.NodeSocket) else setattr(sock, 'default_value', v)
    def math(s, op, *a):
        n = s.new('Math', operation=op)
        for i, v in enumerate(a): s.put(v, n.inputs[i])
        return n.outputs[0]
    def at(s, scale, own=True):
        """lo 乘上三个方向的疏密；own 时每块料错开，免得块块一样"""
        n = s.new('VectorMath', operation='MULTIPLY'); s.put(s.lo, n.inputs[0]); n.inputs[1].default_value = scale; v = n.outputs[0]
        if own: q = s.new('CombineXYZ'); [s.put(s.math('MULTIPLY', s.rand, k), q.inputs[i]) for i, k in enumerate((97., 53., 31.))]; a = s.new('VectorMath', operation='ADD'); s.put(v, a.inputs[0]); s.put(q.outputs[0], a.inputs[1]); v = a.outputs[0]
        return v
    def noise(s, v, d=4, rough=.55, warp=0.): n = s.new('TexNoise'); s.put(v, n.inputs['Vector']); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = warp; return n.outputs[0]
    def span(s, v, a, b, c, d): n = s.new('MapRange', interpolation_type='SMOOTHSTEP'); [s.put(x, n.inputs[i]) for i, x in enumerate((v, a, b, c, d))]; return n.outputs[0]
    def scale(s, col, f): n = s.new('VectorMath', operation='SCALE'); s.put(col, n.inputs[0]); s.put(f, n.inputs['Scale']); return n.outputs[0]
    def mix(s, f, a, b): n = s.new('Mix', data_type='RGBA'); s.put(f, n.inputs[0]); s.put(a, n.inputs[6]); s.put(b, n.inputs[7]); return n.outputs[2]
    def bump(s, h, deep, edge=0.):
        n = s.new('Bump'); n.inputs['Distance'].default_value = deep * R; s.put(h, n.inputs['Height'])
        if edge: e = s.new('Bevel', samples=3); e.inputs['Radius'].default_value = edge * R; s.t.links.new(e.outputs[0], n.inputs['Normal'])
        s.t.links.new(n.outputs[0], s.b.inputs['Normal'])
    def done(s, col, rough, emit=0, glow=None):
        s.put(col, s.b.inputs['Base Color']); s.put(rough, s.b.inputs['Roughness']); s.b.inputs['Specular IOR Level'].default_value = .3
        if emit: s.put(glow if glow is not None else col, s.b.inputs['Emission Color']); s.put(emit, s.b.inputs['Emission Strength'])
        return s.m
rgb = lambda h: (*K.lin(h), 1)


def picture(name, a):
    h, w = a.shape; im = bpy.data.images.new(name, w, h, alpha=False); im.colorspace_settings.name = 'Non-Color'; q = np.ones((h, w, 4), np.float32); q[..., :3] = a[..., None]; im.pixels.foreach_set(q[::-1].ravel()); im.pack(); return im


def make(key, spec):
    """一种料子。spec 是 MAT 里那一行：颜色、粗糙、自发光"""
    c, rough, emit = spec; n = N('圣山' + key)
    if key in WOOD:
        slow = n.noise(n.at((3., 26., 26.)), 3, .5); f = n.math('FRACT', n.math('ADD', n.math('MULTIPLY', slow, 7.), n.math('MULTIPLY', n.noise(n.at((5., 60., 60.)), 2), 2.))); ring = n.math('ABSOLUTE', n.math('SUBTRACT', f, .5)); fibre = n.noise(n.at((14., 620., 620.)), 4, .66); blot = n.noise(n.at((22., 40., 40.)), 4, .6)
        crack = n.span(n.noise(n.at((9., 330., 330.)), 2, .5), .62, .69, 0., 1.); tone = n.math('ADD', n.math('ADD', n.math('MULTIPLY', ring, .42), n.math('MULTIPLY', fibre, .95)), n.math('MULTIPLY', blot, .70)); own = n.span(n.rand, 0., 1., .76, 1.20); k = n.math('MULTIPLY', n.math('MULTIPLY', n.span(tone, .55, 1.32, .58, 1.40), own), n.math('SUBTRACT', 1., n.math('MULTIPLY', crack, .55)))
        col = n.scale(rgb(c)[:3], k); n.bump(n.math('SUBTRACT', n.math('ADD', n.math('MULTIPLY', fibre, .7), n.math('MULTIPLY', ring, .4)), n.math('MULTIPLY', crack, 1.4)), .0007 if key.startswith('sign') else .0005, .0005); return n.done(col, rough, emit, col)
    if key in STONE:
        a = n.noise(n.at((40., 40., 40.)), 5, .62); b = n.noise(n.at((210., 210., 210.)), 3, .6); pit = n.span(n.noise(n.at((330., 330., 330.)), 2), .60, .70, 0., 1.); own = n.span(n.rand, 0., 1., .82, 1.16); k = n.math('MULTIPLY', n.math('MULTIPLY', n.span(n.math('ADD', n.math('MULTIPLY', a, .7), n.math('MULTIPLY', b, .4)), .36, .74, .68, 1.26), own), n.math('SUBTRACT', 1., n.math('MULTIPLY', pit, .30)))
        col = n.scale(rgb(c)[:3], k); n.bump(n.math('SUBTRACT', n.math('ADD', n.math('MULTIPLY', a, 1.4), n.math('MULTIPLY', b, .5)), n.math('MULTIPLY', pit, .8)), .0011, .0007); return n.done(col, n.span(a, .4, .7, max(.12, rough - .4), rough) if key.startswith('court') else rough, emit, rgb(c))
    if key in SNOW:
        a = n.noise(n.at((60., 150., 150.), False), 5, .58); b = n.noise(n.at((900., 900., 900.), False), 3, .6); k = n.span(a, .35, .7, .965, 1.03); n.bump(n.math('ADD', n.math('MULTIPLY', a, 1.), n.math('MULTIPLY', b, .22)), .00042); return n.done(n.scale(rgb(c)[:3], k), rough, emit)
    if key in ('pine', 'pine2'):
        a = n.noise(n.at((90., 90., 90.), False), 3); b = n.noise(n.at((420., 420., 420.), False), 2, .6); return n.done(n.scale(rgb(c)[:3], n.math('MULTIPLY', n.span(a, .3, .7, .70, 1.45), n.span(b, .3, .7, .75, 1.3))), rough)
    if key in ('lat', 'latd', 'band'):
        t = n.new('TexImage', image=PIC[key[:3]], interpolation='Linear', extension='REPEAT'); n.put(n.lo, t.inputs[0]); f = t.outputs[0]; q = n.new('RGBToBW'); n.put(f, q.inputs[0]); f = q.outputs[0]
        if key == 'band': n.bump(f, .0012); return n.done(n.mix(f, rgb('#2f2724'), rgb(c)), rough)
        return n.done(n.mix(f, rgb('#2a1d16'), rgb(c)), rough, n.math('MULTIPLY', f, emit), rgb(c))
    if key == 'gilt': a = n.noise(n.at((160., 160., 160.), False), 4); n.b.inputs['Metallic'].default_value = .55; return n.done(n.scale(rgb(c)[:3], n.span(a, .3, .7, .7, 1.2)), rough, emit)
    return K.paint('圣山' + key, c, rough=rough, vary=.03, emit=emit)
PIC = {}
def start(): PIC.update(lat=picture('花格', fine.lattice()), ban=picture('檐板', fine.relief_band()))
