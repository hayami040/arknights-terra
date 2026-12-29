"""罗德岛近景的灯（主笔管，搭船的人不用改）。船的模型在 city_ship.py，这里只加会真的照亮东西的灯：
柱脚往上打亮黄柱的灯、履带缝里漏到沙地上的橙光、甲板上隔很远一颗的小橙灯。位置写在船身坐标里（X 船头 -1，Y 负左舷，Z 离地；1 = 船的半径），跟着船一起转。"""
import math
from mathutils import Vector


def build(api):
    q = api.L['cities']['ship']; r, a, hz = q['r'], math.radians(q.get('rot', 0)), q.get('hz', 1); x0, y0 = api.world(*q['at']); z0 = api.base(q); bpy = api.bpy
    P = lambda X, Y, Z: Vector((x0 + (X * math.cos(a) - Y * math.sin(a)) * r, y0 + (X * math.sin(a) + Y * math.cos(a)) * r, z0 + Z * r * hz))
    def lamp(kind, p, col, e, size=.3, to=None, cone=60):
        l = bpy.data.lights.new('灯', kind); l.energy = e; l.color = api.K.lin(col); l.shadow_soft_size = size * r / 36
        if kind == 'SPOT': l.spot_size = math.radians(cone); l.spot_blend = .7
        o = bpy.data.objects.new('灯', l); o.location = p; to is not None and setattr(o, 'rotation_euler', (P(*to) - p).to_track_quat('-Z', 'Y').to_euler()); api.K.link(o); return o
    for dx, dy, e in ((-.055, -.085, 1900), (.075, -.065, 1500), (-.095, .02, 1400)): lamp('SPOT', P(-.932 + dx, .03 + dy, .185), '#ffc56a', e, .25, (-.932, .03, .33), 80)          # 柱脚往上打：下亮上暗
    for X, e in ((-.61, 240), (-.41, 1500), (-.09, 1800), (.08, 480), (.28, 560), (.45, 1350), (.71, 560)):
        for dx, f, y in ((-.085, .30, -.50), (0, .34, -.56), (.09, .36, -.51)): lamp('POINT', P(X + dx, y, .06), '#ff8a2e', e * f, 2.2)          # 履带的橙光漏到左舷外的沙上：每处拆成三盏排开，光是一长片，不是圆斑；侧面图里只有三四处真亮
    for X, Y in ((-.12, -.06), (.03, .05), (.18, -.10), (.33, .02), (.02, -.24), (.44, .30)): lamp('POINT', P(X, Y, .372), '#ff9440', 16, .1)                                             # 甲板白线旁的小灯
