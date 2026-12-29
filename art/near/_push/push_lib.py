"""推进图共用的零件：读一家的 push.json、几档镜头、投影的算法。别的脚本从这里拿，不单独运行。
镜头写成 (x, y, dist, fov)：对着海平面上哪一点（地图坐标）、离那一点多远、张角。俯角 43.5 度、朝正北，二十国都一样。"""
import json
import math
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
NEAR = HERE.parent
ROOT = NEAR.parents[1]
PITCH = math.radians(43.5)
SIN, COS, COT = math.sin(PITCH), math.cos(PITCH), 1 / math.tan(PITCH)
VIEW = (1440, 900)                    # 误差按这么大的窗口算
sys.path.insert(0, str(NEAR / 'common'))


def load(path):
    return json.loads(pathlib.Path(path).read_text())


def stop(words):
    raise SystemExit(f'停下：{words}')


class Push:
    """一家的推进：art/near/_<代号>/push.json 加上它那一国的近景"""

    def __init__(self, code):
        self.code = code
        self.home = NEAR / f'_{code}'
        if not (self.home / 'push.json').exists():
            stop(f'没有 art/near/_{code}/push.json，先跑 art/r.sh art/near/_push/new.py {code}')
        self.plan = load(self.home / 'push.json')
        self.near, self.city = self.plan['near'], self.plan['city']
        end = self.plan.get('end')
        if not end or not end.get('h'):
            stop(f'art/near/_{code}/push.json 里的 end 还没填，先跑 art/r.sh art/near/_push/roof.py {self.near} {self.city}')
        self.plane = end['at'][2]
        self.nation = load(NEAR / self.near / 'nation.json')
        camera = self.nation['camera']
        self.near_camera = (*camera['target'], camera['dist'], camera['fov'])

    @property
    def tags(self):
        """['1', '2', …]：由远到近的几档"""
        return sorted((f.stem[5:] for f in self.home.glob('view_*.json')), key=int)

    def camera(self, tag):
        """tag 是 None（近景自己）、'1'…、'end'"""
        if tag is None:
            return self.near_camera
        c = load(self.home / ('end.json' if tag == 'end' else f'view_{tag}.json'))['camera']
        return (*c['target'], c['dist'], c['fov'])

    def pictures(self, tag, width=3200):
        """这一档的渲染和图放在哪"""
        return ROOT / (f'out/near/{self.near}/3200' if tag is None else f'out/near/_{self.code}/view_{tag}/{width}')

    def altitude(self, tag):
        return self.camera(tag)[2] * SIN


def index_of(nation, city):
    """渲染里这座城的编号，和 common/scene.py 的 INDEX 同一个算法"""
    cities, hamlets = list(nation['cities']), list(nation.get('hamlets', {}))
    if city in cities:
        return 10 + cities.index(city)
    if city in hamlets:
        return 20 + hamlets.index(city)
    stop(f'这一国没有叫 {city} 的城，有：{"、".join([*cities, *hamlets])}')


def on_plane(camera, plane, width=3200):
    """同一个镜头，放到高 plane 的平面上说：对着哪一点、离平面多高、焦距"""
    x, y, dist, fov = camera
    return {'x': x, 'y': y + plane * COT, 'h': dist * SIN - plane, 'f': width / 2 / math.tan(math.radians(fov) / 2)}


def ground_to_view(q, cx, cy, scale=1):
    depth = np.array([0, -COS, COS * q['y'] + q['h'] / SIN])
    f = q['f'] * scale
    return np.stack([np.array([f, 0, -f * q['x']]) + cx * depth, np.array([0, f * SIN, -f * SIN * q['y']]) + cy * depth, depth])


def between(a, b, share=.5):
    """两个镜头之间走到几成，高度按对数走"""
    h = math.exp((1 - share) * math.log(a['h']) + share * math.log(b['h']))
    t = (a['h'] - h) / (a['h'] - b['h'])
    return {'x': a['x'] + (b['x'] - a['x']) * t, 'y': a['y'] + (b['y'] - a['y']) * t, 'h': h, 'f': a['f']}


def to_view(q, now):
    """图上像素（3200 宽）→ 窗口像素"""
    return ground_to_view(now, VIEW[0] / 2, VIEW[1] / 2, VIEW[0] / 3200) @ np.linalg.inv(ground_to_view(q, 1600, 1000))


def project(camera, points):
    """真实镜头里这些三维点落在图的哪个像素（3200 宽）"""
    x, y, dist, fov = camera
    f = 1600 / math.tan(math.radians(fov) / 2)
    dx, dy, dz = points[:, 0] - x, points[:, 1] - (y + dist * COS), points[:, 2] - dist * SIN
    depth = -dy * COS - dz * SIN
    return np.stack([1600 + f * dx / depth, 1000 - f * (-dy * SIN + dz * COS) / depth], -1)


def apply(matrix, points):
    q = np.c_[points, np.ones(len(points))] @ matrix.T
    return q[:, :2] / q[:, 2:]


def world(render):
    """渲染里每个像素的地图坐标和高度"""
    position, origin = render['Position'], render['origin']
    return np.stack([position[..., 0] + origin[0], origin[1] - position[..., 1], position[..., 2]], -1)
