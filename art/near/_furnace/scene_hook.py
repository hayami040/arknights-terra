"""大炉当太阳，加上荒原里隔很远才有一两根的源石刺。
炉光：炉口上面一盏、炉身透光的那几层外面一圈六盏暖光，照亮屋顶、城墙内侧、源石刺和城外一圈地面；离城心 20 以外断掉（卡第 3 节），照不到城东的头像。
光的强弱写在 nation.json 的 furnace：{"power": 总功率, "color": 颜色, "z": 炉身透光层的高度, "top": 炉口高度, "r": 炉身半径, "reach": [从多远开始暗, 多远断掉]}（z、top、r 以城的半径为 1，reach 是离灯的直线距离）。太阳方向不动，只调弱。
源石刺：nation.json 的 shards：[[x, y, 朝向（度，0 是东，逆时针）, 长], …]，每一处自动配一两根小的。"""
import math, random


def lamps(api):
    F = {**dict(power=7000., color='#ffc890', z=1.0, top=1.36, r=.30, mouth=.55, reach=[21., 29.]), **api.L.get('furnace', {})}; q = api.L['cities'].get('kazdel')
    if not q or api.only not in (None, 'kazdel'): return
    b = api.bpy; R, hz = q['r'], q.get('hz', 1); x, y = api.world(*q['at']); z0 = api.base(q)
    def lamp(px, py, pz, p, size):
        l = b.data.lights.new('炉光', 'POINT'); l.energy = p; l.color = api.K.lin(F['color']); l.shadow_soft_size = size; l.use_nodes = True; nt = l.node_tree; em = next(n for n in nt.nodes if n.type == 'EMISSION'); lp = nt.nodes.new('ShaderNodeLightPath'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'
        for i, v in zip((1, 2, 3, 4), (F['reach'][0], F['reach'][1], 1., 0.)): mr.inputs[i].default_value = v
        nt.links.new(lp.outputs['Ray Length'], mr.inputs[0]); nt.links.new(mr.outputs[0], em.inputs['Strength']); o = b.data.objects.new('炉光', l); o.location = (px, py, pz); api.K.link(o)
    lamp(x, y, z0 + F['top'] * R * hz, F['power'] * F['mouth'], .06 * R)
    for i in range(6): a = i * math.pi / 3 + .3; lamp(x + F['r'] * R * math.cos(a), y + F['r'] * R * math.sin(a), z0 + F['z'] * R * hz, F['power'] * (1 - F['mouth']) / 6, .05 * R)


def shards(api):
    if 'shards' not in api.index or api.only: return
    m = api.M(); r = random.Random(17)
    def one(x, y, a, tilt, h, w):
        """扁的刀片样石刺：根宽尖细，棱面硬"""
        X, Y = api.world(x, y); z = api.ground(x, y) - .25; dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx; T = lambda f, u, v: (X + dx * math.sin(tilt) * h * f + nx * u + dx * v, Y + dy * math.sin(tilt) * h * f + ny * u + dy * v, z + math.cos(tilt) * h * f); t = w * .42
        ring = lambda f, s: [T(f, -w * s, 0), T(f, 0, -t * s), T(f, w * s, 0), T(f, 0, t * s)]; v = ring(0, 1) + ring(.55, .74) + [T(1, w * .10, 0)]; m.add('shard', v, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)])
    for x, y, a, h in api.L.get('shards', []):
        a = math.radians(a); one(x, y, a, r.uniform(.45, .75), h, h * r.uniform(.11, .16))
        for _ in range(r.choice([1, 2, 2])): b = a + r.uniform(-1.6, 1.6); one(x + r.uniform(-.35, .35) * h * .5, y + r.uniform(-.3, .3) * h * .5, b, r.uniform(.5, 1.0), h * r.uniform(.28, .55), h * r.uniform(.05, .09))
    for k, (v, f) in m.d.items(): me = api.bpy.data.meshes.new('源石刺'); me.from_pydata(v, [], f); me.update(); o = api.bpy.data.objects.new('源石刺', me); api.K.link(o); o.pass_index = api.index['shards']; me.materials.append(api.K.paint('源石刺', '#2b2226', rough=.42, vary=.04))


def spare(bpy, scene, share=.05, city='kazdel', parts=('iron', 'hotiron', 'throat', 'core', 'm0', 'm1', 'm2', 'm3', 'm4', 'm5', 'fire_')):
    """灯离炉头外皮只有 0.05 个半径，再黑的铁也会被照成米白。让炉光不照炉身，另复制一套很弱的灯只照炉身（share 是炉身分到的光）。搭主城的人写的"""
    body = [o for o in scene.objects if o.type == 'MESH' and o.name.startswith(tuple(city + p for p in parts))]
    if not body: return          # 主城还是粗体块时没有这几种材质
    skip, only = bpy.data.collections.new('炉光不照'), bpy.data.collections.new('只照炉身')
    for o in body: skip.objects.link(o); only.objects.link(o)
    for q in skip.collection_objects: q.light_linking.link_state = 'EXCLUDE'
    for o in [o for o in scene.objects if o.type == 'LIGHT' and o.data.type == 'POINT' and o.name.startswith('炉光')]:
        e = o.copy(); e.data = o.data.copy(); e.data.energy *= share; scene.collection.objects.link(e); e.light_linking.receiver_collection = only; o.light_linking.receiver_collection = skip


def build(api):
    import furnace_skin; furnace_skin.skin(api); lamps(api); shards(api); spare(api.bpy, api.scene, api.L.get('furnace', {}).get('share', .05))
