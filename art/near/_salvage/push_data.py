"""这一家自己的一份，和 art/near/_push/data.py（2026-12-28 晚的版本）只差一处：最后停在船身前的海面上，最近那档里看不见城，改量海面。org_push.sh 会自己用它。
量推进各档接不接得上，写网页要的镜头 site/data/orgs/<代号>_push.json。
用法：art/r.sh art/near/_push/data.py <代号> [--w 1600|3200] [--sheet 文件夹]
同一刻所有的层共用一张平面来对齐。平面多高最准，两档两档地试出来（建筑上每一点在两张图里差多少屏幕像素，取中位最小的），越近越贴着屋顶。
push.json 里写了 planeAt（[[镜头离海面多高, 平面多高], …]，由高到低）就用写的，不自己试。
--sheet 出两张图：推进_对位.jpg（每一行是相邻两档，左、右各自的图，最右叠在一起）和 推进_定格.jpg（从近景到终点十二格）。"""
import json
import math
import pathlib
import sys

import cv2
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / '_push'))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / 'tools/site'))
import push_lib as P  # noqa: E402
from outline import Buildings  # noqa: E402

args = ['salvage', *sys.argv[1:]]
option = lambda name, normal=None: args[args.index(name) + 1] if name in args else normal
if not args:
    P.stop(__doc__)
push = P.Push(args[0])
width = int(option('--w', '3200'))
tags = [None, *push.tags]
if len(tags) < 2:
    P.stop('还没有镜头，先跑 levels.py')
for tag in tags:
    if not (push.pictures(tag, width) / 'render.npz').exists():
        P.stop(f'缺渲染 {push.pictures(tag, width).relative_to(P.ROOT)}/render.npz，先跑 art/near/_push/run.sh {push.code}')
building = P.index_of(push.nation, push.city)


def points_of(tag):
    """这一档里看得见的建筑表面，隔几个像素取一个"""
    render = np.load(push.pictures(tag, width) / 'render.npz')
    seen = np.round(render['Object Index']).astype(int) == building
    if not seen.any():
        seen[:] = True                                    # 最后停在水面、空地上，近处几档里已经看不到建筑：就量画面里所有的东西
    seen = seen if seen.mean() > .02 else np.round(render['Object Index']).astype(int) == 2          # 2 是海面
    return P.world(render)[seen][::37 if width > 2000 else 11]


def errors(a, b, plane, points):
    """相邻两档都投到正中间那个镜头，建筑上每一点差多少屏幕像素"""
    first, second = P.on_plane(push.camera(a), plane), P.on_plane(push.camera(b), plane)
    now = P.between(first, second)
    one = P.apply(P.to_view(first, now), P.project(push.camera(a), points))
    two = P.apply(P.to_view(second, now), P.project(push.camera(b), points))
    seen = ((two > 0) & (two < P.VIEW)).all(1)
    return np.hypot(*(one - two).T)[seen]


pairs = list(zip(tags[:-1], tags[1:]))
surface = {tag: points_of(tag) for tag in tags[1:]}
floor = min(float(np.percentile(p[:, 2], 5)) for p in surface.values())
best = []
for a, b in pairs:
    tried = [(float(np.median(errors(a, b, plane, surface[b]))), float(plane)) for plane in np.linspace(floor, push.plane, 24)]
    best.append(min(tried)[1])
planes = np.maximum.accumulate(best)                     # 越近越高，不来回
roof = push.plane


def middle(a, b):
    """两档正中间时镜头离海面多高"""
    return roof + math.exp((math.log(push.altitude(a) - roof) + math.log(push.altitude(b) - roof)) / 2)


plane_at = [[push.altitude(None), planes[0]]]
for i, (a, b) in enumerate(pairs):
    after = planes[i + 1] if i + 1 < len(planes) else roof
    plane_at += [[middle(a, b), planes[i]], [push.altitude(b), (planes[i] + after) / 2]]
plane_at.append([push.altitude('end'), roof])
plane_at = push.plan.get('planeAt') or [[round(float(h), 3), round(float(p), 3)] for h, p in plane_at]


# 对数平时从海平面算起；落点在海平面以下，镜头也会到海平面以下，就从落点往下一格算
base = round(roof - 1, 3) if roof < 0 else 0


def plane_for(altitude):
    heights, values = [math.log(q[0] - base) for q in plane_at][::-1], [q[1] for q in plane_at][::-1]
    return float(np.interp(math.log(altitude - base), heights, values))


for a, b in pairs:
    off = errors(a, b, plane_for(middle(a, b)), surface[b])
    print(f'{a or "近景"} → {b}：平面 {plane_for(middle(a, b)):.2f}，建筑上差 中位 {np.median(off):.1f}、九成五以内 {np.percentile(off, 95):.1f} 像素（1440 宽的窗口）')

