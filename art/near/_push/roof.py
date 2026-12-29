"""最后停在建筑的哪一面上：在这座城里找同一种料子铺得下一整个画面的地方，按能放多大排好。
用法：art/r.sh art/near/_push/roof.py <国> <城的代号> [--at 横,纵] [--look 图.png]
--at 是近景成品图（3200 宽）上的一个像素：只量那一点所在的料子。--look 把找到的框画在近景图上。
报的 end 可以直接抄进 art/near/_<代号>/push.json。h 是最后离它多高：那时整个画面九成五以上是它。
高低差大的（一片斜坡、一堆屋顶）推到跟前会散，挑高低差小、颜色又对得上界面底色的。"""
import json
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import push_lib as P  # noqa: E402

args = sys.argv[1:]
option = lambda name: args[args.index(name) + 1] if name in args else None
if len(args) < 2:
    P.stop(__doc__)
near, city = args[:2]
nation = P.load(P.NEAR / near / 'nation.json')
render = np.load(P.ROOT / f'out/near/{near}/3200/render.npz')
mask = np.round(render['Object Index']).astype(int) == P.index_of(nation, city)
if not mask.any():
    P.stop('近景渲染里看不到这座城')
rows, columns = np.where(mask)
top, bottom, left, right = rows.min(), rows.max() + 1, columns.min(), columns.max() + 1
part = (slice(top, bottom), slice(left, right))
mask, points = mask[part], P.world(render)[part]
colour = render['Diffuse Color'][part][..., :3]
normal = render['Normal'][part]
eye = nation['camera']['dist'] * P.SIN


def biggest_view(same, around=None):
    """哪里放得下最大的一块 16:10，里面九成五以上是同一种料子。around 给了就只在那一点周围放。返回 (半宽像素, 行, 列)"""
    total = np.pad(same.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    best = (0, 0, 0)
    low, high = 2, min(same.shape[1] // 2, int(same.shape[0] * .8))
    while low <= high:
        half = (low + high) // 2
        tall = max(1, round(half / 1.6))
        a, b = 2 * tall + 1, 2 * half + 1
        if a > same.shape[0] or b > same.shape[1]:
            high = half - 1
            continue
        filled = (total[a:, b:] - total[:-a, b:] - total[a:, :-b] + total[:-a, :-b]) / (a * b)
        if around:
            row, column = around[0] - tall, around[1] - half
            window = np.zeros_like(filled)
            reach = max(2, half // 3)
            cut = (slice(max(0, row - reach), max(0, row + reach + 1)), slice(max(0, column - reach), max(0, column + reach + 1)))
            window[cut] = filled[cut]
            filled = window
        row, column = np.unravel_index(filled.argmax(), filled.shape)
        if filled[row, column] >= .93:
            best = (half, int(row) + tall, int(column) + half)
            low = half + 1
        else:
            high = half - 1
    return best


def report(same, around=None):
    half, row, column = biggest_view(same, around)
    if not half:
        return None
    x, y, z = points[row, column]
    h = 2 * half / 3200 * (eye - z) * .95          # 近景离这一面 eye−z 高时，整张图 3200 宽
    inside = (slice(row - round(half / 1.6), row + round(half / 1.6) + 1), slice(column - half, column + half + 1))
    rgb = np.clip(np.median(colour[inside].reshape(-1, 3), 0), 0, 1) ** (1 / 2.2)
    heights = points[inside][..., 2][mask[inside]]
    return {'half': half, 'spot': (left + column, top + row), 'end': {'at': [round(float(v), 3) for v in (x, y, z)], 'h': round(float(h), 3)},
            'colour': '#' + ''.join(f'{round(v * 255):02x}' for v in rgb), 'uneven': float(np.percentile(heights, 95) - np.percentile(heights, 5))}


tone = np.clip(colour, 0, 1) ** (1 / 2.2)
# 折角和一高一低的交界不算同一面：同样是雪，屋顶和旁边的地推到跟前是两回事
pixel = 2 * nation['camera']['dist'] * math.tan(math.radians(nation['camera']['fov'] / 2)) / 3200          # 一个像素多少地图单位
crease = np.zeros(mask.shape, bool)
for axis in (0, 1):
    turn = np.linalg.norm(np.diff(normal, axis=axis), axis=-1) > .42
    jump = np.abs(np.diff(points[..., 2], axis=axis)) > 2.5 * pixel
    crease |= np.pad(turn | jump, [(0, 1) if axis == 0 else (0, 0), (0, 1) if axis == 1 else (0, 0)])


def surfaces(same, keep=4):
    """同一种料子里，一面一面连着的，从大到小给几面"""
    _, labels, stats, _ = cv2.connectedComponentsWithStats((same & ~crease).astype(np.uint8), connectivity=4)
    return [labels == 1 + i for i in stats[1:, cv2.CC_STAT_AREA].argsort()[::-1][:keep]]


found = []
if option('--at'):
    column, row = (int(v) for v in option('--at').split(','))
    if not (top <= row < bottom and left <= column < right and mask[row - top, column - left]):
        P.stop('这一点不在这座城上')
    row, column = row - top, column - left
    here = np.median(tone[max(0, row - 1):row + 2, max(0, column - 1):column + 2].reshape(-1, 3), 0)
    face = next((f for f in surfaces(mask & (np.abs(tone - here).max(-1) < .07), 400) if f[row, column]), None)
    found.append(report(face, (row, column)) if face is not None else None)
else:
    # 这座城用了哪几种料子：按颜色归成十来堆，每一堆找一处最大的
    sample = tone[mask].astype(np.float32)
    cv2.setRNGSeed(3)
    _, labels, centres = cv2.kmeans(sample, min(12, len(sample)), None, (3, 40, .002), 3, cv2.KMEANS_PP_CENTERS)
    for centre in centres:
        found += [report(face) for face in surfaces(mask & (np.abs(tone - centre).max(-1) < .07))]
found = list({f['spot']: f for f in sorted((f for f in found if f), key=lambda f: -f['half'])}.values())[:8]          # 同一处只报一次
if not found:
    P.stop('没找到够大的平面，用 --at 自己点一处试试')
for i, f in enumerate(found):
    print(f'{i + 1}. 近景图上 {f["spot"][0]},{f["spot"][1]}，放得下 {2 * f["half"]} 像素宽的画面，高 {f["end"]["at"][2]}，里面高低差 {f["uneven"]:.2f}，本色 {f["colour"]}\n   "end": {json.dumps(f["end"])}')
if option('--look'):
    image = cv2.imread(str(P.ROOT / f'out/near/{near}/base.png'))
    for i, f in enumerate(found):
        x, y = f['spot']
        half = f['half']
        cv2.rectangle(image, (x - half, round(y - half / 1.6)), (x + half, round(y + half / 1.6)), (60, 60, 255), 1)
        cv2.putText(image, str(i + 1), (x - 4, y + 5), cv2.FONT_HERSHEY_SIMPLEX, .5, (60, 60, 255), 1)
    pad = 40
    cut = image[max(0, top - pad):bottom + pad, max(0, left - pad):right + pad]
    cv2.imwrite(option('--look'), cv2.resize(cut, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))
