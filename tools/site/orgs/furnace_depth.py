"""卡兹戴尔城推进图第 3～5 档的高度图，单独出：共用的 build_depth.py 把整座城从地面到柱顶都算进去，推到炉口跟前时一步跨得太大，
炉沿会碎成一排台阶。这里只留炉口上下那一小截高度，高低相接的地方抹成坡（断开的地方会撕出细齿）。
炉沿上立着的竖管另算：先从底图里抠掉、用两边的高度补上，再整根按炉沿那么高写回去。不这样，上半截跟着火面走、下半截跟着炉沿走，推近时会断开；按真实高度写也不行，高低差太大，火面边上会拖出一排梳子印。第 5 档的图里没有竖管（见 art/near/_furnace/furnace_skin.py）。
用法：art/r.sh tools/site/orgs/furnace_depth.py          重跑过 build_depth.py 或 org_push.sh 以后都要再跑一次"""
import json, pathlib, subprocess, sys
import cv2, numpy as np
R = pathlib.Path(__file__).resolve().parents[3]; D = R / 'site/data/orgs'; push, entry = D / 'furnace_push.json', D / 'furnace_entry.json'; P, E = json.loads(push.read_text()), json.loads(entry.read_text())
CX, CY, SIZE = 868., 337., 12.; BASE = json.loads((R / 'out/near/_furnace/view_4/base.json').read_text())['kazdel']; small = lambda a: cv2.resize(a, (1600, 1000), interpolation=cv2.INTER_NEAREST)
def poles(q, o, z):
    """竖管占的像素：离炉心 .238 上下、高出炉沿坡面的那些"""
    r = np.hypot(q[..., 0] + o[0] - CX, o[1] - q[..., 1] - CY) / SIZE; h = (z - BASE) / SIZE; rim = 1.2425 - (r - .1915) / .0555 * .040; return ((r > .2255) & (r < .2515) & (h > rim + .014)).astype(np.uint8)
def fill(z, m):
    """抠掉的地方用左右两边的高度连起来"""
    z = z.copy(); x = np.arange(z.shape[1])
    for i in np.flatnonzero(m.any(1)): k = m[i] > 0; (~k).any() and z.__setitem__((i, k), np.interp(x[k], x[~k], z[i, ~k]))
    return z
for tag, lo, hi in ((3, 8., 16.4), (4, 13.2, 16.3), (5, 14.2, 16.2)):
    f = np.load(R / f'out/near/_furnace/view_{tag}/3200/render.npz'); q = small(f['Position'].astype(np.float32)); z = q[..., 2]; z = np.where(np.isfinite(z) & (np.abs(z) < 500), z, lo); flat = hi
    m = poles(q, f['origin'], z) if tag < 5 else np.zeros(z.shape, np.uint8); g = fill(z, cv2.dilate(m, np.ones((5, 5), np.uint8)))
    g = np.clip(cv2.morphologyEx(np.clip(g, lo, 40), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, ({3: 15, 4: 23, 5: 33}[tag], 3))), lo, flat); g = cv2.GaussianBlur(g, (0, 0), {3: 7, 4: 16, 5: 26}[tag])
    if m.any(): e = np.ones((7, 7), np.uint8); w = cv2.GaussianBlur(cv2.dilate(m, e).astype(np.float32), (0, 0), 1.); g = g * (1 - w) + np.maximum(BASE + SIZE * 1.228, g) * w          # 管子连同边上三个像素一起走
    g = np.clip(g, lo, hi); f = R / f'site/orgs/furnace/img/depth-{tag}.png'; cv2.imencode('.png', np.round((g - lo) / (hi - lo) * 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tofile(f)
    for d in (P['levels'], E['push']['levels']): d[tag - 1]['depth'] = {'file': f'orgs/furnace/img/depth-{tag}.png', 'range': [lo, hi]}
    print(f.name, f.stat().st_size // 1024, 'KB')
push.write_text(json.dumps(P, ensure_ascii=False, indent=1)); entry.write_text(json.dumps(E, ensure_ascii=False, separators=(',', ':')))
subprocess.run([str(R / 'art/r.sh'), str(R / 'tools/site/build_org.py'), '--gather'], check=True)
