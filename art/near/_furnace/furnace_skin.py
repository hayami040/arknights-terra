"""炉身的料子：渲染前把 furnace_body.py 里那些占位的平色换成会起锈、磨亮、积灰的铁，和里面有炭火的窗。只换炉身自己的，城里别处不动。
坐标先挪到炉心、除以城的半径，下面的数和 furnace_body.py 同一把尺子（.24 是炉头的半径，.001 是一颗铆钉）。"""
import bpy, math
lin = lambda h: tuple((lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5))


class Mat:
    def __init__(q, name, centre, size):
        q.m = bpy.data.materials.new(name); q.m.use_nodes = True; q.t = q.m.node_tree; q.b = q.t.nodes['Principled BSDF']; g = q.n('ShaderNodeNewGeometry'); q.isle = g.outputs['Random Per Island']; q.normal = g.outputs['Normal']; q.size = size
        a = q.n('ShaderNodeVectorMath', operation='SUBTRACT'); q.put(a.inputs[0], g.outputs['Position']); a.inputs[1].default_value = centre; b = q.n('ShaderNodeVectorMath', operation='SCALE'); q.put(b.inputs[0], a.outputs[0]); b.inputs['Scale'].default_value = 1 / size; q.p = b.outputs[0]
        x, y, q.z = q.n('ShaderNodeSeparateXYZ', Vector=q.p).outputs; q.R = q.f('SQRT', q.f('ADD', q.f('MULTIPLY', x, x), q.f('MULTIPLY', y, y))); q.a = q.f('ARCTAN2', x, q.f('MULTIPLY', y, -1.)); q.round = q.f('MULTIPLY', q.a, .235)          # round：沿着炉壁横着走多远，正对镜头是 0
    def n(q, kind, **kw):
        e = q.t.nodes.new(kind)
        for k, v in kw.items(): q.put(e.inputs[k], v) if k in e.inputs else setattr(e, k, v)
        return e
    def put(q, i, v): q.t.links.new(v, i) if isinstance(v, bpy.types.NodeSocket) else setattr(i, 'default_value', v)
    def f(q, op, a, b=0., c=0.): e = q.n('ShaderNodeMath', operation=op); [q.put(e.inputs[i], v) for i, v in enumerate((a, b, c)[:len(e.inputs)])]; return e.outputs[0]
    def step(q, v, a, b, lo=0., hi=1.): e = q.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [q.put(e.inputs[i], x) for i, x in enumerate((v, a, b, lo, hi))]; return e.outputs[0]
    def noise(q, v, scale, detail=6, rough=.6, warp=0.): return q.n('ShaderNodeTexNoise', Vector=v, Scale=scale, Detail=detail, Roughness=rough, Distortion=warp).outputs[0]
    def vec(q, a, b, c): e = q.n('ShaderNodeCombineXYZ'); [q.put(e.inputs[i], v) for i, v in enumerate((a, b, c))]; return e.outputs[0]
    def mix(q, k, a, b, blend='MIX'):
        e = q.n('ShaderNodeMix', data_type='RGBA', blend_type=blend); q.put(e.inputs[0], k); [q.put(e.inputs[i], v if isinstance(v, bpy.types.NodeSocket) else (*lin(v), 1)) for i, v in ((6, a), (7, b))]; return e.outputs[2]
    def ramp(q, v, stops):
        e = q.n('ShaderNodeValToRGB'); q.put(e.inputs[0], v); c = e.color_ramp; [c.elements.new(.5) for _ in stops[2:]]
        for i, (p, h) in enumerate(stops): c.elements[i].position = p; c.elements[i].color = (*lin(h), 1)
        return e.outputs[0]


