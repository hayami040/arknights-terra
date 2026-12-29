"""给天使像打光、上料、拍照。
<Blender> -b 像.blend --python art/orgs/curia/shoot.py -- 输出文件夹 <哪几张，逗号隔开> [宽] [采样] [取景]
d_key 这样的是试看，night 首屏的分层，page 白页的两张"""
import bpy, math, sys
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]
OUT, WHAT = A[0], A[1].split(',')
WIDE = int(A[2]) if len(A) > 2 else 1920
SAMPLES = int(A[3]) if len(A) > 3 else 96
S, D = bpy.context.scene, bpy.data


# ---------- 料子 ----------
def plaster(name, colour, rough, stain=.0, grain=.25):
    """石膏：很细的砂面，加一点深浅不匀和旧痕"""
    m = D.materials.new(name); m.use_nodes = True
    N = m.node_tree; b = N.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = .25
    at = N.nodes.new('ShaderNodeTexCoord').outputs['Object']

    def noise(scale, detail=6, distort=0.):
        t = N.nodes.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail; t.inputs['Distortion'].default_value = distort
        N.links.new(at, t.inputs['Vector'])
        return t.outputs['Fac']

    def ramp(fac, lo, hi, a, b_):
        q = N.nodes.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'
        for k, val in (('From Min', lo), ('From Max', hi), ('To Min', a), ('To Max', b_)): q.inputs[k].default_value = val
        N.links.new(fac, q.inputs['Value'])
        return q.outputs['Result']

    def times(p, q):
        k = N.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'
        N.links.new(p, k.inputs[0]); N.links.new(q, k.inputs[1])
        return k.outputs[0]
    tone = times(ramp(noise(7, 5), .3, .7, 1 - stain, 1.), ramp(noise(46, 8, 1.2), .62, .72, 1., 1 - stain * 1.6))
    mix = N.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (*[c * .35 for c in colour], 1); mix.inputs['B'].default_value = (*colour, 1)
    N.links.new(tone, mix.inputs['Factor']); N.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    bump = N.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = grain; bump.inputs['Distance'].default_value = .0008
    N.links.new(noise(420, 4), bump.inputs['Height'])
    rough_ = N.nodes.new('ShaderNodeBump'); rough_.inputs['Strength'].default_value = .5; rough_.inputs['Distance'].default_value = .0010          # 手工抹的石膏，近看不是一整片平的
    N.links.new(noise(70, 5, .4), rough_.inputs['Height']); N.links.new(rough_.outputs['Normal'], bump.inputs['Normal']); N.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


def plain(name, colour, rough, metal=0., glow=0.):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if glow: b.inputs['Emission Color'].default_value = (*colour, 1); b.inputs['Emission Strength'].default_value = glow
    return m


M = {o.name: o for o in S.objects if o.type == 'MESH'}
white = plaster('plaster', (.80, .785, .75), .86, .17)
look = {'cloth': white, 'hands': white,                                             # 手和石像是同一种石膏：它暗是因为在铳的影子里，不是料子不同（用户 2026-12-28 指出）
        'gun': plain('steel', (.80, .80, .80), .42, .1), 'halo': plain('halo', (1, .74, .36), .4, 0, 3.2)}
panel = plaster('panel', (.74, .73, .70), .8, .24, .15)
for n, o in M.items():
    o.data.materials.clear(); o.data.materials.append(look.get(n, panel))
w = D.worlds.new('w'); S.world = w; w.use_nodes = True
sky = w.node_tree.nodes['Background']; sky.inputs[0].default_value = (0, 0, 0, 1)


# ---------- 光 ----------
def lamp(p, at, size, power, cone=None, blend=.9):
    l = D.lights.new('l', 'SPOT' if cone else 'AREA'); l.energy = power
    if cone: l.spot_size = math.radians(cone); l.spot_blend = blend; l.shadow_soft_size = size
    else: l.size = size
    o = D.objects.new('l', l); S.collection.objects.link(o); o.location = p
    o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()


# 首屏的光分成几组，各拍各的，明暗在 pack.py 里合，不用为了调一档亮度重渲
GROUPS = {
    'key': [((-.20, -.66, 4.3), (0, -.12, 1.55), .28, 420, 24)],                                                # 头顶偏前的一束：头发、肩、铳的上沿最亮，脸落在头发的影子里
    'fill': [((0, -2.2, .50), (0, 0, 1.62), .8, 14)],                                                           # 胸口往上反的光：脸、领子底下
    'hem': [((1.5, -.42, .30), (.02, -.14, 1.06), .10, 34, 30), ((-1.5, -.55, .45), (-.29, -.08, .98), .35, 5, 15)],                                                 # 右下方贴着布面扫过来：只有朝右下的卷边、褶棱接得到
    'rim': [((2.4, 1.0, 1.8), (0, 0, 1.1), .30, 40), ((-2.4, 1.0, 1.6), (0, 0, 1.0), .30, 34)],                 # 两侧后方勾边
    'face': [((-.22, -2.3, 3.6), (0, -.08, 1.70), 1.1, 34)],                                                   # 只给脸和脖子：斜上方的软光，眉骨在眼窝里投影子
    'panel': [((-.9, -3.4, 3.6), (0, .2, 1.4), .7, 150)],                                                       # 只照羽板
}


