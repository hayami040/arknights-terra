"""查一家的推进图里，建筑有没有往下掉：近景里落在多高，每一档渲染时落在多高。不重渲，只读已经出好的地形。
用法：art/r.sh art/near/_push/base_check.py [<代号> …]          不写代号就查所有的家
报的是换到这一档时建筑在 1440 宽的窗口里上下错开几个像素。4 个以内看不出来；多的那几档要重出，先照 说明.md 的“建筑往下掉”换脚本。"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import push_lib as P  # noqa: E402


def height(ground, q):
    H, res, left, top = ground
    x, y = q['at']
    at = lambda s, t: float(H[min(max(int((t - top) / res), 0), H.shape[0] - 1), min(max(int((s - left) / res), 0), H.shape[1] - 1)])  # noqa: E731
    return float(np.percentile([at(x + q['r'] * f * np.cos(a), y + q['r'] * f * np.sin(a)) for a in np.linspace(0, 6.28, 16) for f in (.3, .6, .9)], q.get('sit', 70)))


def read(path):
    z = np.load(path)
    return z['H'], float(z['res']), float(z['X0']), float(z['Y0'])


for code in sys.argv[1:] or sorted(f.parent.name[1:] for f in P.NEAR.glob('_*/push.json')):
    home = P.NEAR / f'_{code}'
    plan, nation = P.load(home / 'push.json'), P.load(home / 'nation.json')
    q = {**nation['cities'], **nation.get('hamlets', {})}[plan['city']]
    floor = -1e9 if nation.get('sea', True) is False else .3 * min(nation['scale'], 1) * nation.get('relief', 1)          # 渲染时有海的国家不低于这个高度
    near = max(floor, height(read(P.ROOT / f'out/near/{plan["near"]}/ground.npz'), q))
    roof = plan['end']['at'][2] if plan.get('end') else near
    before = near
    words, worst = [], 0
    for view in sorted(home.glob('view_*.json'), key=lambda f: int(f.stem[5:])):
        out = P.ROOT / f'out/near/_{code}/{view.stem}'
        if not (out / 'ground.npz').exists():
            continue
        fixed = q.get('base') or (P.load(out / 'base.json')[plan['city']] if (out / 'base.json').exists() and "'base.json'" in (home / 'scene.py').read_text() else None)
        here = fixed if fixed is not None else height(read(out / 'ground.npz'), q)
        here = max(floor, here)
        above = P.load(view)['camera']['dist'] * P.SIN - roof
        off = abs(here - before) * P.COS * P.VIEW[0] * P.SIN / (2 * above * np.tan(np.radians(P.load(view)['camera']['fov'] / 2)))
        before = here
        worst = max(worst, off)
        words.append(f'{view.stem[5:]} 档 {here:.3f}（{off:.0f}）')
    print(f'{"要重出" if round(worst) > 4 else "没事  "} {code}：近景 {near:.3f}，{"，".join(words) or "还没有出过"}；最多错开 {worst:.0f} 像素', flush=True)
