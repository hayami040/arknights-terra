"""把远景、二十国近景的位置数据和人物关系，整理成网页要的一份 site/data/atlas.json。原始数据只读。

用法（在项目文件夹里）：art/r.sh tools/site/build_data.py

atlas.json 的样子（坐标都是 3200×2000 图上的像素，除非另外说明）：
  size                 图的宽高
  pitch                所有镜头共同的俯角（度）
  places.<id>          terra 是远景，其余是二十国
    name               读屏和标题用的名字
    camera             x、y：画面中心对着地图上哪一点；h：镜头离地砖面多高；f：焦距（图上像素）
    safe               必须看得见的范围 [左, 上, 右, 下]：头像、人名、标题、国名都在里面
    texts              标题、城名、国名的框：指着人的时候这些字不跟着退后
    cities             城的框（线的概括要避开）
    people             name、head 头像框、label 人名框；远景多一个 home：他在哪一国
    ties               a、b 两端；summary 一句话；path 走向；lit 露在头像和人名外面的那几段；
                       朝画外的线多 fade：从哪淡到哪；对方在他那一国是代表的，再多 home：他在哪一国
    nations            只有远景有：id、label 国名框、area 点击区、outline 国界
"""
import json
import pathlib
import re
import sys

import cv2
import numpy as np

PROJECT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT / 'art'))
from terra_comp import borders, emblem  # noqa: E402  只借两个算形状的函数

WIDTH, HEIGHT = 3200, 2000
PITCH = 43.5                 # 远景和二十国的镜头俯角都一样，朝向都是正北，所以两张图之间只差一次平面透视
FAR_GROUND = 5.6             # 远景里版图地砖离海面的高度；近景的在各自 meta.json 的 ground_z
FAR_FOLDER_ID = 'terra'
EXTRA_IDS = {'罗德岛': 'rhodes', '阿戈尔': 'aegir'}      # terra_d.json 里这两个的 id 是空的


def load(path):
    return json.load(open(PROJECT / path))


# ---------- 镜头 ----------

def camera_of(target, dist, focal, ground):
    """镜头对着地砖面上的哪一点（地图坐标）、离地砖面的高度、焦距（像素）。
    原来的 target 在海平面上；换到高出 ground 的地砖面，对着的点往南挪一点"""
    pitch = np.deg2rad(PITCH)
    return {
        'x': round(target[0], 3),
        'y': round(target[1] + ground / np.tan(pitch), 3),
        'h': round(dist * np.sin(pitch) - ground, 3),
        'f': round(focal, 3),
    }


def project(camera, points, z):
    """地图坐标加离地砖面的高度 z → 图上像素。和网页里 camera.js 的算法是同一个"""
    pitch = np.deg2rad(PITCH)
    points = np.asarray(points, float).reshape(-1, 2)
    stand = camera['y'] + camera['h'] / np.tan(pitch)                    # 镜头站在对着的那一点的南边
    dx, dy, dz = points[:, 0] - camera['x'], points[:, 1] - stand, np.asarray(z, float) - camera['h']
    depth = -dy * np.cos(pitch) - dz * np.sin(pitch)
    u = WIDTH / 2 + camera['f'] * dx / depth
    v = HEIGHT / 2 - camera['f'] * (-dy * np.sin(pitch) + dz * np.cos(pitch)) / depth
    return np.stack([u, v], -1)


# ---------- 线 ----------

def svg_path(points):
    return 'M' + 'L'.join(f'{x:.0f} {y:.0f}' for x, y in points)


def in_head(points, box):
    """点在不在六边形头像里（尖角朝上；宽取半宽为 1，高取半高为 1）"""
    left, top, right, bottom = box
    u = np.abs(points[:, 0] - (left + right) / 2) / ((right - left) / 2)
    v = np.abs(points[:, 1] - (top + bottom) / 2) / ((bottom - top) / 2)
    return np.maximum(u, u / 2 + v) < 1


def in_box(points, box, pad=3):
    left, top, right, bottom = box
    return (points[:, 0] > left - pad) & (points[:, 0] < right + pad) & (points[:, 1] > top - pad) & (points[:, 1] < bottom + pad)