def light(*names):
    for o in list(S.objects):
        if o.type == 'LIGHT': D.objects.remove(o)
    for n in names:
        for g in GROUPS[n]: lamp(*g)
    dark = bool(names) and names[0] in ('fill', 'hem')                       # 铳只吃头顶的光：上沿亮，下沿黑
    look['gun'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*(3 * [.05 if dark else .80]), 1)


# 挡光板：镜头看不见，只替铳把头顶那束光挡住，影子落在手上
GY, GZ = -.335, None
for o in S.objects:
    if o.name == 'gun': GZ = sum((o.matrix_world @ Vector(k)).z for k in o.bound_box) / 8
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, GY - .155, GZ + .03))
card = bpy.context.object; card.name = 'card'; card.scale = (.44, .23, 1); card.visible_camera = False; card.visible_diffuse = False; card.visible_glossy = False


# ---------- 机位：离 9 米；画面宽 1920 格 × 2 毫米；机位低，竖线保持竖直 ----------
c = D.cameras.new('c'); c.sensor_width = 36; c.lens = 36 * 9 / (1920 * .002)
q = D.objects.new('c', c); S.collection.objects.link(q); S.camera = q
q.location = (0, -9, .55); q.rotation_euler = (math.pi / 2, 0, 0)
c.shift_y = (1.86 - (412 - 164) * .002 - .55) / (1920 * .002)
r = S.render
r.resolution_x, r.resolution_y = WIDE, round(WIDE * 824 / 1920)
r.engine = 'CYCLES'; S.cycles.samples = SAMPLES; S.cycles.use_denoising = True; S.view_settings.view_transform = 'AgX'
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = True
    S.cycles.device = 'GPU'
except Exception as e: print(e)


def snap(name):
    r.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True); print('拍好', name, flush=True)


def crop(x0, y0, x1, y1, tight=False):
    r.use_border = True; r.use_crop_to_border = tight
    r.border_min_x, r.border_max_x = x0 / 1920, x1 / 1920
    r.border_min_y, r.border_max_y = 1 - y1 / 824, 1 - y0 / 824


BACK = [n for n in M if n.startswith('plate')] + ['halo']
FRONT = [n for n in M if n not in BACK]


def only(names):
    for n in M: M[n].visible_camera = n in names


def raw():
    """不压缩明暗，16 位存"""
    S.view_settings.view_transform = 'Standard'; r.film_transparent = True
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'


BODY = tuple(map(float, A[4].split(','))) if len(A) > 4 else (740, 150, 1230, 824)          # 试看一小块时可以写取景，如 850,385,1080,460
# d_ 开头是试看，n_ 开头是首屏正式用的；写哪张拍哪张，可以几个进程同时拍
for k in ('d_', 'n_'):
    for g in ('key', 'fill', 'hem', 'rim', 'face'):                                  # 身体和手，一组灯各一张：两层分开调明暗
        if k + g not in WHAT: continue
        raw(); crop(*BODY); light(g)
        only([n for n in FRONT if n != 'hands']); snap(k + g)                        # 没有手的身体（手的影子还在）
        for n in FRONT: M[n].is_holdout = n != 'hands'
        only(FRONT); snap(k + g + '_h')                                              # 只有手，被铳挡住的地方是空的
        for n in FRONT: M[n].is_holdout = False
if 'd_back' in WHAT or 'n_back' in WHAT:                                     # 羽板和光环：试看合一张，正式的每片一张
    raw(); light('panel')
    for n in FRONT: M[n].visible_shadow = False
    if 'd_back' in WHAT: crop(590, 100, 1330, 824); only(BACK); snap('d_back')
    for n in BACK if 'n_back' in WHAT else []:
        P = [M[n].matrix_world @ Vector(k) for k in M[n].bound_box]
        xs = [960 + k.x / .002 for k in P]; zs = [164 + (1.86 - k.z) / .002 for k in P]
        crop(min(xs) - 14, min(zs) - 22, max(xs) + 14, max(zs) + 22); only([n]); snap('n_' + n)
    for n in FRONT: M[n].visible_shadow = True
if 'n_gun' in WHAT:                                                          # 单独的铳，选中铳两端的人时点亮
    raw(); crop(725, 370, 1230, 430); light('key', 'rim')
    for n in FRONT: M[n].is_holdout = n != 'gun'
    only(FRONT); snap('n_gun')
if 'page' in WHAT:                                                           # 白页用的：高调的灰阶和法线，整尊一张
    card.hide_render = True
    light(); r.film_transparent = True; only(list(M)); crop(590, 120, 1330, 824)
    sky.inputs[0].default_value = (1, 1, 1, 1); sky.inputs[1].default_value = .55
    lamp((-1.6, -1.6, 3.4), (0, 0, 1.4), .5, 130)
    M['gun'].data.materials[0] = plain('g', (.36, .36, .37), .5); M['halo'].data.materials[0] = white
    S.view_settings.view_transform = 'Standard'; snap('p_tone')
    m = D.materials.new('n'); m.use_nodes = True; N = m.node_tree; N.nodes.clear()
    g = N.nodes.new('ShaderNodeNewGeometry'); a = N.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'
    a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5)
    e = N.nodes.new('ShaderNodeEmission'); u = N.nodes.new('ShaderNodeOutputMaterial')
    N.links.new(g.outputs['Normal'], a.inputs[0]); N.links.new(a.outputs[0], e.inputs[0]); N.links.new(e.outputs[0], u.inputs[0])
    S.view_layers[0].material_override = m; S.view_settings.view_transform = 'Raw'; S.cycles.samples = 16; S.cycles.use_denoising = False; snap('p_normal')
