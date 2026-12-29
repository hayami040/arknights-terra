"""整合运动自己排的十二档。共用的 levels.py 按同一个倍数往下降，厂房比甲板高，近处几档会错开二十来像素；
这里近处排得密，按“相邻两档建筑上差的中位数都在十像素以内”试出来的。用法：art/r.sh art/near/_reunion/levels.py"""
import json, math, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / '_push')); import push_lib as P  # noqa: E402
H = [75, 37, 19.5, 12, 8.9, 7.2, 6.15, 5.35, 4.6, 3.9, 3.25, 2.08]          # 离甲板多高
push = P.Push('reunion'); x, y, z = push.plan['end']['at']; end = push.plan['end']['h']; nx, ny, nd, fov = push.near_camera; start = nd * P.SIN - z; scale = P.load(push.home / 'nation.json')['scale'] / .8285
def camera(h): s = (start - h) / (start - end); a, d = nx + (x - nx) * s, ny + z * P.COT + (y - ny - z * P.COT) * s; return {'target': [round(a, 4), round(d - z * P.COT, 4)], 'dist': round((h + z) / P.SIN, 4), 'fov': fov}
old = [str(f) for f in push.home.glob('view_*.json')]
if old: subprocess.run(['trash', *old], check=True)
for i, h in enumerate(H):
    c = camera(h); r = 1.28 * c['dist'] * math.tan(math.radians(fov / 2)) + 6 * scale; cx, cy = c['target']; crop = [math.floor(cx - r), math.floor(cy - r * .95 - 34 * scale), math.ceil(cx + r), math.ceil(cy + r * .62 + 10 * scale)]
    (push.home / f'view_{i + 1}.json').write_text(json.dumps({'camera': c, 'crop': crop, 'res': round((crop[2] - crop[0]) / (1900 - 700 * i / (len(H) - 1)), 5)}))
(push.home / 'end.json').write_text(json.dumps({'camera': camera(end)})); print(len(H), '档写好')