def visible_path(points, people):
    """线在成品图里被头像和人名盖住；亮起来的那一层也要让开同样的地方，不然会划过脸"""
    points = np.asarray(points, float)
    steps = np.r_[0, np.cumsum(np.hypot(*np.diff(points, axis=0).T))]
    fine = np.arange(0, steps[-1], 4.0)
    dense = np.stack([np.interp(fine, steps, points[:, i]) for i in (0, 1)], -1)
    hidden = np.zeros(len(dense), bool)
    for person in people:
        hidden |= in_head(dense, person['head']) | in_box(dense, person['label'])
    pieces, start = [], None
    for i, covered in enumerate([*hidden, True]):
        if not covered and start is None:
            start = i
        if covered and start is not None:
            piece = dense[start:i]
            if len(piece) > 3:
                keep = np.unique(np.r_[np.arange(0, len(piece), 4), len(piece) - 1])
                pieces.append(svg_path(piece[keep]))
            start = None
    return ''.join(pieces)


def fade_of(points):
    """朝画外的线在成品里走到三分之一以后慢慢淡没：给网页的那一层同样的淡法（渐变的起点和终点）"""
    points = np.asarray(points, float)
    return [round(v) for v in (*points[int(len(points) * .35)], *points[-1])]


# ---------- 人物关系 ----------

class Relations:
    """两个人之间那条线的一句话概括。各国自己的文件优先，跨国的在另一份里"""

    def __init__(self, ids):
        self.by_nation = {i: self.index(load(f'research/factions/{i}.json')['ties']) for i in ids}
        self.across = self.index(load('research/factions/跨国关系.json')['ties'])
        self.missing = []

    @staticmethod
    def index(ties):
        return {frozenset((t['a'], t['b'])): t['summary'] for t in ties if t.get('summary')}

    def summary(self, place, a, b):
        pair = frozenset((a, b))
        text = self.by_nation.get(place, {}).get(pair) or self.across.get(pair)
        if not text:
            self.missing.append(f'{place}：{a}和{b}')
        return text or ''


# ---------- 近景 ----------

def union(boxes, margin):
    boxes = np.array(boxes, float)
    return [round(v) for v in (max(0, boxes[:, 0].min() - margin), max(0, boxes[:, 1].min() - margin),
                               min(WIDTH, boxes[:, 2].max() + margin), min(HEIGHT, boxes[:, 3].max() + margin))]


def near_place(place, relations, homes):
    meta, boxes = load(f'out/near/{place}/meta.json'), load(f'out/near/{place}/boxes.json')
    kind = lambda *names: [b for b in boxes['box'] if b['kind'] in names]  # noqa: E731
    labels = {b['name']: b['box'] for b in kind('人名')}
    people = [{'name': b['name'], 'head': b['box'], 'label': labels[b['name']]} for b in kind('头像')]
    ties = []
    for line in boxes['line']:
        tie = {'a': line['a'], 'b': line['b'], 'summary': relations.summary(place, line['a'], line['b']),
               'path': svg_path(line['points']), 'lit': visible_path(line['points'], people)}
        if line['out']:
            tie['fade'] = fade_of(line['points'])
            if line['b'] in homes:
                tie['home'] = homes[line['b']]
        ties.append(tie)
    texts = [b['box'] for b in kind('标题', '城名')]
    return {
        'name': meta['name'],
        'camera': camera_of(meta['camera']['target'], meta['camera']['dist'], meta['proj'][0][0] * WIDTH / 2, meta['ground_z']),
        'safe': union(texts + [p['head'] for p in people] + [p['label'] for p in people], 40),
        'texts': texts,
        'cities': [b['box'] for b in kind('城')],
        'people': people,
        'ties': ties,
    }


# ---------- 远景 ----------

def hex_corners(grid):
    """一格六个角的地图坐标。公式同 art/terra_comp.py 的 hexes()"""
    p = grid
    angles = np.deg2rad(np.arange(6) * 60 + 30)

    def corners(column, row):
        centre = np.array([[column + (row % 2) * .5, row * np.sqrt(3) / 2]])
        uv = centre + np.stack([np.cos(angles), np.sin(angles)], -1) / np.sqrt(3)
        q = uv @ np.array([[p[0], p[2]], [p[1], p[3]]]).T
        return q / (1 + p[6] * q[:, :1] / 1000 + p[7] * q[:, 1:] / 1000) + np.array([p[4], p[5]])
    return corners


