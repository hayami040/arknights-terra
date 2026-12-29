"""海底的光：城自己照亮四周的水和海床。太阳只剩一丝（nation.json 里调弱），方向不变。
城的模型不挡这几盏灯（不然每栋楼都往海床上拖一条长影子），只有地形互相挡"""
import math
from lamps import LAMPS


def build(api):
    bpy, K, S = api.bpy, api.K, api.S; q = api.L['cities']['milliarium']; x, y = api.world(*q['at']); z = api.base(q); R = q['r']; dim = .10 if api.only else 1          # 单看这座城时把海床上的光调暗，免得白茫茫一片晃眼；成品里海床的明暗由 paint.py 收
    town = bpy.data.collections.new('城'); bpy.context.scene.collection.children.link(town); idx = api.index['milliarium']
    for o in list(bpy.context.scene.objects):
        if o.pass_index == idx: town.objects.link(o)
    ground = bpy.data.collections.new('只有地'); bpy.context.scene.collection.children.link(ground); ground.objects.link(api.land); near = {i for n, i in api.index.items() if n != 'milliarium'}; [ground.objects.link(o) for o in bpy.context.scene.objects if o.pass_index in near]          # 残镇也算海床，被城照亮、也挡光
    def lamp(n, kind, e, col, at, size, to=None, block=None):
        l = bpy.data.lights.new(n, kind); l.energy = e; l.color = col
        if kind == 'POINT': l.shadow_soft_size = size
        else: l.shape = 'DISK'; l.size = size
        o = bpy.data.objects.new(n, l); o.location = at; K.link(o)
        if to: o.light_linking.receiver_collection = to
        if block: o.light_linking.blocker_collection = block
        return o
    # 1 城照亮四周：一团柔光浮在穹顶顶上，外加一圈贴着城边、只照海床的灯
    lamp('城光', 'POINT', 46000 * dim * (R / 20) ** 2, (.52, .95, .92), (x, y, z + R * .85), R * .32, ground, ground)
    for i in range(14): a = 2 * math.pi * (i + .5) / 14; lamp(f'城边{i}', 'POINT', 800 * dim * (R / 20) ** 2, (.66, .98, .78), (x + R * 1.04 * math.cos(a), y + R * 1.04 * math.sin(a), z + R * .20), R * .07, ground, ground)
    for px, py, e, h in LAMPS: X, Y = api.world(px, py); lamp('灯柱', 'POINT', 190 * e * dim, (.80, .96, 1.0), (X, Y, api.ground(px, py) + h * 1.15), .12, ground, ground)
    # 2 穹顶里的人造天光：暗蓝，从正上方均匀铺下来
    lamp('天光', 'AREA', 4800 * (R / 20) ** 2, (.46, .84, .93), (x, y, z + R * 1.6), R * 2.2, town)
