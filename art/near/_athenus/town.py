"""推近以后城里别的房子、城墙、草坡的料子。形状和位置一点不动，只把一片平色换成有石纹、灰泥、瓦垄的料子，棱也磨圆一点。
越远的档细节越淡（远处看不见，也免得和近景的颜色对不上）。"""
import theatre as T
DETAIL = {'1': 0., '2': 0., '3': .45, '4': .8}
STONE = {'marble': .16, 'roofw': .16, 'roofv': .2, 'stone': .2, 'stone2': .25, 'stone3': .28, 'seat': .2, 'seat2': .2, 'plaza': .25, 'tilew': .2}
WALL = ('ochre', 'ochre2', 'apricot', 'green', 'grey'); TILE = ('tile0', 'tile1', 'tile2', 'tile3', 'tiled', 'tileb', 'red'); ROCK = ('rock0', 'rock1', 'rock2', 'rock3', 'rock4'); LEAF = ('cyp', 'cyp2', 'bush', 'hedge', 'palm', 'palm2'); GRASS = ('grass0', 'grass1', 'grass2', 'grass3', 'dark0', 'dark1', 'dark2', 'earth0', 'earth1', 'earth2')


def shade(c, k): h = c.lstrip('#'); return '#' + ''.join(f'{max(0, min(255, round(int(h[i:i + 2], 16) * q))):02x}' for i, q in zip((0, 2, 4), k if isinstance(k, tuple) else (k,) * 3))