def terrain_height():
    """远景地形上一点离海面多高：国界线在成品里是贴着地势画的"""
    world = np.load(PROJECT / 'out/terra_world_d.npz')
    height, res, x0, y0 = world['H'], float(world['res']), float(world['X0']), float(world['Y0'])

    def at(points):
        points = np.asarray(points, float).reshape(-1, 2)
        u, v = np.float32((points[:, 0] - x0) / res - .5), np.float32((points[:, 1] - y0) / res - .5)
        z = cv2.remap(height, u.reshape(-1, 1), v.reshape(-1, 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return np.maximum(z.ravel(), 0) + .2
    return at


def emblem_corners(name, nation):
    """徽记印在地上占的那块平行四边形（地图坐标）。尺寸照 art/d/terra_comp_d.py"""
    shape = emblem(name, 420).shape
    height = nation['h'] * 1.5
    half_w, half_h = height * shape[1] / shape[0] / 2, height * 1.30 / 2
    x, y = nation.get('gat', nation['at'])
    return [[x - half_w, y - half_h], [x + half_w, y - half_h], [x + half_w, y + half_h], [x - half_w, y + half_h]]


def nation_shapes(nations, camera, boxes):
    """每国的点击区和国界。点击区互不重叠：徽记垫底（大国在下、小国在上），版图格子压在上面，国名最优先。
    谢拉格、米诺斯、拉特兰、卡兹戴尔、汐斯塔的格子只有一两格，罗德岛是船，阿戈尔没有格子，靠徽记、船和国名才点得到"""
    data = load('out/terra_hex_d.json')
    corners, height = hex_corners(data['p']), terrain_height()
    cells = {}
    for column, row, owner in data['cells']:
        cells.setdefault(owner, []).append(corners(column, row))
    to_picture = lambda points: project(camera, points, height(points) - FAR_GROUND)  # noqa: E731

    scale = .5                                                          # 在缩小一半的图上涂色分区，再描边
    canvas = np.zeros((int(HEIGHT * scale), int(WIDTH * scale)), np.uint8)
    ids = list(nations)

    def paint(points, place):
        cv2.fillPoly(canvas, [np.round(np.asarray(points) * scale).astype(np.int32)], ids.index(place) + 1)

    def paint_box(box, place, pad):
        left, top, right, bottom = box
        paint([[left - pad, top - pad], [right + pad, top - pad], [right + pad, bottom + pad], [left - pad, bottom + pad]], place)

    names = {b[1]: b[2:] for b in boxes if b[0] == '国名'}
    ship = next(b[2:] for b in boxes if b[0] == '船')
    for place in sorted(ids, key=lambda i: -len(cells.get(i, []))):
        nation = nations[place]
        if not nation.get('ship'):
            paint(project(camera, emblem_corners(nation['name'], nation), 6.0 - FAR_GROUND), place)
    for place, hexes in cells.items():
        for points in hexes:
            paint(to_picture(points), place)
    paint_box(ship, 'rhodes', 6)
    for place in ids:
        paint_box(names[nations[place]['name']], place, 14)

    outlines = borders({(c, r): owner for c, r, owner in data['cells']}, corners)
    shapes = []
    for number, place in enumerate(ids, 1):
        found, _ = cv2.findContours((canvas == number).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        area = ''.join(svg_path(cv2.approxPolyDP(c, .8, True)[:, 0] / scale) + 'Z' for c in found if cv2.contourArea(c) > 40)
        outline = ''.join(svg_path(to_picture(segment)) for segment in outlines.get(place, []))
        shapes.append({'id': place, 'name': nations[place]['name'], 'label': names[nations[place]['name']], 'area': area, 'outline': outline})
    return shapes


def far_place(relations, homes):
    layout, boxes = load('art/d/terra_d.json'), load('out/terra_d_boxes.json')
    nations = {n['id'] or EXTRA_IDS[name]: {**n, 'name': name} for name, n in layout['nations'].items()}
    id_of = {n['name']: place for place, n in nations.items()}
    lens = layout['camera']
    camera = camera_of(lens['target'], lens['dist'], WIDTH / 2 / np.tan(np.deg2rad(lens['fov'] / 2)), FAR_GROUND)
    pick = lambda kind: {b[1]: b[2:] for b in boxes['box'] if b[0] == kind}  # noqa: E731
    heads, labels, names = pick('头像'), pick('人名'), pick('国名')
    people = []
    for name, head in heads.items():
        home = id_of[layout['people'][name]['nation']]
        if homes.get(name) != home:
            raise SystemExit(f'{name}在远景里属于{home}，在近景里却不是那一国的代表')
        people.append({'name': name, 'head': head, 'label': labels[name], 'home': home})
    ties = [{'a': a, 'b': b, 'summary': relations.summary('', a, b), 'path': svg_path(points), 'lit': visible_path(points, people)}
            for a, b, points in boxes['line']]
    highest = min(y for *_, points in boxes['line'] for _, y in points)
    left_right = [0, highest, WIDTH, highest]                            # 版图左右都顶到图边，两边一点都不能裁
    return {
        'name': '泰拉',
        'camera': camera,
        'safe': union([left_right, *heads.values(), *labels.values(), *names.values()], 24),
        'texts': list(names.values()),
        'cities': list(pick('船').values()),
        'people': people,
        'ties': ties,
        'nations': nation_shapes(nations, camera, boxes['box']),
    }


# ---------- 核对 ----------

def check_frame_limit(places):
    """指着人时画面最多认多少个框，写死在 painter.js 里；超出的会被悄悄丢掉，那几个头像就跟着退后"""
    limit = int(re.search(r'const MAX_KEEP = (\d+)', (PROJECT / 'site/js/painter.js').read_text())[1])
    for place in places.values():
        count = len(place['texts']) + len(place['people'])
        if count > limit:
            raise SystemExit(f'{place["name"]}的标题、地名加头像有 {count} 个，超过了 {limit} 个：'
                             f'把 site/js/painter.js 开头的 MAX_KEEP 改成 {count} 或更大，再跑一次')


def far_base_is_current(layout):
    """无字的远景底图和定稿的远景是不是同一片地。头像、字、线、徽记周围不算，其余地方本来几乎逐像素相同；
    有一片一百五十像素见方的对不上就算地面换过。正好整片藏在头像和徽记底下的看不出来"""
    boxes = load('out/terra_d_boxes.json')
    final, base = (cv2.imdecode(np.fromfile(PROJECT / path, np.uint8), cv2.IMREAD_COLOR).astype(int)
                   for path in ('定稿/泰拉_远景.png', 'tools/site/far/base.png'))
    around = 50
    ignored = np.zeros(final.shape[:2], np.uint8)
    for _, _, left, top, right, bottom in boxes['box']:
        cv2.rectangle(ignored, (int(left) - around, int(top) - around), (int(right) + around, int(bottom) + around), 1, -1)
    for _, _, points in boxes['line']:
        cv2.polylines(ignored, [np.int32(points)], False, 1, around * 2)
    lens = layout['camera']
    camera = camera_of(lens['target'], lens['dist'], WIDTH / 2 / np.tan(np.deg2rad(lens['fov'] / 2)), FAR_GROUND)
    for name, nation in layout['nations'].items():
        if not nation.get('ship'):
            corners = np.int32(project(camera, emblem_corners(name, nation), 6.0 - FAR_GROUND))
            cv2.fillPoly(ignored, [corners], 1)
            cv2.polylines(ignored, [corners], True, 1, around)
    changed = np.abs(final - base).max(-1) > 4
    return changed[ignored == 0].mean() < .004                           # 现在是 0.2%，是几条线的影子


def main():
    layout = load('art/d/terra_d.json')
    nations = layout['nations']
    ids = [n['id'] or EXTRA_IDS[name] for name, n in nations.items()]
    homes = {}                                                           # 谁是哪一国近景里的代表
    for place in ids:
        for box in load(f'out/near/{place}/boxes.json')['box']:
            if box['kind'] == '头像':
                if box['name'] in homes:
                    raise SystemExit(f'{box["name"]}同时是两国的代表：{homes[box["name"]]}、{place}')
                homes[box['name']] = place
    relations = Relations(ids)
    places = {FAR_FOLDER_ID: far_place(relations, homes), **{i: near_place(i, relations, homes) for i in ids}}

    check_frame_limit(places)
    if not far_base_is_current(layout):
        print('提醒：远景的地面和无字底图对不上了，多半是远景重画过。请改跑 tools/site/build.sh --far，不然推镜头时地面会换样')

    target = PROJECT / 'site/data/atlas.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({'size': [WIDTH, HEIGHT], 'pitch': PITCH, 'places': places}, ensure_ascii=False, separators=(',', ':'), default=float))
    near = [places[i] for i in ids]
    print(f'数据：{target.relative_to(PROJECT)}，{target.stat().st_size / 1024:.0f} KB')
    print(f'近景 {len(near)} 国，{sum(len(p["people"]) for p in near)} 人，{sum(len(p["ties"]) for p in near)} 条线，'
          f'其中能顺着走到别国的 {sum("home" in t for p in near for t in p["ties"])} 条')
    print(f'远景 {len(places[FAR_FOLDER_ID]["people"])} 人，{len(places[FAR_FOLDER_ID]["ties"])} 条线')
    print('没有概括的线：' + ('、'.join(relations.missing) or '无'))


if __name__ == '__main__':
    main()
