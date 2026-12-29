"""人物页右下的影子：钢琴、长笛、大提琴、谱架，用舞台里同一批造型渲剪影。出 out/orgs/afterglow/shade_*.png（只有透明度）。
用法：Blender -b --factory-startup --python art/orgs/afterglow/shades.py"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; src = (ROOT / 'art/orgs/afterglow/versions/hall_v1.py').read_text(); cut = lambda a, b: src[src.index(a):src.index(b, src.index(a))]
sys.argv = ['x', '--', 'wide', '1', '8']; exec(cut('import json', '# 台面、台口').replace("pathlib.Path(__file__).resolve().parents[3]", f"pathlib.Path({str(ROOT)!r})")); exec(cut('def piano(', 'pd = deep(')); exec(cut('def cello(', 'cello((bx'))
from mathutils import Euler
def shot(name, w, h, scale, aim, yaw=0, pitch=0):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = scale; o = bpy.data.objects.new('c', c); col.objects.link(o); q = Euler((math.pi / 2 - pitch, 0, yaw)).to_matrix().to_4x4(); o.matrix_world = Matrix.Translation(Vector(aim) + q @ Vector((0, 0, 30))) @ q; S.camera = o
    r = S.render; r.engine = 'CYCLES'; S.cycles.samples = 16; S.cycles.device = 'CPU'; r.film_transparent = True; r.resolution_x, r.resolution_y = w, h; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = str(ROOT / f'out/orgs/afterglow/shade_{name}.png'); bpy.ops.render.render(write_still=True)
    for q_ in list(col.objects):
        if q_.type == 'MESH' or q_.type == 'CAMERA': bpy.data.objects.remove(q_)
piano(0, 0, 6.6, 3.0); shot('piano', 1000, 760, 8.2, (3.2, 1.5, 2.0), 0, .32)
cello((0, 0, 1.2), .30, 0); shot('cello', 620, 1000, 3.0, (.18, 0, 1.62))
rod('iron', (-1.9, 0, 0), (1.9, 0, 0), .062, 16); rod('iron', (-1.95, 0, 0), (-1.86, 0, 0), .078, 16); rod('iron', (-1.18, 0, 0), (-1.08, 0, 0), .080, 16); rod('iron', (1.18, 0, 0), (1.30, 0, 0), .078, 16)
for i, x_ in enumerate((-.80, -.62, -.44, -.26, -.10, .08, .26, .44, .62, .80, .96, 1.42, 1.58, 1.74)): rod('iron', (x_, 0, .055), (x_, 0, .098), .062 if i % 5 else .044, 14)
rod('iron', (-.92, 0, .098), (1.02, 0, .098), .012, 8); rod('iron', (-1.58, 0, .055), (-1.40, 0, .055), .052, 12)
for o in list(col.objects): o.matrix_world = Matrix.Rotation(-math.radians(52), 4, 'Y') @ o.matrix_world
shot('flute', 760, 1000, 3.5, (0, 0, 0))
rod('stand', (0, 0, 0), (0, 0, 1.2), .028); rod('stand', (0, 0, .1), (0, 0, .75), .042)
for a in (-2.6, -.54, 1.57): rod('stand', (0, 0, .46), (math.cos(a) * .52, math.sin(a) * .42, .02), .022, 6)
prism('desk', [(-.62, -.03), (.62, -.03), (.62, .03), (-.62, .03)], 1.2, 1.28); add('desk', [(-.60, 0, 1.26), (.60, 0, 1.26), (.66, .2, 1.98), (-.66, .2, 1.98)], [(0, 1, 2, 3)]); shot('stand', 760, 1000, 2.4, (0, 0, 1.0), 0, .12)
