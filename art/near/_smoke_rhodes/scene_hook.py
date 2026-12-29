import importlib.util, math
def build(api):
    """把远景用的船放进来（只是测试接口，正式的要重做细节）"""
    f = api.L['home_dir'].parents[1] / 'places/rhodes.py'; sp = importlib.util.spec_from_file_location('ship', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); before = set(api.bpy.data.objects); r = m.build(api.K); q = api.L['cities']['ship']; x, y = api.world(*q['at']); r.location = (x, y, api.base({**q, 'r': 12, 'sit': 60})); r.scale = (1.2,) * 3; r.rotation_euler[2] = math.radians(22)
    for o in set(api.bpy.data.objects) - before: o.pass_index = api.index['ship']
