"""给网页出图：场景只搭一次，按单子一张张渲。town.py --jobs 单子.json 时叫，不单独运行。
单子是一串 {"out": 文件名, …}，另外可写：
  signs  true 立着牌子（默认不立）      lit  ["court", …] 夜里亮哪几家（默认都不亮）
  crop   [x0, y0, x1, y1] 只渲这一块，画面比例      spp  采样
  mask   true 只要牌子的轮廓（透明底）
  shot   {"at": [x, y, z], "to": [x, y, z], "fov": 度, "size": [宽, 高]} 换一个镜头拍一处地方，画外高楼的影子也收起来"""
import bpy, json, math, pathlib
from mathutils import Vector

def run(w):
    s, GROUP, NIGHT, OUT = w['s'], w['GROUP'], w['NIGHT'], w['OUT']; home = s.camera; size = (s.render.resolution_x, s.render.resolution_y); view = s.view_settings.exposure
    HOUSES = ('court', 'city', 'venice', 'wine', 'estate', 'band', 'tailor', 'truck'); signs = GROUP.get('牌', []) + GROUP.get('灯牌', []); shades = [o for o in bpy.data.objects if o.name.startswith('挡')]; rest = [o for o in bpy.data.objects if o not in signs]
    courts = {n: bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for n in ('墩缝', '横窗', '天窗')}; full = {n: q.default_value for n, q in courts.items()}
    dull = {'法院slot': w['plain']('墩缝灭', '#1b1815', .5), '法院high': w['plain']('横窗灭', '#1c2126', .12, 0, .1)}; shine = {n: bpy.data.objects[n].data.materials[0] for n in dull}
    swap = {o: o.data.materials[0].name for k in HOUSES for o in GROUP.get(k, []) if o.type == 'MESH'}
    def lit(keys):
        for k in HOUSES:
            on = k in keys
            for o in GROUP.get('灯' + k, []): o.hide_render = not on
            for o in GROUP.get(k, []):
                n = swap.get(o, '')
                for a in ('on', 'off'):
                    if n.endswith(a) and n[:-len(a)] + 'on' in bpy.data.materials and n[:-len(a)] + 'off' in bpy.data.materials: o.data.materials[0] = bpy.data.materials[n[:-len(a)] + ('on' if on else 'off')]
        for n, q in courts.items(): q.default_value = full[n] if 'court' in keys else 0
        for n in dull: bpy.data.objects[n].data.materials[0] = shine[n] if 'court' in keys else dull[n]
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'; smooth = False
    for j in json.loads(pathlib.Path(w['JOBS']).read_text()):
        out = OUT.parent / j['out']
        if NIGHT: lit(j.get('lit', []))
        for o in signs: o.hide_render = not (j.get('signs') or j.get('mask'))
        mask = bool(j.get('mask')); s.render.film_transparent = mask; s.render.image_settings.color_mode = 'RGBA' if mask else 'RGB'
        for o in rest:
            if o.type == 'MESH' and o not in shades: o.visible_camera = not mask
        s.cycles.samples = j.get('spp', w['SPP']); b = j.get('crop'); s.render.use_border = s.render.use_crop_to_border = bool(b)
        if b: s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = b[0], b[2], 1 - b[3], 1 - b[1]
        q = j.get('shot'); s.render.resolution_x, s.render.resolution_y = q['size'] if q else size; s.camera = home; s.view_settings.exposure = view + (q or {}).get('ev', 0)
        for o in shades: o.hide_render = bool(q)
        if q:
            if not smooth:                                                      # 藤和树从天上看是一团，凑近了要毛起来
                t = bpy.data.textures.new('叶', 'CLOUDS'); t.noise_scale = .16; t.noise_depth = 3
                for o in bpy.data.objects:
                    if o.type == 'MESH' and o.name.endswith(('vine', 'vined', 'leaf', 'tree1', 'tree2', 'cypress')): m = o.modifiers.new('细', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = m.render_levels = 4; d = o.modifiers.new('毛', 'DISPLACE'); d.texture = t; d.texture_coords = 'GLOBAL'; d.strength = .75; d.mid_level = .5
            if not smooth: [(o.data.shade_smooth(), o.data.set_sharp_from_angle(angle=math.radians(50))) for o in bpy.data.objects if o.type == 'MESH']; smooth = True          # 凑近了拍，圆的东西要圆
            c = bpy.data.cameras.new('拍'); o = bpy.data.objects.new('拍', c); s.collection.objects.link(o); o.location = q['at']; o.rotation_euler = (Vector(q['at']) - Vector(q['to'])).to_track_quat('Z', 'Y').to_euler(); c.angle = math.radians(q['fov']); c.clip_end = 9000; s.camera = o
        s.render.filepath = str(out); bpy.ops.render.render(write_still=True); print('出图', out.name, flush=True)
