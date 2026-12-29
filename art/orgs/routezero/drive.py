"""渲小车进场：照 drive_path.py 的轨迹摆车，镜头横着跟拍，一帧一张去底带影子的图。
用法（在项目文件夹里）：<Blender> -b --factory-startup --python art/orgs/routezero/drive.py -- 出图文件夹 [--frames 0-113 | 0,20,40] [--still 图.png --k 4.39] [--k 1.7] [--samples 48]
--k 是一个页面单位渲几个像素；帧里车小的时候自动多给一点。"""
import math, pathlib, sys
import bpy
from mathutils import Vector
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import drive_path as D, jeep
K = jeep.K
A = sys.argv[sys.argv.index('--') + 1:]; take = lambda n, d: A[A.index(n) + 1] if n in A else d
OUT = pathlib.Path(A[0]).resolve(); OUT.mkdir(parents=True, exist_ok=True); q = D.drive(); N = len(q['t'])
BOX = (-236, -116, 244, 154)                              # 渲主点四周多大一块（页面单位）：左上右下
s = K.reset('CYCLES', int(take('--samples', '48'))); s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 5; s.render.use_persistent_data = True
rig = jeep.build(); bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); floor = bpy.context.object; floor.is_shadow_catcher = True
sun = bpy.data.lights.new('太阳', 'SUN'); sun.energy = 4.6; sun.color = (1, .90, .76); sun.angle = .02; o = bpy.data.objects.new('太阳', sun); o.rotation_euler = Vector((-.95, -.55, .95)).to_track_quat('Z', 'Y').to_euler(); K.link(o)
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.60, .74, .92, 1); bg.inputs[1].default_value = .75
c = bpy.data.cameras.new('镜头'); eye = bpy.data.objects.new('镜头', c); K.link(eye); eye.rotation_euler = (Vector(D.EYE) - Vector(D.AIM)).to_track_quat('Z', 'Y').to_euler(); s.camera = eye
W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]; c.sensor_width = 36; c.lens = 36 * D.F / W; c.shift_x = (BOX[0] + BOX[2]) / 2 / W; c.shift_y = -(BOX[1] + BOX[3]) / 2 / W
r = s.render; r.resolution_percentage = 100; r.film_transparent = True; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; r.use_motion_blur = True; r.motion_blur_shutter = .55; r.fps = D.FPS


def pose(i, f):
    yaw = float(q['yaw'][i]); rho = D.RHO + float(q['pos'][i][1]); eye.location = (-rho * math.sin(D.RAY), -rho * math.cos(D.RAY), D.EYE[2]); eye.keyframe_insert('location', frame=f)
    rig['car'].rotation_euler = (0, 0, -(yaw + D.RAY)); rig['car'].keyframe_insert('rotation_euler', frame=f)
    h = .35; roll, dive = float(q['roll'][i]), float(q['dive'][i]); ch = rig['chassis']; ch.rotation_euler = (-dive, roll, 0); ch.location = (-h * roll, -h * dive, -.10 * (abs(roll) + abs(dive))); ch.keyframe_insert('rotation_euler', frame=f); ch.keyframe_insert('location', frame=f)
    for n, e in rig['spin'].items(): e.rotation_euler = (-float(q['spin'][n][i]), 0, 0); e.keyframe_insert('rotation_euler', frame=f)
    for n, e in rig['steer'].items():
        if '前' in n: e.rotation_euler = (0, 0, float(q['steer'][i])); e.keyframe_insert('rotation_euler', frame=f)


def straight(o):
    act = o.animation_data and o.animation_data.action
    if act:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'


for i in range(N): pose(i, i)
for o in [rig['car'], rig['chassis'], eye, *rig['spin'].values(), *rig['steer'].values()]: straight(o)


def shoot(i, k, path, blur=True): r.use_motion_blur = blur; r.resolution_x, r.resolution_y = round(W * k), round(H * k); s.frame_set(i); r.filepath = str(path); bpy.ops.render.render(write_still=True)


if '--still' in A: shoot(N - 1, float(take('--k', '4.39')), pathlib.Path(take('--still', '')).resolve(), False)
else:
    pick = take('--frames', f'0-{N - 1}'); pick = range(*(lambda a: (int(a[0]), int(a[1]) + 1))(pick.split('-'))) if '-' in pick else [int(v) for v in pick.split(',')]
    for i in pick: big = D.page(*q['pos'][i])[2] / D.page(0, 0)[2]; k = float(take('--k', '1.7')) * (1 + .5 * max(0, min(1, (1.16 - big) / .15))); shoot(i, round(k, 2), OUT / f'{i:03d}_{round(k, 2)}.png')
print('好了', N)