SUN = (.327, .899, .292)          # 太阳在北偏东、贴着地平线：照到的那一侧铁板会一片惨白，压暗一档（近景那座炉子也是黑的）
def iron(q, base, rust, wear, rough=.55, metal=.55, eaten=.52, drip=.5, vary=.28, tread=False, heat=0., plain=False):
    """旧铁：每块板深浅不一，锈一片片咬上来，从缝里往下淌，棱边磨亮，缝里积黑"""
    sh = q.f('MULTIPLY', q.isle, 31.); v = q.p if plain else q.vec(q.f('ADD', q.round, sh), q.R, q.f('ADD', q.z, sh)); big = q.noise(v, 26, 8, .66, .5); fine = q.noise(v, 210, 6, .64); pit = q.noise(v, 620, 3, .55)
    run = q.noise(q.p, 70, 7, .7, .6) if plain else q.noise(q.vec(q.f('MULTIPLY', q.round, 150.), q.f('MULTIPLY', q.R, 60.), q.f('MULTIPLY', q.z, 26.)), 1., 7, .72, 1.2); bit = q.f('ADD', q.f('ADD', big, q.f('MULTIPLY', q.f('SUBTRACT', fine, .5), .55)), q.f('MULTIPLY', q.f('SUBTRACT', run, .5), drip)); rusty = q.step(bit, eaten, eaten + .15)
    bev = q.n('ShaderNodeBevel', samples=4); bev.inputs['Radius'].default_value = .0011 * q.size; dot = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.put(dot.inputs[0], bev.outputs[0]); q.put(dot.inputs[1], q.normal); worn = q.f('MULTIPLY', q.step(q.f('SUBTRACT', 1., dot.outputs['Value']), .012, .14), q.step(fine, .34, .56))
    ao = q.n('ShaderNodeAmbientOcclusion', samples=4); ao.inputs['Distance'].default_value = .008 * q.size; dirt = q.step(ao.outputs['AO'], .10, .92, .20, 1.); cool = q.step(q.isle, .0, 1., 1 - vary, 1 + vary)
    c = q.mix(q.step(q.f('ADD', big, q.f('MULTIPLY', q.f('SUBTRACT', run, .5), .5)), .34, .72), base, q.mix(.13, base, wear)); c = q.mix(rusty, c, q.mix(q.step(fine, .3, .7), q.mix(.55, rust, '#0c0706'), rust)); c = q.mix(q.f('MULTIPLY', worn, .9), c, wear); sun = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.put(sun.inputs[0], q.normal); sun.inputs[1].default_value = SUN; tone = q.f('MULTIPLY', q.f('MULTIPLY', dirt, cool), q.step(sun.outputs['Value'], .10, .70, 1., .34)); q.put(q.b.inputs['Base Color'], q.mix(1., c, q.vec(tone, tone, tone), 'MULTIPLY'))
    ro = q.f('ADD', rough, q.f('ADD', q.f('MULTIPLY', q.f('SUBTRACT', fine, .5), .35), q.f('MULTIPLY', rusty, .28))); ro = q.f('SUBTRACT', ro, q.f('MULTIPLY', worn, .2)); clamp = q.n('ShaderNodeClamp', Value=ro, Min=.38, Max=.95); q.put(q.b.inputs['Roughness'], clamp.outputs[0]); q.put(q.b.inputs['Metallic'], q.f('MULTIPLY', metal, q.f('SUBTRACT', 1., q.f('MULTIPLY', rusty, .8))))
    h = q.f('ADD', q.f('MULTIPLY', fine, .6), q.f('ADD', q.f('MULTIPLY', pit, .25), q.f('ADD', q.f('MULTIPLY', rusty, .5), q.f('MULTIPLY', run, .25))))
    if tread: u, w = q.f('MULTIPLY', q.round, 1450.), q.f('MULTIPLY', q.f('ADD', q.R, q.z), 1450.); k = q.f('MULTIPLY', q.f('SINE', q.f('ADD', u, w)), q.f('SINE', q.f('SUBTRACT', u, w))); h = q.f('ADD', h, q.f('MULTIPLY', q.step(k, .35, .75), 1.2))          # 防滑的菱形花纹
    e = q.n('ShaderNodeBump', Strength=.55, Height=h); e.inputs['Distance'].default_value = .0006 * q.size; q.put(q.b.inputs['Normal'], e.outputs[0]); q.b.inputs['Specular IOR Level'].default_value = .4
    if heat: g = q.f('MULTIPLY', q.step(q.noise(v, 120, 5, .7), .42, .72), q.step(q.R, .2405, .2280)); q.put(q.b.inputs['Emission Color'], q.ramp(g, [(0, '#3a0a02'), (.6, '#a82a06'), (1, '#e8641c')])); q.put(q.b.inputs['Emission Strength'], q.f('MULTIPLY', g, heat))          # 挨着火的那一截烧得发红