fields = lambda c: {'target': [round(c[0], 4), round(c[1], 4)], 'dist': round(c[2], 4), 'fov': c[3], 'f': round(1600 / math.tan(math.radians(c[3]) / 2), 3)}  # noqa: E731
buildings = Buildings(push.near)
data = {
    'planeAt': plane_at,
    'levels': [{'file': f'orgs/{push.code}/img/push-{tag}', **fields(push.camera(tag))} for tag in tags[1:]],
    'end': fields(push.camera('end')),
    'outline': push.plan.get('outline') or buildings.outline(push.city),
    'how': 'target 是镜头正中对着海平面上的哪一点（地图坐标），dist 是镜头到那一点多远，俯角 43.5 度，朝正北，f 按图宽 3200。planeAt 是 [镜头离海面多高, 这时用哪张平面]，由高到低。outline 是建筑在近景图上的外轮廓，像素。',
}
if base:
    data['base'] = base
file = P.ROOT / f'site/data/orgs/{push.code}_push.json'
file.parent.mkdir(parents=True, exist_ok=True)
file.write_text(json.dumps(data, ensure_ascii=False, indent=1))

last = cv2.imread(str(push.pictures(tags[-1], width) / 'base.png'))
size = 1600 / math.tan(math.radians(push.near_camera[3]) / 2)
shrink = (push.altitude('end') - roof) / (push.altitude(tags[-1]) - roof)
h, w = last.shape[:2]
centre = P.project(push.camera(tags[-1]), np.array([[*push.plan['end']['at'][:2], roof]]))[0] * w / 3200
left, top = (max(0, round(c - s * shrink / 2)) for c, s in zip(centre, (w, h)))
view = last[top:top + round(h * shrink), left:left + round(w * shrink)].reshape(-1, 3)[:, ::-1] / 255
middle_colour = np.median(view, 0)
alike = (np.abs(view - middle_colour).max(-1) < .12).mean()
print(f'最后停的那一刻：中间色 [{", ".join(f"{v:.3f}" for v in middle_colour)}]，{alike:.0%} 的画面和它差不多（要九成五以上才化得干净）')
print('写好', file.relative_to(P.ROOT))

if option('--sheet'):
    folder = pathlib.Path(option('--sheet'))
    folder.mkdir(parents=True, exist_ok=True)
    images = {tag: cv2.imread(str(push.pictures(tag, width) / 'base.png')) for tag in tags}

    def warped(tag, now, plane, shape_only=False):
        image = images[tag]
        own = 3200 / image.shape[1]
        matrix = P.to_view(P.on_plane(push.camera(tag), plane), now) @ np.diag([own, own, 1])
        if shape_only:
            return cv2.warpPerspective(np.ones(image.shape[:2], np.float32), matrix, P.VIEW)
        return cv2.warpPerspective(image, matrix, P.VIEW, flags=cv2.INTER_LINEAR).astype(np.float32)

    def save(name, picture):
        cv2.imencode('.jpg', picture, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(str(folder / name))
        print(folder / name)

    rows = []
    for a, b in pairs:
        plane = plane_for(middle(a, b))
        now = P.between(P.on_plane(push.camera(a), plane), P.on_plane(push.camera(b), plane))
        one, two = warped(a, now, plane), warped(b, now, plane)
        both = np.where(warped(b, now, plane, True)[..., None] > .5, (one + two) / 2, one)
        rows.append(np.hstack([cv2.resize(q.astype(np.uint8), (960, 600), interpolation=cv2.INTER_AREA) for q in (one, two, both)]))
    save('推进_对位.jpg', np.vstack(rows))

    # 整段推进：近景到终点十二格，换图的办法和 site/js/inner.js 的 stages() 一样
    ease = lambda low, high, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - low) / (high - low), 0, 1))  # noqa: E731
    start, finish = P.on_plane(push.camera(None), roof), P.on_plane(push.camera('end'), roof)
    frames = []
    for share in np.linspace(0, 1, 12):
        now = P.between(start, finish, share)
        plane = plane_for(now['h'] + roof)
        here = {'x': now['x'], 'y': now['y'] + (plane - roof) * P.COT, 'h': now['h'] + roof - plane, 'f': now['f']}
        out, before = warped(None, here, plane), push.altitude(None) - roof
        for tag in tags[1:]:
            own = push.altitude(tag) - roof
            gone = (math.log(before) - math.log(now['h'])) / (math.log(before) - math.log(own))
            alpha, left_to_go = ease(.30, .75, gone), math.log(now['h'] / own)
            before = own
            if alpha <= 0:
                break
            edge = np.pad(warped(tag, here, plane, True), 1)[1:-1, 1:-1]
            soft = max(1, 260 * .62 * ease(-.14, .24, left_to_go))
            fade = np.clip(cv2.distanceTransform((edge > .99).astype(np.uint8), cv2.DIST_L2, 5) / soft, 0, 1) if left_to_go > -.14 else np.ones_like(edge)
            out += (warped(tag, here, plane) - out) * (alpha * fade)[..., None]
        frames.append(cv2.resize(np.clip(out, 0, 255).astype(np.uint8), (720, 450), interpolation=cv2.INTER_AREA))
    save('推进_定格.jpg', np.vstack([np.hstack(frames[i:i + 3]) for i in range(0, 12, 3)]))
