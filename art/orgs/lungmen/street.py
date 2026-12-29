"""龙门的夜街（档位 2 精修版：锚定鹰角 Avg_bg_bg_lmstreet_1.png 与 Avg_bg_bg_rooftop_2.png）：
- 雨后深暗湿沥青：整路保持深湿暗底（#030408–#0c0e15），水洼（Roughness 0.035–0.055）与湿沥青（Roughness 0.16–0.28 + 高频细粒凹凸 + 纵向拉丝）柔和过渡，拉出纵向流动的彩色霓虹倒影带，绝不出现灰白斑块；
- 楼体真实结构：港式旧商住楼（深凹 0.28m 窗洞、反光玻璃、百叶窗帘、洗石米砖缝与竖向雨渍、真正挖空的底层暖光骑楼橱窗）+ 中远景密集分层玻璃幕墙摩天楼群；
- 港式立体霓虹群：前景（y < 36m）保持深暗克制不抢 5 块功能牌与 20 枚头像；中远景（y = 36–128m）高密错落悬挂深底色细灯管霓虹框与大型立面广告屏（严禁使用关系线专用粉紫 #ff5fd6）。
用法：art/orgs/lungmen/street.sh wide|tall [倍数] [采样] [哪几遍]      产物 out/orgs/lungmen/street_<wide|tall>_<遍>.npz"""
import bpy, math, pathlib, random, sys, json
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[3]
A = sys.argv[sys.argv.index('--') + 1:]
which, zoom, samples = A[0], float(A[1]), int(A[2])
only = [v for v in (A[3] if len(A) > 3 else '').split(',') if v]
G = json.loads((pathlib.Path(__file__).parent / 'layout.json').read_text())[which]
W, H = G['size']; VX, VY = G['vp']; F, EYE, HALF = G['focal'], G['eye'], G['half']; WALL = HALF + G['walk']

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; R = random.Random(41); M, EM, buf = {}, {}, {}

def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return (*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1)

def node(m, k, **kw):
    n = m.node_tree.nodes.new(k)
    for a, v in kw.items():
        setattr(n, a, v)
    return n