FAR = 0.          # 远处几档 1，推近了 0：远看窗是一道道亮缝（和近景那张一样），走近了才看清里面的炭
def fire(q, hot, light, flat=False):
    """窗里的炭火：越往里越亮，靠窗口的那一沿结成暗红；一块块明暗不一。看过去是一层颜色，照到周围铁上的光另给（light）"""
    hot += .30 * FAR * (hot > .4); v = q.vec(q.round, q.R, q.z); lump = q.noise(v, 95, 4, .55, .8); crumb = q.noise(v, 330, 4, .6, .4); slow = q.noise(v, 17, 3, .5); isle = q.step(q.isle, 0., 1., -.05, .05); deep = q.f('MAXIMUM', q.f('MULTIPLY', q.step(q.R, .2345, .2170), q.step(q.R, .19, .20)), q.f('MULTIPLY', q.step(q.R, .1640, .1480), q.step(q.R, .172, .170)))
    t = q.f('ADD', q.f('MULTIPLY', q.f('SUBTRACT', lump, .5), .95), q.f('ADD', q.f('MULTIPLY', q.f('SUBTRACT', crumb, .5), .55), q.f('MULTIPLY', q.f('SUBTRACT', slow, .5), .75))); t = q.f('ADD', t, q.f('ADD', q.f('ADD', isle, hot), 0. if flat else q.f('MULTIPLY', q.f('SUBTRACT', deep, .5), .42)))
    c = q.ramp(t, [(0., '#1c0502'), (.20, '#5c1204'), (.38, '#b83206'), (.54, '#f0660f'), (.70, '#ff9f30'), (.86, '#ffd685'), (1., '#fff3d2')]); s = q.step(t, 0., 1., .10, 1.55); q.b.inputs['Base Color'].default_value = (.01, .008, .006, 1); q.b.inputs['Roughness'].default_value = 1.
    see = q.n('ShaderNodeLightPath').outputs['Is Camera Ray']; q.put(q.b.inputs['Emission Color'], q.mix(see, '#ff7a26', c)); e = q.n('ShaderNodeMix', data_type='FLOAT'); q.put(e.inputs[0], see); q.put(e.inputs[2], light); q.put(e.inputs[3], s); q.put(q.b.inputs['Emission Strength'], e.outputs[0])


LOOK = {          # 料子名：做法和颜色。底色、锈、磨亮的边
    'iron_a': lambda q: iron(q, '#1c1a1b', '#3a1c11', '#87705c', .52, .5), 'iron_b': lambda q: iron(q, '#231e1c', '#472315', '#94765c', .52, .5, .56), 'iron_c': lambda q: iron(q, '#2b1f19', '#542715', '#9a7254', .58, .45, .44, .4), 'iron_t': lambda q: iron(q, '#393330', '#4c2a1b', '#a8937c', .52, .5, .55, .35), 'iron_d': lambda q: iron(q, '#2f2824', '#452517', '#9c846c', .52, .5, .58, .2),
    'iron_p': lambda q: iron(q, '#231e1c', '#472315', '#94765c', .52, .5, .56),
    'iron_g': lambda q: iron(q, '#1a1718', '#351a0f', '#7c6653', .52, .5, .58, .3, tread=True), 'iron_s': lambda q: iron(q, '#131017', '#221617', '#5c5160', .34, .2, .66, .2), 'iron_k': lambda q: iron(q, '#0e0a09', '#200e08', '#48301f', .8, .2, .5),
    'hotiron_a': lambda q: iron(q, '#261812', '#491c0e', '#94603c', .55, .5, .48, heat=.34), 'throat_a': lambda q: iron(q, '#1d120f', '#3a190d', '#8a5a3c', .60, .35, .47, .8, .34),
    'iron_m': lambda q: iron(q, '#171211', '#331a10', '#7a5a42', .62, .35, .50, .2, plain=True), 'iron_n': lambda q: iron(q, '#1d1613', '#3c1c10', '#80604a', .62, .35, .48, .2, plain=True),
    'fire_1': lambda q: fire(q, .30, 2.0), 'fire_2': lambda q: fire(q, .46, 3.2), 'fire_3': lambda q: fire(q, .62, 4.4), 'fire_4': lambda q: fire(q, .76, 5.6), 'fire_h': lambda q: fire(q, .80, 3.6, True), 'fire_g': lambda q: fire(q, .50, 2.4, True), 'fire_n': lambda q: fire(q, .40, 1.2, True)}


def skin(api, city='kazdel'):
    global FAR; FAR = max(0., min(1., (api.L['camera']['dist'] - 38) / 30)); q0 = api.L['cities'][city]; x, y = api.world(*q0['at']); centre = (x, y, api.base(q0))
    if api.L['camera']['dist'] < 30:          # 第 5 档起镜头已经擦到炉沿那几根竖管跟前，两档里位置差太多，叠着换图会撕开：只留底座，管身跟着第 4 档淡掉
        [api.bpy.data.objects.remove(o) for o in list(api.scene.objects) if o.name.startswith(city + 'iron_p')]
    for o in list(api.scene.objects):
        k = o.name.split('.')[0][len(city):]
        if o.type != 'MESH' or not o.name.startswith(city) or k not in LOOK: continue
        q = Mat('炉身_' + k, centre, q0['r']); LOOK[k](q); o.data.materials.clear(); o.data.materials.append(q.m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(34)); print('料子', k, len(o.data.polygons))
