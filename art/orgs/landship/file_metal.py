"""档案夹上的金属件：别照片的回形针、夹在书脊边的笔（《离解复合》PV 三次摊开的夹子，书脊那里都有一支银色的笔）。俯拍，带透明，影子也在图里。光从左上来，和 landship_paper.py 一样。
项目文件夹里：art/orgs/landship/file_metal.sh      写 out/orgs/landship/file-clip.png、file-pen.png，再转成 site/orgs/landship/img/file-clip.webp、file-pen.webp
单位是毫米。"""
import bpy, math, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[3]; OUT = R/'out/orgs/landship'; OUT.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
def clear():
    for o in list(s.collection.all_objects): bpy.data.objects.remove(o)
def metal(name, c, rough, k=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; p = T.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Metallic'].default_value = k; n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 8; g = T.nodes.new('ShaderNodeTexCoord'); T.links.new(g.outputs['Object'], n.inputs['Vector']); r = T.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .7; r.inputs[3].default_value = rough*.88; r.inputs[4].default_value = rough*1.2; T.links.new(n.outputs[0], r.inputs[0]); T.links.new(r.outputs[0], p.inputs['Roughness']); return m
def wire(name, pts, r, m):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True; q = c.splines.new('POLY'); q.points.add(len(pts)-1)
    for a, p in zip(q.points, pts): a.co = (*p, 1)
    q.use_smooth = True; c.materials.append(m); o = bpy.data.objects.new(name, c); s.collection.objects.link(o); return o
def spin(name, prof, m, z, n=64):
    """沿 Y 轴转出来的一段。prof：(y, 半径)"""
    V, F = [], []; k = len(prof)
    for y, r in prof: V += [(r*math.cos(i*2*math.pi/n), y, z+r*math.sin(i*2*math.pi/n)) for i in range(n)]
    for j in range(k-1): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
    F += [tuple(range(n)), tuple(range((k-1)*n, k*n))]; me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(m); [setattr(p, 'use_smooth', len(p.vertices) == 4) for p in me.polygons]; o = bpy.data.objects.new(name, me); s.collection.objects.link(o)
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); d = o.modifiers.new('e', 'EDGE_SPLIT'); d.split_angle = math.radians(32); return o
def slab(name, pts, z0, z1, m, bevel=0):
    n = len(pts); me = bpy.data.meshes.new(name); me.from_pydata([(*p, z0) for p in pts]+[(*p, z1) for p in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]); m and me.materials.append(m); o = bpy.data.objects.new(name, me); s.collection.objects.link(o)
    if bevel: d = o.modifiers.new('b', 'BEVEL'); d.width = bevel; d.segments = 4; d.limit_method = 'ANGLE'
    return o
def floor(x0, x1, y0, y1, z, name='接影子'):
    o = slab(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z-.05, z, None); o.is_shadow_catcher = True; return o
def lights(k, long=1.):
    """k 是东西大概多大。左上一块大柔光、右下一条窄的补光，别的地方暗，金属上才有明有暗"""
    from mathutils import Vector
    for at, size, wide, watt, col in (((-1.5, 1.7, 1.8), 1.0, 1.4, 27, (1, .97, .92)), ((1.9, -.5, .9), .25, 2.2, 4.0, (.72, .84, 1)), ((-.2, .1, 2.6), .30, 2.6, 2.0, (1, 1, 1))):
        l = bpy.data.lights.new('光', 'AREA'); l.shape = 'RECTANGLE'; l.size = size*k; l.size_y = wide*k*long; l.energy = watt*k*k*long; l.color = col; o = bpy.data.objects.new('光', l); o.location = [v*k for v in at]; o.rotation_euler = (-Vector(at)).to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(o)
def shoot(name, x0, x1, y0, y1, px):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; c.type = 'ORTHO'; w, h = x1-x0, y1-y0; c.ortho_scale = max(w, h); o.location = ((x0+x1)/2, (y0+y1)/2, 100); c.clip_end = 300; s.render.resolution_x, s.render.resolution_y = round(w*px), round(h*px); s.render.filepath = str(OUT/f'file-{name}.png'); bpy.ops.render.render(write_still=True); print('拍好', name, round(w*px), round(h*px), flush=True)
s.render.engine = 'CYCLES'; s.cycles.samples = 256; s.cycles.use_denoising = True; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.resolution_percentage = 100
w = bpy.data.worlds.new('天'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .34, .40, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
arc = lambda cx, cy, r, a0, a1, n=28: [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]

# 回形针：纸的上沿在 y=0。大的那圈压在照片前面，绕过上沿到纸后面去的那半圈看不见，不画
clear(); steel = metal('钢丝', (.88, .88, .88), .16)
P = [(4, -5.0), (4, -21.5)]+arc(0, -21.5, 4, 0, -180)[1:]+[(-4, 2.0)]+arc(-.7, 2.0, 3.3, 180, 0)[1:]+[(2.6, -.25)]
def height(i, p):
    x, y = p; return .62 if y < -2 and x < 3.9 or x > 3.9 else (.62-.95*max(0, min(1, (x+4.0)/6.6)) if y >= 1.9 else (.62 if x < 0 else -.36))
dense = []
for a, b in zip(P, P[1:]): n = max(1, int(math.dist(a, b)/.5)); dense += [(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n) for i in range(n)]
dense.append(P[-1]); wire('针', [(*p, height(i, p)) for i, p in enumerate(dense)], .46, steel); floor(-30, 30, -60, 0, 0); floor(-30, 30, 0, 40, -.9); lights(30); shoot('clip', -8, 10, -31, 8, 7)

# 笔：银色按动笔，笔头朝下。笔身、握的那一段暗一点，中间一道环，上面有笔夹
clear(); body, dark, bright = metal('笔身', (.86, .86, .87), .20), metal('握把', (.30, .31, .33), .30), metal('环', (.86, .87, .88), .10); z = 4.4
spin('笔尖', [(-70, .35), (-68.5, .55), (-68.4, 1.1), (-61, 2.6)], bright, z-.6); spin('前段', [(-61, 2.9), (-60.4, 3.2), (-56, 3.5), (-55.6, 3.6)], bright, z-.4)
spin('握把', [(-55.6, 3.55)]+[(y+d, r) for y in range(-55, -24, 3) for d, r in ((0, 3.85), (2.2, 3.85), (2.35, 3.62), (2.85, 3.62))]+[(-24.5, 3.9)], dark, z-.2); spin('环', [(-24.5, 4.25), (-24.1, 4.4), (-21.6, 4.4), (-21.2, 4.25)], bright, z); spin('笔身', [(-21.2, 4.05), (-20, 4.1), (44, 4.0), (45, 3.9)], body, z); spin('尾环', [(45, 4.2), (45.4, 4.35), (50, 4.3), (50.6, 4.0), (51, 3.2)], bright, z); spin('按钮', [(51, 2.1), (59, 2.1), (59.8, 1.8), (60, 1.2)], bright, z)
slab('笔夹', [(-1.35, 9), (-1.1, 7.6), (0, 7.0), (1.1, 7.6), (1.35, 9), (1.75, 46), (1.75, 49.5), (-1.75, 49.5), (-1.75, 46)], z+4.9, z+5.8, bright, .28); slab('笔夹根', [(-1.6, 45.6), (1.6, 45.6), (1.6, 49.4), (-1.6, 49.4)], z+3.6, z+5.2, bright, .2)
floor(-60, 60, -110, 110, 0); lights(80, 2.6); shoot('pen', -9, 15, -78, 63, 4)