def material(bpy, K, n, k, colour, rough, emit, tag):
    """返回这种料子近看的样子；不归这里管的返回 None"""
    t = DETAIL.get(str(tag), 1.)
    if not t or emit > .1: return None
    if k in STONE: return T.limestone(bpy, K, n + k, colour, shade(colour, (.80, .78, .76)), shade(colour, (.90, .80, .66)), vary=STONE[k], pits=.8, streak=.45, dirt=.5, lichen=.45, moss=.5, rough=rough, town=t, size=.8, joints=.7 if k in ('stone', 'stone2', 'stone3', 'seat', 'seat2', 'plaza') else .4)
    q = T.Nodes(bpy, K, n + k); P = q.n('ShaderNodeTexCoord').outputs['Object']; G = q.n('ShaderNodeNewGeometry'); isl = G.outputs['Random Per Island']; N = q.n('ShaderNodeSeparateXYZ'); q.L(G.outputs['Normal'], N.inputs[0]); X = q.n('ShaderNodeSeparateXYZ'); q.L(P, X.inputs[0]); side = q.m('SUBTRACT', 1., q.ramp(q.m('ABSOLUTE', N.outputs[2]), .25, .7)); mid, fine = q.noise(P, 6, 6, .65), q.noise(P, 40, 5, .68); S = lambda a, b: q.m('MULTIPLY', q.m('SUBTRACT', a, .5), b); add = lambda *a: a[0] if len(a) == 1 else q.m('ADD', a[0], add(*a[1:]))
    if k in WALL:                                                                            # 灰泥墙：水痕、掉了皮露出底下的石头
        run = q.ramp(q.noise(q.at(P, (12, 12, .9)), 1., 4, .6), .48, .74); bare = q.ramp(add(q.noise(P, 2.6, 5, .62), S(fine, .12)), .60, .64); col = q.scale(colour, add(1.02, S(mid, .55), S(fine, .40), S(isl, .12))); col = q.mix(col, q.scale(col, .62), q.m('MULTIPLY', q.m('MULTIPLY', run, side), .7)); col = q.mix(col, q.scale(shade(colour, (.74, .74, .76)), add(1., S(fine, .9))), q.m('MULTIPLY', bare, .8)); col = q.mix(col, '#4f4437', q.m('MULTIPLY', q.ramp(q.ao(.10), .2, .85, 1., 0.), .5)); h = add(q.m('MULTIPLY', fine, .008), q.m('MULTIPLY', mid, .010), q.m('MULTIPLY', bare, -.008)); s = q.n('ShaderNodeBevel', samples=4); s.inputs[0].default_value = .016; q.bump(h, t, s.outputs[0])
    elif k in TILE:                                                                          # 瓦：一垄垄筒瓦顺着坡，横着一道道搭接
        c = q.n('ShaderNodeVectorMath', operation='CROSS_PRODUCT'); q.L(G.outputs['Normal'], c.inputs[1]); c.inputs[0].default_value = (0, 0, 1); u = q.n('ShaderNodeVectorMath', operation='NORMALIZE'); q.L(c.outputs[0], u.inputs[0]); d = q.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); q.L(u.outputs[0], d.inputs[0]); q.L(P, d.inputs[1]); row = q.m('MULTIPLY', d.outputs['Value'], 1 / .058); z = q.m('MULTIPLY', X.outputs[2], 1 / .052); roof = q.ramp(N.outputs[2], .3, .5); flat_ = q.ramp(N.outputs[2], .985, .995); roof = q.m('MULTIPLY', roof, q.m('SUBTRACT', 1., flat_))
        rib = q.m('ABSOLUTE', q.m('SINE', q.m('MULTIPLY', row, 3.14159))); lap = q.m('FRACT', add(z, S(q.noise(P, 9, 2), .5))); one = q.n('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); v = q.n('ShaderNodeCombineXYZ'); q.L(q.m('FLOOR', row), v.inputs[0]); q.L(q.m('FLOOR', z), v.inputs[1]); q.L(v.outputs[0], one.inputs['Vector']); groove = q.m('MULTIPLY', q.ramp(rib, .08, .45, 1., 0.), roof); edge = q.m('MULTIPLY', q.ramp(lap, .0, .16, 1., 0.), roof)
        col = q.scale(colour, add(1.06, S(one.outputs[0], .42), S(mid, .5), S(fine, .35), S(isl, .15))); col = q.mix(col, q.scale(shade(colour, (.86, .92, .95)), add(1., S(fine, .8))), q.m('MULTIPLY', q.ramp(q.noise(P, 3, 5, .65), .52, .70), .55)); col = q.mix(col, q.scale(colour, .34), add(q.m('MULTIPLY', groove, .75), q.m('MULTIPLY', edge, .40))); h = add(q.m('MULTIPLY', q.m('MULTIPLY', q.m('POWER', rib, .7), roof), .016), q.m('MULTIPLY', q.m('MULTIPLY', lap, roof), -.012), q.m('MULTIPLY', fine, .003)); q.bump(h, t)
    elif k in ROCK:
        cr = q.ramp(q.cells(q.at(P, (1, 1, .45)), 3.2, 'DISTANCE_TO_EDGE'), .0, .10, 1., 0.); big = q.noise(q.at(P, (1, 1, .5)), 2.4, 7, .68); col = q.scale(colour, add(1.05, S(big, .8), S(fine, .5))); col = q.mix(col, q.scale(colour, .55), q.m('MULTIPLY', cr, .4)); col = q.mix(col, '#5d6a3c', q.m('MULTIPLY', q.ramp(N.outputs[2], .55, .9), q.ramp(mid, .48, .62, 0, .6))); q.bump(add(q.m('MULTIPLY', big, .16), q.m('MULTIPLY', fine, .010), q.m('MULTIPLY', cr, -.03)), t)
    elif k in GRASS:
        # 底下的地是一格格不同绿的，走近了是一块块迷彩；近看换成同一套绿，按连续的花纹过渡，只留一点原来的深浅
        big = q.noise(P, 1.1, 6, .62); a, b, c = ('#97a45c', '#bcc47c', '#dcd8a2') if k[0] == 'g' else ('#6f8156', '#8d9e62', '#aeb673') if k[0] == 'd' else ('#645d50', '#7b7060', '#94866f'); col = q.mix(a, b, q.ramp(big, .36, .54)); col = q.mix(col, c, q.ramp(add(big, S(mid, .4)), .54, .70)); col = q.mix(col, colour, .22); col = q.scale(col, add(1.05, S(mid, .7), S(fine, .9))); q.bump(add(q.m('MULTIPLY', fine, .030), q.m('MULTIPLY', mid, .045)), t)
    elif k in LEAF: col = q.scale(colour, add(1.12, S(mid, .8), S(fine, 1.1))); q.bump(q.m('MULTIPLY', fine, .03), t)
    else: return None
    q.put(q.b.inputs['Base Color'], q.mix(colour, col, t)); q.b.inputs['Roughness'].default_value = rough; q.b.inputs['Specular IOR Level'].default_value = .2; return q.mat
