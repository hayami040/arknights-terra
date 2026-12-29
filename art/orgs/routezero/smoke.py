"""轮胎烟：真的体积烟团，几种形状，每种从刚冒出来的浓团到快散的丝，四张。光和车同向（左后上方）。
用法（在项目文件夹里）：<Blender> -b --factory-startup --python art/orgs/routezero/smoke.py -- 出图文件夹 [--w 320] [--only 0]"""
import math, pathlib, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import kit as K
A = sys.argv[sys.argv.index('--') + 1:]; take = lambda n, d: A[A.index(n) + 1] if n in A else d
OUT = pathlib.Path(A[0]).resolve(); OUT.mkdir(parents=True, exist_ok=True); PX = int(take('--w', '320')); SEEDS, STAGES = 6, 4
s = K.reset('CYCLES', 160); s.cycles.adaptive_threshold = .015; s.cycles.volume_bounces = 5; s.cycles.max_bounces = 8; s.cycles.volume_step_rate = .5
m = bpy.data.materials.new('烟'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N, L = nt.nodes.new, nt.links.new
out = N('ShaderNodeOutputMaterial'); vol = N('ShaderNodeVolumePrincipled'); L(vol.outputs[0], out.inputs['Volume']); vol.inputs['Color'].default_value = (*K.lin('#f0e8dc'), 1); vol.inputs['Anisotropy'].default_value = .25
tc = N('ShaderNodeTexCoord'); shift = N('ShaderNodeMapping'); L(tc.outputs['Object'], shift.inputs[0])


def calc(op, a, b=None, c=None, clamp=False):
    n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        L(v, n.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[i], 'default_value', v)
    return n.outputs[0]


def noise(vec, scale, detail, rough): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; L(vec, n.inputs['Vector']); return n


# 先把坐标自己卷一下，烟才有翻滚的团，不是一层雾
warp = noise(shift.outputs[0], 1.6, 3, .5); off = N('ShaderNodeVectorMath'); off.operation = 'SUBTRACT'; L(warp.outputs['Color'], off.inputs[0]); off.inputs[1].default_value = (.5, .5, .5); big = N('ShaderNodeVectorMath'); big.operation = 'SCALE'; big.inputs['Scale'].default_value = .75; L(off.outputs[0], big.inputs[0]); add = N('ShaderNodeVectorMath'); L(shift.outputs[0], add.inputs[0]); L(big.outputs[0], add.inputs[1])
puff = noise(add.outputs[0], 1.9, 7, .56); vor = N('ShaderNodeTexVoronoi'); vor.feature = 'SMOOTH_F1'; vor.inputs['Scale'].default_value = 2.3; vor.inputs['Smoothness'].default_value = .5; L(add.outputs[0], vor.inputs['Vector'])
length = N('ShaderNodeVectorMath'); length.operation = 'LENGTH'; L(tc.outputs['Object'], length.inputs[0])
eat = N('ShaderNodeValue'); thick = N('ShaderNodeValue'); soft = N('ShaderNodeValue')          # 散掉几成、多浓、边多软
body = calc('ADD', calc('MULTIPLY', puff.outputs[0], 1.25), calc('MULTIPLY', calc('SUBTRACT', .55, vor.outputs['Distance']), .62)); edge = calc('MULTIPLY', calc('POWER', calc('MULTIPLY', length.outputs['Value'], 1.06), 2.2), .92); d = calc('SUBTRACT', calc('SUBTRACT', body, edge), eat.outputs[0]); d = calc('DIVIDE', d, soft.outputs[0], clamp=True); inside = calc('MULTIPLY', calc('SUBTRACT', 1, length.outputs['Value'], clamp=True), 7, clamp=True)
L(calc('MULTIPLY', calc('MULTIPLY', d, inside), thick.outputs[0]), vol.inputs['Density'])
bpy.ops.mesh.primitive_cube_add(size=2); cube = bpy.context.object; cube.data.materials.append(m)
sun = bpy.data.lights.new('太阳', 'SUN'); sun.energy = 5.2; sun.color = (1, .91, .79); sun.angle = .05; o = bpy.data.objects.new('太阳', sun); o.rotation_euler = Vector((-.95, -.55, .95)).to_track_quat('Z', 'Y').to_euler(); K.link(o)
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.74, .78, .84, 1); bg.inputs[1].default_value = .62
c = bpy.data.cameras.new('镜头'); c.type = 'ORTHO'; c.ortho_scale = 2.1; eye = bpy.data.objects.new('镜头', c); K.link(eye); v = Vector((-1.15, -8.6, 2.25)); eye.location = v; eye.rotation_euler = v.to_track_quat('Z', 'Y').to_euler(); s.camera = eye
r = s.render; r.resolution_x = r.resolution_y = PX; r.resolution_percentage = 100; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Standard'
for seed in range(SEEDS):
    if '--only' in A and seed != int(take('--only', '0')): continue
    shift.inputs['Location'].default_value = (seed * 7.3 + 1, seed * 3.1, seed * 5.7)
    for stage, (e, t, f) in enumerate(((.12, 9., .30), (.26, 5.2, .36), (.40, 3.4, .42), (.53, 2.4, .46))):
        eat.outputs[0].default_value, thick.outputs[0].default_value, soft.outputs[0].default_value = e, t, f; r.filepath = str(OUT / f'{seed}_{stage}.png'); bpy.ops.render.render(write_still=True)
print('好了')
