"""几档推近的镜头：都站在“近景镜头 → 最后停的镜头”那条直线上，每档离屋顶那张平面的高度按同一个倍数往下降，约减半。
写 art/near/_<代号>/view_1.json … 和 end.json。用法：art/r.sh art/near/_push/levels.py <代号>
push.json 里可以写（不写就自动算）：levels 几档；last 最近一档离屋顶多高；res [最远那档, 最近那档] 地形每格多大（地图单位）。"""
import json
import math
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import push_lib as P  # noqa: E402

push = P.Push(sys.argv[1])
x, y, z = push.plan['end']['at']
end = push.plan['end']['h']
near_x, near_y, near_dist, fov = push.near_camera
start = near_dist * P.SIN - z                             # 近景离屋顶多高
last = push.plan.get('last') or end * 2.08               # 最近一档再近，就靠把它放大
count = push.plan.get('levels') or max(3, round(math.log(start / last) / math.log(2.02)))
scale = P.load(push.home / 'nation.json')['scale'] / .8285         # 镜头外留多少边，照莱茵（尺度 0.8285）的数按比例缩放
if not end < last < start:
    P.stop(f'高度不对：近景离屋顶 {start:.2f}，最近一档 {last:.2f}，终点 {end:.2f}，应该一个比一个小')


def camera(height):
    share = (start - height) / (start - end)
    # 都放到屋顶那张平面上走直线，再换回对着海平面的那一点
    across = near_x + (x - near_x) * share
    down = near_y + z * P.COT + (y - near_y - z * P.COT) * share
    return {'target': [round(across, 4), round(down - z * P.COT, 4)], 'dist': round((height + z) / P.SIN, 4), 'fov': fov}


old = [str(f) for f in push.home.glob('view_*.json')]
if old:
    subprocess.run(['trash', *old], check=True)
for i in range(count):
    height = start * (last / start) ** ((i + 1) / count)
    c = camera(height)
    reach = 1.28 * c['dist'] * math.tan(math.radians(fov / 2)) + 6 * scale
    cx, cy = c['target']
    if z < 0:
        # 落点在海平面以下（阿戈尔）：dist 是量到海平面的，越近越小、最后是负的，算不出范围。改按离落点那张平面多高算
        reach = 1.28 * height / P.SIN * math.tan(math.radians(fov / 2)) + 6 * scale
        cy += z * P.COT
    # 北边多留：山和塔的影子才照得进来
    crop = [math.floor(cx - reach), math.floor(cy - reach * .95 - 34 * scale), math.ceil(cx + reach), math.ceil(cy + reach * .62 + 10 * scale)]
    if push.plan.get('res'):
        far, close = push.plan['res']
        res = far * (close / far) ** (i / max(1, count - 1))
    else:
        res = (crop[2] - crop[0]) / (1900 - 700 * i / max(1, count - 1))
    (push.home / f'view_{i + 1}.json').write_text(json.dumps({'camera': c, 'crop': crop, 'res': round(res, 5)}))
    print(f'第 {i + 1} 档 离屋顶 {height:.2f}，画面宽 {2 * height * math.tan(math.radians(fov / 2)) / P.SIN:.1f} 个地图单位，地形 {crop} 每格 {res:.3f}')
(push.home / 'end.json').write_text(json.dumps({'camera': camera(end)}))
print(f'终点 离屋顶 {end}')