def mat(name, a, b=None, rough=.65, metal=0, grain=(1.2, 1.2, .5), bump=0, rough2=None, coat=0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin(a); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if 'Specular IOR Level' in p.inputs: p.inputs['Specular IOR Level'].default_value = spec
    if coat and 'Coat Weight' in p.inputs: p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .06
    if b or bump or rough2:
        g = node(m, 'ShaderNodeNewGeometry'); mp = node(m, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = grain; t.links.new(g.outputs['Position'], mp.inputs[0])
        z = node(m, 'ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1; z.inputs['Detail'].default_value = 7; z.inputs['Roughness'].default_value = .64; t.links.new(mp.outputs[0], z.inputs['Vector'])
        if b:
            r = node(m, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .70
            r.color_ramp.elements[0].color = lin(a); r.color_ramp.elements[1].color = lin(b)
            t.links.new(z.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], p.inputs['Base Color'])
        if rough2:
            q = node(m, 'ShaderNodeMapRange'); q.inputs[1].default_value = .38; q.inputs[2].default_value = .64
            q.inputs[3].default_value = rough; q.inputs[4].default_value = rough2
            t.links.new(z.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], p.inputs['Roughness'])
        if bump:
            u = node(m, 'ShaderNodeBump'); u.inputs['Distance'].default_value = bump
            z2 = node(m, 'ShaderNodeTexNoise'); z2.inputs['Scale'].default_value = 14; z2.inputs['Detail'].default_value = 6; z2.inputs['Roughness'].default_value = .68
            t.links.new(g.outputs['Position'], z2.inputs['Vector']); t.links.new(z2.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], p.inputs['Normal'])
    M[name] = m

def make_hk_wall(name, col_dark, col_mid, tile_scale=1.6):
    """港式旧商住楼外墙：深暗基底 + 细密马赛克/洗石米分格 + 竖向经年雨水污渍（Grime Streaks）"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    p.inputs['Metallic'].default_value = 0.04
    g = node(m, 'ShaderNodeNewGeometry')
    mp_grime = node(m, 'ShaderNodeMapping'); mp_grime.inputs['Scale'].default_value = (2.2, 2.2, 0.14)
    t.links.new(g.outputs['Position'], mp_grime.inputs[0])
    n_grime = node(m, 'ShaderNodeTexNoise'); n_grime.inputs['Scale'].default_value = 1.0; n_grime.inputs['Detail'].default_value = 8; n_grime.inputs['Roughness'].default_value = .66
    t.links.new(mp_grime.outputs[0], n_grime.inputs['Vector'])
    cr_grime = node(m, 'ShaderNodeValToRGB'); cr_grime.color_ramp.elements[0].position = .36; cr_grime.color_ramp.elements[1].position = .68
    cr_grime.color_ramp.elements[0].color = lin(col_dark); cr_grime.color_ramp.elements[1].color = lin(col_mid)
    t.links.new(n_grime.outputs[0], cr_grime.inputs[0])
    sep = node(m, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sep.inputs[0])
    comb = node(m, 'ShaderNodeCombineXYZ'); add_xy = node(m, 'ShaderNodeMath', operation='ADD')
    t.links.new(sep.outputs['X'], add_xy.inputs[0]); t.links.new(sep.outputs['Y'], add_xy.inputs[1])
    t.links.new(add_xy.outputs[0], comb.inputs['X']); t.links.new(sep.outputs['Z'], comb.inputs['Y'])
    brk = node(m, 'ShaderNodeTexBrick'); brk.inputs['Scale'].default_value = tile_scale; brk.inputs['Mortar Size'].default_value = .024; brk.inputs['Mortar Smooth'].default_value = .15
    brk.inputs['Brick Width'].default_value = .65; brk.inputs['Row Height'].default_value = .32
    brk.inputs['Color1'].default_value = (1, 1, 1, 1); brk.inputs['Color2'].default_value = (.82, .84, .88, 1); brk.inputs['Mortar'].default_value = (.40, .42, .48, 1)
    t.links.new(comb.outputs[0], brk.inputs['Vector'])
    mix_col = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mix_col.inputs['Factor'].default_value = .55
    t.links.new(cr_grime.outputs[0], mix_col.inputs['A']); t.links.new(brk.outputs['Color'], mix_col.inputs['B'])
    t.links.new(mix_col.outputs['Result'], p.inputs['Base Color'])
    rmap = node(m, 'ShaderNodeMapRange'); rmap.inputs[1].default_value = .34; rmap.inputs[2].default_value = .68; rmap.inputs[3].default_value = .42; rmap.inputs[4].default_value = .82
    t.links.new(n_grime.outputs[0], rmap.inputs[0]); t.links.new(rmap.outputs[0], p.inputs['Roughness'])
    n_fine = node(m, 'ShaderNodeTexNoise'); n_fine.inputs['Scale'].default_value = 18; n_fine.inputs['Detail'].default_value = 6
    t.links.new(g.outputs['Position'], n_fine.inputs['Vector'])
    b_mix = node(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); b_mix.inputs[1].default_value = .35
    t.links.new(n_fine.outputs[0], b_mix.inputs[0]); t.links.new(brk.outputs['Fac'], b_mix.inputs[2])
    bump = node(m, 'ShaderNodeBump'); bump.inputs['Distance'].default_value = .012
    t.links.new(b_mix.outputs[0], bump.inputs['Height']); t.links.new(bump.outputs[0], p.inputs['Normal'])
    M[name] = m

def make_wet_road():
    """真实雨夜湿沥青（对照 lmstreet_1）：全路深暗湿润（#030408–#0b0d14），水洼（Roughness 0.04 + 极微涟漪）与湿沥青（Roughness 0.16–0.28 + 细密颗粒凹凸与纵向拉丝）柔和融合，拉出纵向流动的彩色光带"""
    m = bpy.data.materials.new('road'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    if 'Specular IOR Level' in p.inputs: p.inputs['Specular IOR Level'].default_value = .68
    if 'Coat Weight' in p.inputs: p.inputs['Coat Weight'].default_value = .35; p.inputs['Coat Roughness'].default_value = .06
    g = node(m, 'ShaderNodeNewGeometry')
    # 1. 有机水洼分布（沿 Y 方向适度拉伸 + 边缘高频打散，绝不出现生硬贴纸轮廓）
    mp_pud = node(m, 'ShaderNodeMapping'); mp_pud.inputs['Scale'].default_value = (.32, .11, .5)
    t.links.new(g.outputs['Position'], mp_pud.inputs[0])
    n_pud = node(m, 'ShaderNodeTexNoise'); n_pud.inputs['Scale'].default_value = 1.0; n_pud.inputs['Detail'].default_value = 8; n_pud.inputs['Roughness'].default_value = .62
    t.links.new(mp_pud.outputs[0], n_pud.inputs['Vector'])
    sep = node(m, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], sep.inputs[0])
    abs_x = node(m, 'ShaderNodeMath', operation='ABSOLUTE'); t.links.new(sep.outputs['X'], abs_x.inputs[0])
    # 路沿略低更容易汇水
    gutter = node(m, 'ShaderNodeMapRange'); gutter.inputs[1].default_value = 0.0; gutter.inputs[2].default_value = HALF; gutter.inputs[3].default_value = .03; gutter.inputs[4].default_value = -.07
    t.links.new(abs_x.outputs[0], gutter.inputs[0])
    pud_sum = node(m, 'ShaderNodeMath', operation='ADD')
    t.links.new(n_pud.outputs[0], pud_sum.inputs[0]); t.links.new(gutter.outputs[0], pud_sum.inputs[1])
    # 柔和自然过渡：0 = 积水洼，1 = 湿润沥青
    cr_pud = node(m, 'ShaderNodeValToRGB')
    cr_pud.color_ramp.elements[0].position = .36; cr_pud.color_ramp.elements[0].color = (0, 0, 0, 1)
    cr_pud.color_ramp.elements[1].position = .58; cr_pud.color_ramp.elements[1].color = (1, 1, 1, 1)
    t.links.new(pud_sum.outputs[0], cr_pud.inputs[0])
    # 2. 深暗湿基色：全路保持深黑蓝灰，杜绝发白发灰
    n_col = node(m, 'ShaderNodeTexNoise'); n_col.inputs['Scale'].default_value = 2.4; n_col.inputs['Detail'].default_value = 7
    t.links.new(g.outputs['Position'], n_col.inputs['Vector'])
    cr_asp = node(m, 'ShaderNodeValToRGB'); cr_asp.color_ramp.elements[0].position = .28; cr_asp.color_ramp.elements[1].position = .74
    cr_asp.color_ramp.elements[0].color = lin('#05060b'); cr_asp.color_ramp.elements[1].color = lin('#0c0e16')
    t.links.new(n_col.outputs[0], cr_asp.inputs[0])
    mix_bc = node(m, 'ShaderNodeMix', data_type='RGBA'); mix_bc.inputs['A'].default_value = lin('#030407')
    t.links.new(cr_pud.outputs[0], mix_bc.inputs['Factor']); t.links.new(cr_asp.outputs[0], mix_bc.inputs['B'])
    t.links.new(mix_bc.outputs['Result'], p.inputs['Base Color'])
    # 3. 紧致湿润粗糙度区间：水洼 0.042，湿沥青 0.16–0.28（带沿车道纵向拉伸，把点光源拉成竖向水光带）
    mp_str = node(m, 'ShaderNodeMapping'); mp_str.inputs['Scale'].default_value = (2.8, .35, 1.0)
    t.links.new(g.outputs['Position'], mp_str.inputs[0])
    n_str = node(m, 'ShaderNodeTexNoise'); n_str.inputs['Scale'].default_value = 1.6; n_str.inputs['Detail'].default_value = 7; n_str.inputs['Roughness'].default_value = .65
    t.links.new(mp_str.outputs[0], n_str.inputs['Vector'])
    asp_r = node(m, 'ShaderNodeMapRange'); asp_r.inputs[1].default_value = .30; asp_r.inputs[2].default_value = .70; asp_r.inputs[3].default_value = .16; asp_r.inputs[4].default_value = .29
    t.links.new(n_str.outputs[0], asp_r.inputs[0])
    mix_r = node(m, 'ShaderNodeMix', data_type='FLOAT'); mix_r.inputs['A'].default_value = .042
    t.links.new(cr_pud.outputs[0], mix_r.inputs['Factor']); t.links.new(asp_r.outputs[0], mix_r.inputs['B'])
    t.links.new(mix_r.outputs[0], p.inputs['Roughness'])
    # 4. 凹凸：水洼保留极轻微起伏（0.0007，让水面倒影略带呼吸感不死板），湿沥青高频粗颗粒（Scale=115, Distance=0.0045）
    n_grain = node(m, 'ShaderNodeTexNoise'); n_grain.inputs['Scale'].default_value = 115.0; n_grain.inputs['Detail'].default_value = 10; n_grain.inputs['Roughness'].default_value = .72
    t.links.new(g.outputs['Position'], n_grain.inputs['Vector'])
    b_scale = node(m, 'ShaderNodeMapRange'); b_scale.inputs[1].default_value = 0.0; b_scale.inputs[2].default_value = 1.0; b_scale.inputs[3].default_value = .15; b_scale.inputs[4].default_value = 1.0
    t.links.new(cr_pud.outputs[0], b_scale.inputs[0])
    bump_h = node(m, 'ShaderNodeMath', operation='MULTIPLY')
    t.links.new(n_grain.outputs[0], bump_h.inputs[0]); t.links.new(b_scale.outputs[0], bump_h.inputs[1])
    bump = node(m, 'ShaderNodeBump'); bump.inputs['Distance'].default_value = .0045
    t.links.new(bump_h.outputs[0], bump.inputs['Height']); t.links.new(bump.outputs[0], p.inputs['Normal'])
    M['road'] = m

def make_wet_sidewalk():
    """雨夜人行道：0.45m 方形水泥砖缝 + 湿润反光"""
    m = bpy.data.materials.new('walk'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    g = node(m, 'ShaderNodeNewGeometry')
    brk = node(m, 'ShaderNodeTexBrick'); brk.inputs['Scale'].default_value = 2.2; brk.inputs['Brick Width'].default_value = 1.0; brk.inputs['Row Height'].default_value = 1.0
    brk.inputs['Mortar Size'].default_value = .022; brk.inputs['Mortar Smooth'].default_value = .25
    brk.inputs['Color1'].default_value = lin('#0c0e18'); brk.inputs['Color2'].default_value = lin('#131622'); brk.inputs['Mortar'].default_value = lin('#04050a')
    t.links.new(g.outputs['Position'], brk.inputs['Vector'])
    t.links.new(brk.outputs['Color'], p.inputs['Base Color'])
    n_w = node(m, 'ShaderNodeTexNoise'); n_w.inputs['Scale'].default_value = .45; n_w.inputs['Detail'].default_value = 6
    t.links.new(g.outputs['Position'], n_w.inputs['Vector'])
    rmap = node(m, 'ShaderNodeMapRange'); rmap.inputs[1].default_value = .36; rmap.inputs[2].default_value = .62; rmap.inputs[3].default_value = .06; rmap.inputs[4].default_value = .32
    t.links.new(n_w.outputs[0], rmap.inputs[0]); t.links.new(rmap.outputs[0], p.inputs['Roughness'])
    bump = node(m, 'ShaderNodeBump'); bump.inputs['Distance'].default_value = .0045
    t.links.new(brk.outputs['Fac'], bump.inputs['Height']); t.links.new(bump.outputs[0], p.inputs['Normal'])
    M['walk'] = m

def make_worn_paint():
    """有剥落磨损的车道白漆：22% 随机磨耗露出湿暗沥青"""
    m = bpy.data.materials.new('paint'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    g = node(m, 'ShaderNodeNewGeometry')
    n = node(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 4.2; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .72
    t.links.new(g.outputs['Position'], n.inputs['Vector'])
    cr = node(m, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .38; cr.color_ramp.elements[0].color = lin('#0a0c14')
    cr.color_ramp.elements[1].position = .48; cr.color_ramp.elements[1].color = lin('#787c8a')
    t.links.new(n.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], p.inputs['Base Color'])
    rmap = node(m, 'ShaderNodeMapRange'); rmap.inputs[1].default_value = .38; rmap.inputs[2].default_value = .48; rmap.inputs[3].default_value = .14; rmap.inputs[4].default_value = .32
    t.links.new(n.outputs[0], rmap.inputs[0]); t.links.new(rmap.outputs[0], p.inputs['Roughness'])
    M['paint'] = m

def make_curtain_glass():
    """摩天楼深色反光玻璃幕墙：深邃低反照率，保留建筑立面玻璃镜面层次"""
    m = bpy.data.materials.new('curtain'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = lin('#050812'); p.inputs['Metallic'].default_value = .28; p.inputs['Roughness'].default_value = .11
    if 'Specular IOR Level' in p.inputs: p.inputs['Specular IOR Level'].default_value = .65
    if 'Coat Weight' in p.inputs: p.inputs['Coat Weight'].default_value = .45; p.inputs['Coat Roughness'].default_value = .05
    g = node(m, 'ShaderNodeNewGeometry')
    n = node(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 2
    t.links.new(g.outputs['Position'], n.inputs['Vector'])
    bump = node(m, 'ShaderNodeBump'); bump.inputs['Distance'].default_value = .0015
    t.links.new(n.outputs[0], bump.inputs['Height']); t.links.new(bump.outputs[0], p.inputs['Normal'])
    M['curtain'] = m

def glow(name, h, power, group='base'):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (.008, .009, .014, 1); p.inputs['Emission Color'].default_value = lin(h); p.inputs['Emission Strength'].default_value = power
    M[name] = m; EM[name] = (p, power, group)

# 注册材质
make_hk_wall('wall0', '#0a0d18', '#161c2e', 1.8)
make_hk_wall('wall1', '#0d0e1a', '#1a192a', 1.5)
make_hk_wall('wall2', '#080e18', '#121d2d', 2.0)
make_hk_wall('wall3', '#100e18', '#1e1926', 1.4)
make_hk_wall('wall4', '#0b0c16', '#161826', 1.7)
make_wet_road(); make_wet_sidewalk(); make_worn_paint(); make_curtain_glass()

mat('trim', '#181c2c', '#262b40', .62, metal=.14, bump=.008)
mat('dark', '#05060b', rough=.46)
mat('steel', '#161a28', '#24293d', .32, metal=.74, bump=.003)
mat('mullion', '#161b2a', '#232a40', .34, metal=.70)
mat('glass', '#040710', rough=.05, metal=.20, coat=.65, spec=.8)
mat('ac', '#242838', '#383d52', .56, metal=.25, bump=.005)
mat('pipe', '#191d2c', rough=.42, metal=.45)
mat('shutter', '#1e2334', '#31384e', .36, metal=.66, bump=.004)
mat('yellow', '#a8781c', '#704e12', .38, bump=.003)
mat('awn0', '#32141c', '#1e0b10', .76)
mat('awn1', '#102832', '#091820', .76)
mat('awn2', '#302616', '#1c160c', .76)
mat('car', '#14121c', rough=.10, metal=.48, coat=.85)
mat('blind', '#0e111b', rough=.75)
mat('shop_in', '#1c1410', '#2b1e16', .75)
# 招牌深色底板（红、蓝、青、暗金、黑），让细灯管亮在深色牌面上，而不是整块荧光色板！
mat('sb_red', '#24070d', rough=.35, metal=.15)
mat('sb_blu', '#07122a', rough=.35, metal=.15)
mat('sb_cyn', '#061c22', rough=.35, metal=.15)
mat('sb_org', '#241206', rough=.35, metal=.15)
mat('sb_grn', '#071f13', rough=.35, metal=.15)
mat('sb_blk', '#090b14', rough=.30, metal=.20)

# 发光材质（严格禁用关系线专用的粉紫 #ff5fd6）
for n, h, p in (
    ('win0', '#ffc478', 1.8), ('win1', '#ffdea8', 1.35), ('win2', '#92c0ff', 1.15), ('win3', '#7ae0dc', 1.1),
    ('shop0', '#ffa442', 2.6), ('shop1', '#ffce84', 2.2), ('shop2', '#92e2ec', 1.8),
    ('near0', '#ffa648', 1.6), ('near1', '#ffc97e', 1.3),
    # 港式立体灯管色（用细灯管+深色底板组合，既明亮锐利又不成块刺眼）
    ('neo_red', '#ff3246', 4.6), ('neo_org', '#ff9024', 4.2), ('neo_blu', '#2484ff', 4.8),
    ('neo_cyn', '#5cecf5', 3.8), ('neo_grn', '#34de76', 3.4), ('neo_yel', '#ffd448', 3.8), ('neo_wht', '#d8e6ff', 3.0),
    # 柔和背光灯箱（远景商业屏，对比 lmstreet_1 的蓝红大屏）
    ('lb_blu', '#1e76ff', 2.4), ('lb_red', '#e62e44', 2.2), ('lb_org', '#e88224', 2.0), ('lb_cyn', '#34b8cc', 1.8),
    ('fasc_dim', '#c8a878', .65), ('fasc_cyn', '#68b4c4', .60), ('fasc_red', '#c44a50', .65),
    ('lamp', '#dce8ff', 28), ('tail', '#ff2818', 22), ('beacon', '#ff2034', 18),
    ('far', '#ffc884', 2.2), ('far2', '#82c8ff', 2.0), ('far3', '#ffe4b4', 1.8),
    ('strip_c', '#32b8ff', 3.2), ('strip_w', '#bcd8ff', 2.4), ('strip_r', '#ff344a', 3.4),
):
    glow(n, h, p)

def box(m, x0, x1, y0, y1, z0, z1):
    v, f = buf.setdefault(m, ([], [])); k = len(v); x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    v += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f += [tuple(k + i for i in q) for q in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]

def facade(side, y0, y1, h, wall, modern=False):
    """临街建筑：底层真正挖空的暖光骑楼商铺（灯光照出到湿人行道）+ 上部 0.28m 深凹窗洞与反光玻璃"""
    X = side * WALL
    I = lambda a, b: (X - side * a, X - side * b)  # 正值向街心伸出，负值向楼体内部凹进
    g = 4.5; fl = 3.05
    # 上层主体墙在 z=g..h（退后 0.28m）；底层墙退后 1.05m，给骑楼橱窗留出真正中空的 1.05m 进深！
    box(wall, X + side * 1.05, X + side * 14, y0, y1, 0, g)
    box(wall, X + side * .28, X + side * 14, y0, y1, g, h)

    # 底层骑楼商铺
    u = max(1, round((y1 - y0) / R.uniform(4.4, 6.2))); uw = (y1 - y0) / u
    for i in range(u):
        a, b = y0 + i * uw + .24, y0 + (i + 1) * uw - .24
        # 铺间骑楼立柱（从 X 伸进到 X+1.05）
        box(wall, *I(0, -1.05), y0 + i * uw, a, 0, g)
        box(wall, *I(0, -1.05), b, y0 + (i + 1) * uw, 0, g)
        box('shop_in', *I(-1.02, -.92), a, b, .08, 3.45)  # 室内真正后壁
        box('shop_in', *I(0, -1.02), a, b, 3.40, 3.55)    # 室内天花顶板
        box('shop_in', *I(0, -1.02), a, b, .08, .22)      # 室内地台
        if R.random() < .66:
            # 真正中空照明的橱窗：室内顶灯管 + 内壁局部柔光 + 前景货架剪影 + 外层金属细框
            lm = R.choice(('shop0', 'shop0', 'shop1', 'shop2')) if b > 18 else R.choice(('near0', 'near1'))
            box(lm, *I(-.35, -.68), a + .20, b - .20, 3.16, 3.34)   # 室内顶灯（向下照亮橱窗与人行道！）
            box(lm, *I(-.86, -.92), a + .35, b - .35, 1.35, 2.75)   # 室内后壁光板
            for q in range(R.randint(3, 6)):
                c = R.uniform(a + .35, b - .35)
                box('dark', *I(-.28, -.60), c - R.uniform(.14, .42), c + R.uniform(.14, .42), .68, R.uniform(1.3, 2.30))
            box('steel', *I(0, -.12), a, b, .08, .66)
            box('steel', *I(0, -.14), a, b, 2.72, 2.82)
            for q in range(1, 4):
                yy = a + (b - a) * q / 4
                box('steel', *I(0, -.14), yy - .035, yy + .035, .66, 3.40)
        else:
            # 金属拉闸门
            for q in range(16):
                box('shutter', *I(-.06, -.12 - .025 * (q % 2)), a, b, .10 + q * .20, .28 + q * .20)
        if R.random() < .72:  # 雨篷
            am = R.choice(('awn0', 'awn1', 'awn2', 'steel'))
            for q in range(6):
                box(am, *I(.04 + q * .22, .28 + q * .22), a - .06, b + .06, 3.52 - q * .085, 3.58 - q * .085)
            box('steel', *I(1.32, 1.38), a - .06, b + .06, 2.86, 3.05)
        # 铺面上方横匾：前景（y < 34m）压暗克制，只留细光边；中远景渐亮
        if R.random() < .74:
            box('steel', *I(0, .20), a, b, 3.64, 4.30)
            if (a + b) / 2 < 34:
                box('sb_blk', *I(.20, .23), a + .08, b - .08, 3.70, 4.24)
                fm = R.choice(('fasc_dim', 'fasc_cyn', 'fasc_red'))
                box(fm, *I(.23, .25), a + .18, b - .18, 3.92, 4.02)
            else:
                sb, fm = R.choice((('sb_red', 'neo_red'), ('sb_org', 'neo_org'), ('sb_blu', 'neo_blu'), ('sb_cyn', 'neo_cyn'), ('sb_blk', 'neo_yel')))
                box(sb, *I(.20, .23), a + .08, b - .08, 3.70, 4.24)
                box(fm, *I(.23, .25), a + .12, b - .12, 3.73, 3.79)
                box(fm, *I(.23, .25), a + .12, b - .12, 4.15, 4.21)
                for q in range(4):
                    cc = a + (b - a) * (q + .5) / 4
                    box(fm, *I(.23, .25), cc - .16, cc + .16, 3.88, 4.06)
    box('trim', *I(0, .48), y0, y1, g, g + .20)

    nf = int((h - g - .8) / fl)
    if modern:
        box('curtain', *I(.04, -.26), y0 + .15, y1 - .15, g + .2, h - .2)
        n_col = max(3, round((y1 - y0) / 1.9))
        for i in range(n_col + 1):
            yy = y0 + (y1 - y0) * i / n_col
            box('mullion', *I(.12, -.02), yy - .07, yy + .07, g + .2, h)
        for j in range(nf):
            z = g + .2 + j * fl
            box('mullion', *I(.10, -.02), y0, y1, z, z + .24)
            if R.random() < .24:
                lm = R.choice(('win0', 'win2', 'win1'))
                s0 = R.uniform(0, .35); s1 = min(1.0, s0 + R.uniform(.35, .75))
                box(lm, *I(.05, .065), y0 + (y1 - y0) * s0 + .2, y0 + (y1 - y0) * s1 - .2, z + .95, z + 1.85)
        box('trim', *I(-.1, .35), y0, y1, h, h + .45)
        return

    n = max(2, round((y1 - y0) / R.uniform(2.2, 3.0))); bw = (y1 - y0) / n
    bay = R.random() < .42; cage = R.random() < .45; style = R.choice(('tall', 'wide', 'pair'))
    for i in range(n + 1):
        yy = y0 + i * bw
        box(wall, *I(0, -.28), yy - bw * .18, yy + bw * .18, g + .2, h)
    for j in range(nf):
        z = g + .45 + j * fl
        box(wall, *I(0, -.28), y0, y1, z - .62, z)
        box('trim', *I(0, .14), y0, y1, z - .10, z + .02)
        for i in range(n):
            a, b = y0 + i * bw + bw * .18, y0 + (i + 1) * bw - bw * .18
            if b - a < .4: continue
            d = .46 if bay and i % 2 else 0
            if d:
                box(wall, *I(d, 0), a - .12, b + .12, z - .14, z + 2.02)
            box('steel', *I(d - .04, d - .12), a, b, z, z + .06)
            box('steel', *I(d - .04, d - .12), a, b, z + 1.76, z + 1.82)
            lit = R.random() < .19
            if lit:
                k = R.choice(('win0', 'win0', 'win1', 'win2', 'win3'))
                half = z + 1.76 if R.random() < .45 else z + R.uniform(.95, 1.50)
                box(k, *I(d - .16, d - .22), a + .06, b - .06, z + .06, half)
                if half < z + 1.72:
                    box('blind', *I(d - .12, d - .15), a + .04, b - .04, half, z + 1.76)
            else:
                box('glass', *I(d - .10, d - .14), a + .05, b - .05, z + .06, z + 1.76)
            for q in ((.5,) if style != 'pair' else (.33, .66)):
                yy = a + (b - a) * q
                box('steel', *I(d - .04, d - .13), yy - .028, yy + .028, z, z + 1.82)
            if R.random() < .42:
                c = R.uniform(a, max(a + .05, b - .75))
                box('ac', *I(d + .04, d + .46), c, c + .74, z - .68, z - .16)
                box('dark', *I(d + .46, d + .48), c + .10, c + .50, z - .60, z - .24)
            if cage and R.random() < .42:
                for q in range(5):
                    yy = a + (b - a) * q / 4
                    box('steel', *I(d + .02, d + .62), yy - .014, yy + .014, z - .02, z + .01)
                    box('steel', *I(d + .60, d + .62), yy - .014, yy + .014, z, z + .85)
                box('steel', *I(d + .59, d + .63), a, b, z + .84, z + .88)
    for q in range(R.randint(1, 3)):
        c = R.uniform(y0 + .4, y1 - .4)
        box('pipe', *I(0, .16), c, c + .13, 0, h)
    box('trim', *I(-.18, .28), y0, y1, h, h + .38)
    if R.random() < .65:
        c = (y0 + y1) / 2
        box('dark', X + side * 2.5, X + side * 6.5, c - 2.2, c + 2.2, h, h + 3.5)

def hang_neon(side, y, z, w, h, back_m, tube_m, accent_m=None, reach=.65, lightbox=False):
    """真正像港式霓虹的伸出灯箱：深色金属底箱 + 细亮霓虹灯管边框 + 精细内部发光笔画条（绝非整块荧光塑料板）"""
    X = side * (WALL - reach)
    # 支架与斜拉钢索
    for q in (.20, h - .24):
        box('steel', side * WALL, X, y - .035, y + .035, z + q, z + q + .06)
    box('steel', side * WALL, X - side * w * .74, y - .018, y + .018, z + h + .55, z + h + .60)
    # 深色箱体（60% 暗面托住细灯管）
    box('steel', X, X - side * w, y - .12, y + .12, z, z + h)
    if lightbox:
        # 柔和背光商业灯箱（约占 30%，类似 lmstreet_1 里的蓝/红灯箱）
        box(tube_m, X - side * .07, X - side * (w - .07), y - .145, y - .12, z + .07, z + h - .07)
        box(tube_m, X - side * .07, X - side * (w - .07), y + .12, y + .145, z + .07, z + h - .07)
        # 压入精细深色分隔与色块结构，避免纯色空白板
        if h > w:
            box('dark', X - side * .16, X - side * (w - .16), y - .16, y - .145, z + h * .14, z + h * .24)
            box('dark', X - side * .22, X - side * (w - .22), y - .16, y - .145, z + h * .55, z + h * .76)
        else:
            box('dark', X - side * (w * .15), X - side * (w * .38), y - .16, y - .145, z + h * .24, z + h * .76)
            box('dark', X - side * (w * .56), X - side * (w * .85), y - .16, y - .145, z + h * .34, z + h * .66)
        return

    # 霓虹灯管式招牌：深色底板 + 前后两面细边框灯管 + 内部细密发光笔画
    box(back_m, X - side * .05, X - side * (w - .05), y - .135, y + .135, z + .05, z + h - .05)
    t_ = .065  # 细灯管管径
    for fy0, fy1 in ((y - .175, y - .135), (y + .135, y + .175)):
        # 外框四边细霓虹管
        box(tube_m, X - side * .06, X - side * (w - .06), fy0, fy1, z + .06, z + .06 + t_)
        box(tube_m, X - side * .06, X - side * (w - .06), fy0, fy1, z + h - .06 - t_, z + h - .06)
        box(tube_m, X - side * .06, X - side * (.06 + t_), fy0, fy1, z + .06, z + h - .06)
        box(tube_m, X - side * (w - .06 - t_), X - side * (w - .06), fy0, fy1, z + .06, z + h - .06)
        # 内部细笔画（模拟汉字霓虹管节奏，用第二种颜色 accent_m 做冷暖/红黄撞色！）
        im = accent_m or tube_m
        if h > w:
            slots = max(3, min(7, round(h / .78)))
            for q in range(slots):
                cz = z + .30 + (q + .5) * (h - .60) / slots
                # 每格用 2-3 根交叉细灯管模拟方块汉字密度
                box(im, X - side * (.22 * w), X - side * (.78 * w), fy0, fy1, cz - .04, cz + .04)
                box(im, X - side * (.28 * w), X - side * (.72 * w), fy0, fy1, cz + .14, cz + .20)
                box(im, X - side * (.46 * w), X - side * (.54 * w), fy0, fy1, cz - .18, cz + .20)
        else:
            slots = max(3, min(7, round(w / .68)))
            for q in range(slots):
                cx = .26 + (q + .5) * (w - .52) / slots
                box(im, X - side * (cx - .18), X - side * (cx + .18), fy0, fy1, z + h * .46, z + h * .54)
                box(im, X - side * (cx - .14), X - side * (cx + .14), fy0, fy1, z + h * .28, z + h * .34)
                box(im, X - side * (cx - .04), X - side * (cx + .04), fy0, fy1, z + h * .26, z + h * .74)

# 两侧街景楼群
for side in (-1, 1):
    y = -9 + (3.5 if side > 0 else 0)
    idx = 0
    while y < 132:
        w = R.uniform(8.5, 14.5); far = min(1, max(0, y) / 110)
        is_mod = (y > 46 and idx % 3 == 1)
        facade(side, y, y + w - .28, R.uniform(26, 44) + 14 * far * R.random(), f'wall{R.randrange(5)}', modern=is_mod)
        y += w; idx += 1
        if y > 122: break

    # 中远景港式密集霓虹灯箱群（y = 36m 起挂，前景墙面留给 5 块真实组织牌与 20 枚头像！）
    NEON_COMBOS = (
        ('sb_red', 'neo_red', 'neo_yel', False),
        ('sb_blu', 'neo_blu', 'neo_wht', False),
        ('sb_cyn', 'neo_cyn', 'neo_wht', False),
        ('sb_org', 'neo_org', 'neo_yel', False),
        ('sb_grn', 'neo_grn', 'neo_yel', False),
        ('sb_blk', 'neo_red', 'neo_cyn', False),
        ('sb_blu', 'lb_blu', None, True),
        ('sb_red', 'lb_red', None, True),
        ('sb_org', 'lb_org', None, True),
    )
    sign_specs = (
        (36, 9.6, True), (41, 6.2, False), (46, 13.8, True), (50, 8.2, False),
        (55, 11.4, True), (60, 6.5, False), (66, 15.2, True), (71, 9.0, False),
        (76, 12.6, True), (82, 7.0, False), (88, 16.0, True), (94, 9.8, False),
        (101, 13.5, True), (108, 7.8, False), (116, 14.8, True), (124, 10.6, True),
    )
    for sy, sz, tall_ in sign_specs:
        yy = sy + R.uniform(-1.4, 1.4) + (1.0 if side > 0 else -1.0)
        sw, sh = (R.uniform(.78, 1.22), R.uniform(2.8, 5.2)) if tall_ else (R.uniform(2.2, 3.8), R.uniform(.88, 1.38))
        bm, tm, am, is_lb = R.choice(NEON_COMBOS)
        hang_neon(side, yy, sz + R.uniform(-.5, .7), sw, sh, bm, tm, am, R.uniform(.35, 1.25), lightbox=is_lb)

    X = side * HALF
    box('walk', X, side * (WALL + 1.2), -9, 138, 0, .17)
    box('trim', X - side * .22, X, -9, 138, 0, .18)
    for y in range(16, 132, 19):
        c = X + side * .72
        box('steel', c - .07, c + .07, y - .07, y + .07, .17, 8.3)
        box('steel', c - side * 2.6, c, y - .05, y + .05, 8.2, 8.3)
        box('lamp', c - side * 2.6, c - side * 1.5, y - .13, y + .13, 8.13, 8.19)
    for i in range(28):
        y = 7.2 + i * 1.5
        if side > 0 and y < 22:
            box('yellow', X + .32, X + .38, y, y + .06, .17, 1.15)
            for q in (.55, 1.1): box('yellow', X + .32, X + .38, y, y + 1.5, q, q + .05)
        elif i % 2 == 0:
            box('dark', X + side * .30 - .09, X + side * .30 + .09, y - .09, y + .09, .17, 1.0)
            box('yellow', X + side * .30 - .10, X + side * .30 + .10, y - .10, y + .10, .72, .85)

# 湿路面与磨损标线
box('road', -HALF, HALF, -9, 152, -.2, 0)
for lx in G['lanes']:
    for y in np.arange(4, 120, 6.2):
        box('paint', lx - .075, lx + .075, y, y + 2.6, 0, .004)
for s in (-1, 1):
    box('paint', s * (HALF - .55) - .06, s * (HALF - .55) + .06, -5, 132, 0, .004)

# 远处两辆车尾灯
for cx, cy in G['cars']:
    box('car', cx - .85, cx + .85, cy, cy + 4.2, .35, 1.0)
    box('car', cx - .70, cx + .70, cy + .8, cy + 3.2, 1.0, 1.55)
    box('glass', cx - .62, cx + .62, cy + .76, cy + .80, 1.05, 1.50)
    for s in (-1, 1):
        box('tail', cx + s * .72 - .16, cx + s * .72 + .16, cy - .03, cy, .66, .84)

# 尽头主楼与多层错落香港式摩天楼天际线（填满峡谷尽头左右纵深，不再是孤零零一面格子墙）
D = 150; tw = G['tower'] * D / F
def skyscraper(x, w, y, d, h, hero=False):
    box('curtain', x - w / 2, x + w / 2, y, y + d, 0, h)
    n_rib = 9 if hero else max(4, int(w / 3.0))
    for i in range(n_rib):
        rx = x - w / 2 + (i + .5) * w / n_rib
        box('mullion', rx - .22, rx + .22, y - .35, y + .05, 0, h - (1.5 if hero else .4))
    fl_h = 3.6; nf = int(h / fl_h)
    for j in range(2, nf - 1):
        if not hero or j % 2 == 0:
            box('mullion', x - w / 2 - .08, x + w / 2 + .08, y - .18, y + .02, j * fl_h, j * fl_h + .24)
        # 办公楼错落横向亮灯带（主楼全高度自然分布，不留大片死黑断层）
        prob = .40 if hero else .38
        if R.random() < prob:
            segs = R.randint(1, 3)
            for _ in range(segs):
                a0 = R.uniform(-w * .45, w * .18); a1 = min(w * .45, a0 + R.uniform(w * .14, w * .38))
                tm = R.choice(('far', 'far2', 'far3'))
                box(tm, x + a0, x + a1, y - .10, y - .02, j * fl_h + .95, j * fl_h + 2.05)
    if hero:
        box('curtain', x + w * .50, x + w * .72, y + 4, y + w * .65, 0, h * .82)
        box('curtain', x - w * .70, x - w * .50, y + 4, y + w * .65, 0, h * .92)
        for sx in (-w * .49, w * .49):
            box('strip_c', x + sx - .14, x + sx + .14, y - .48, y - .34, h * .12, h * .96)
        for q in range(6):
            e = q / 5 * w * .10
            box('mullion', x - w / 2 - e, x + w / 2 + e, y - e, y + w * .8 + e, h + q * w * .025, h + (q + 1) * w * .025)
        box('dark', x - w * .62, x + w * .62, y - w * .12, y + w, h + w * .15, h + w * .17)
    else:
        if R.random() < .60:
            sm = R.choice(('strip_c', 'strip_w', 'strip_r'))
            sx = x + R.choice((-1, 1)) * w * .47
            box(sm, sx - .18, sx + .18, y - .24, y - .05, h * .22, h * .98)
        if R.random() < .48:
            # 高层大广告屏（对照 lmstreet_1 正中远景红/蓝大屏）
            am = R.choice(('lb_red', 'lb_blu', 'lb_org', 'lb_cyn'))
            bw_ = R.uniform(w * .42, w * .76); bh_ = R.uniform(6, 15); bz = R.uniform(h * .28, h * .68)
            box(am, x - bw_ / 2, x + bw_ / 2, y - .26, y - .10, bz, min(h - 2, bz + bh_))
        if h > 58:
            box('beacon', x - .45, x + .45, y - .2, y + .6, h + .2, h + 1.1)

top = EYE + (VY - G['roof']) * D / F
skyscraper(0, tw, D, tw * .8, top, hero=True)
# 紧贴峡谷出口两侧的高密摩天楼群，让远景天际线丰满立体
for bx, bw_, by_, bh_ in (
    (-tw * .95, 18, D + 14, top * 1.12), (tw * .98, 20, D + 18, top * 1.06),
    (-tw * .52, 16, D + 38, top * 1.24), (tw * .55, 17, D + 42, top * 1.20),
    (-tw * 1.55, 22, D + 26, top * .96), (tw * 1.52, 21, D + 30, top * 1.15),
    (0, 22, D + 68, top * 1.32),
):
    skyscraper(bx, bw_, by_, 16, bh_, hero=False)
for i in range(30):
    x = R.uniform(-1, 1) * 140
    y_d = D + R.uniform(20, 100); hh = R.uniform(46, 114) * (1 - abs(x) / 300)
    skyscraper(x, R.uniform(12, 24), y_d, R.uniform(12, 20), hh, hero=False)

# 4 块组织牌照在街面与水洼上的动态溢光
SIGN = {
    'lgd': [('#58e8f0', 0, 0, 1, 1, 11)],
    'pl': [('#3462ff', 0, 0, 1, 1, 11)],
    'lee': [('#46e874', 0, 0, .56, 1, 5.5), ('#ffd038', .05, .15, .5, .8, 12), ('#ff9830', .58, .1, .42, .8, 10)],
    'gov': [('#bed0ff', .2, 0, .6, .72, 3.2), ('#bed0ff', .16, .76, .68, .24, 3.2)],
}
for k, parts in SIGN.items():
    x, y, w, h = G['signs'][k]; cx = x + w / 2; d = D - 6 if k == 'gov' else (WALL - .9) * F / abs(cx - VX); u = d / F
    for i, (c, a, b, q, r, p) in enumerate(parts):
        glow(f'{k}{i}', c, p, k); X0, Z1 = (x + a * w - VX) * u, EYE - (y + b * h - VY) * u
        me = bpy.data.meshes.new(k)
        me.from_pydata([(X0, d, Z1 - r * h * u), (X0 + q * w * u, d, Z1 - r * h * u), (X0 + q * w * u, d, Z1), (X0, d, Z1)], [], [(0, 1, 2, 3)])
        me.materials.append(M[f'{k}{i}']); o = bpy.data.objects.new(k, me); S.collection.objects.link(o); o.visible_camera = False

n = 0
for m, (v, f) in buf.items():
    me = bpy.data.meshes.new(m); me.from_pydata(v, [], f); me.materials.append(M[m])
    S.collection.objects.link(bpy.data.objects.new(m, me)); n += len(f)
print('面数', n)

w_ = bpy.data.worlds.new('w'); S.world = w_; w_.use_nodes = True
bg = w_.node_tree.nodes['Background']; bg.inputs[0].default_value = lin('#131a38')

c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); S.collection.objects.link(cam); S.camera = cam
cam.location = (0, 0, EYE); cam.rotation_euler = (math.pi / 2, 0, 0)
c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36; c.lens = 36 * F / W
c.shift_x = -(VX - W / 2) / W; c.shift_y = (VY - H / 2) / W; c.clip_end = 700

q = S.render; q.engine = 'CYCLES'; q.resolution_x, q.resolution_y = round(W * zoom), round(H * zoom)
y = S.cycles; y.samples = samples; y.use_denoising = True; y.max_bounces = 6; y.sample_clamp_indirect = 8; y.sample_clamp_direct = 0
y.caustics_reflective = y.caustics_refractive = False; y.use_light_tree = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d_ in p.devices: d_.use = True
    y.device = 'GPU'
except Exception as e:
    print('用处理器', e)

S.view_settings.view_transform = 'Raw'; V = S.view_layers[0]; V.use_pass_z = True; V.use_pass_position = True
import OpenImageIO as oiio
for name in ('base', 'gov', 'lgd', 'pl', 'lee'):
    if only and name not in only: continue
    for p_, power, group in EM.values(): p_.inputs['Emission Strength'].default_value = power if group == name else 0
    bg.inputs[1].default_value = .14 if name == 'base' else 0
    out = ROOT / f'out/orgs/lungmen/street_{which}_{name}'; im = q.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; q.filepath = str(out) + '.exr'
    bpy.ops.render.render(write_still=True)
    f = oiio.ImageInput.open(str(out) + '.exr'); L = {}; k = 0
    while f.seek_subimage(k, 0):
        s_ = f.spec(); a = f.read_image(k, 0, 0, s_.nchannels, 'float')
        for i, nm in enumerate(s_.channelnames): L[nm] = a[..., i]
        k += 1
    f.close()
    pick = lambda t_, ch: np.stack([next(v for nm, v in L.items() if t_ in nm and nm.endswith('.' + c_)) for c_ in ch], -1)
    z = next((v for nm, v in L.items() if 'Depth' in nm), None)
    pos_z = next((v for nm, v in L.items() if 'Position' in nm and nm.endswith('.Z')), None)
    extra = {}
    if name == 'base':
        extra['depth'] = z.astype(np.float32)
        if pos_z is not None: extra['pos_z'] = pos_z.astype(np.float16)
    np.savez(str(out) + '.npz', rgb=pick('Combined', 'RGB').astype(np.float16), **extra)
    pathlib.Path(str(out) + '.exr').unlink()
    print('出图', name, q.resolution_x, q.resolution_y)
