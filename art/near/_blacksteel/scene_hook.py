"""路边的铁架塔：东西小、分得散，各按自己脚下的地面落地，都记在小地方 road 名下。电线不画，会被读成关系线"""
import math
def build(api):
    import small, citykit
    if api.only and api.only != 'road': return
    def put(fn, x, y, r, rot=0., dz=0.):
        m = citykit.M(); fn(m); wx, wy = api.world(x, y); z = api.ground(x, y) + dz; ca, sa = math.cos(rot), math.sin(rot)
        for k, (v, f) in m.d.items():
            me = api.bpy.data.meshes.new('road' + k); me.from_pydata([((X * ca - Y * sa) * r + wx, (X * sa + Y * ca) * r + wy, Z * r + z) for X, Y, Z in v], [], f); me.update(); o = api.bpy.data.objects.new('road' + k, me); api.K.link(o); o.pass_index = api.index['road']; c = small.MAT[k]; me.materials.append(api.K.paint('road' + k, c[0], rough=c[1], vary=.03, emit=c[2]))
    for x, y, h in PYLONS: put(lambda m: small.pylon(m, h), x, y, 4.2, .3)
PYLONS = [(268, 279, .95), (307, 304.5, 1.0), (421, 293, 1.05), (447, 284, 1.0), (340, 346, 1.0), (271, 247, .9)]
towers = build
def build(api): towers(api); import sys, pathlib; sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / 'columbia')); import barron_skin; barron_skin.skin(api)          # 黑船换成旧军舰的料子
