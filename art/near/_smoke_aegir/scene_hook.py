import math
def build(api):
    """水下：城自己发光照亮四周的海床"""
    bpy, K = api.bpy, api.K; x, y = api.world(740, 698); z = api.base(api.L['cities']['myl']); l = bpy.data.lights.new('城光', 'POINT'); l.energy = 60000 * api.S ** 2; l.color = (.75, .95, .85); l.shadow_soft_size = 6 * api.S; o = bpy.data.objects.new('城光', l); o.location = (x, y, z + 16 * api.S); K.link(o)
