"""把 book.py 渲的三路光合成网页要的图：窗光落在哪、多暖多亮、暗部留多少，都在这里定，不用重渲。同一处的光在每一层里算出来一样，所以叠起来没有缝。
用法（项目文件夹里）：art/r.sh art/orgs/glasgow/pack.py wide|tall [room bits people sky p0 …]     不写就全出，写到 site/orgs/glasgow/img/
                   art/r.sh art/orgs/glasgow/pack.py dusk                                       黄昏那两层
                   art/r.sh art/orgs/glasgow/pack.py plan                                       谁坐哪、图各盖多大一块，写 site/orgs/glasgow/plan.js"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; IMG = ROOT / 'site/orgs/glasgow/img'; TEX = ROOT / 'out/orgs/glasgow/tex'; PLAN = json.loads((HERE / 'seats.json').read_text()); NAMES = list(PLAN['wide']['seats'])
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); c3 = lambda *v: np.array(v, np.float32); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
SKY = {'wide': [0, 24, 1221, 214], 'tall': [0, 110, 730, 450]}
# 窗格投在书上的样子：斜着往右下错开。书页的单位
PANES = {'wide': [(((-350, -103), (450, -103), (754, 309), (-80, 309)), 1.), (((558, -103), (1000, -103), (1304, 309), (862, 309)), .92), (((-22, 387), (812, 387), (1050, 709), (206, 709)), .74), (((920, 387), (1362, 387), (1600, 709), (1158, 709)), .60)],
         'tall': [(((-330, -103), (228, -103), (470, 300), (-70, 300)), 1.), (((316, -103), (760, -103), (1000, 300), (560, 300)), .92), (((-20, 372), (514, 372), (742, 756), (206, 756)), .78), (((604, 372), (1040, 372), (1270, 756), (832, 756)), .66), (((254, 826), (786, 826), (960, 1120), (428, 1120)), .50)]}


class Mode:
    def __init__(self, name): self.name, self.P, self.shot = name, PLAN[name], ROOT / f'out/orgs/glasgow/shot/{name}'; self.W, self.H = self.P['w'], self.P['h']; self.glow = None

    def light(self, layer):
        """三路光相加，还没压：返回 线性的光、透明度、范围、每单位几个像素"""
        key, lamp, fill = (np.load(self.shot / f'{layer}_{k}.npy').astype(np.float32) for k in ('key', 'lamp', 'fill')); q = json.loads((self.shot / f'{layer}.json').read_text()); (x0, y0, x1, y1), k = q['box'], q['dense']; h, w = key.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = x0 + (x + .5) / k, y0 + (y + .5) / k; alpha = None
        if key.shape[2] == 4: alpha = np.clip(key[..., 3], 0, 1); key, lamp, fill = (a[..., :3] / np.maximum(a[..., 3:], 1e-3) for a in (key, lamp, fill))
        sun = np.zeros((h, w), np.float32)
        for poly, strong in PANES[self.name]: m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.int32((np.array(poly, np.float32) - [x0, y0]) * k * 16)], 255, cv2.LINE_AA, 4); sun = np.maximum(sun, cv2.GaussianBlur(m / np.float32(255), (0, 0), 12 * k, borderType=cv2.BORDER_REPLICATE) * strong)
        sun = .06 + .94 * sun; near = np.hypot((X - 140) / 1.25, Y - 47); H = self.H; down = 1 - .66 * sm(.65 * H, 1.16 * H, Y)
        L = key * (sun * (.66 + .46 * sm(1050, 60, near)) * down)[..., None] * c3(1.0, .85, .62) * .74 + lamp * c3(1., .76, .46) * .13 + fill * (.200 - .08 * sm(500, 1500, np.hypot(X - 110, Y - 57)))[..., None] * c3(.98, .88, .80) * down[..., None]; g = L.mean(-1, keepdims=True); return g + (L - g) * 1.02, alpha, (x0, y0, x1, y1), k

    def halo(self, box, shape):
        """最亮的地方晕开的那一层光，照整张桌子算一次，别的层取自己那一块"""
        if self.glow is None: L, _, b, k = self.light('room'); small = cv2.resize(L, None, fx=.5 / k, fy=.5 / k, interpolation=cv2.INTER_AREA); self.glow = (cv2.GaussianBlur(np.maximum(small - .62, 0), (0, 0), 13), b)
        G, b = self.glow; h, w = shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = box[0] + (x + .5) / w * (box[2] - box[0]), box[1] + (y + .5) / h * (box[3] - box[1]); return cv2.remap(G, (u - b[0]) * .5 - .5, (v - b[1]) * .5 - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    def tone(self, L, box, veil=1.): out = np.clip(1 - np.exp(-1.62 * (L + self.halo(box, L.shape) * .30 * veil)), 0, 1) ** (1 / 2.2); return np.clip(out + .30 * (out - .5) * (1 - np.abs(out * 2 - 1)), 0, 1)

    def plain(self, layer):
        L, _, box, k = self.light(layer)
        if not (layer[0] == 'p' and layer[1:].isdigit()): return self.tone(L, box)
        m = self.portrait(int(layer[1:]), box, L.shape, k); return self.tone(L * (1 - m * (1 - c3(.55, .60, .68))), box, 1 - .86 * m)

    def portrait(self, i, box, shape, k):
        """大照片正好摆在灯底下，黑头发、黑帽子会被照成棕的。照片里头（橙边以内、胶带以外）的光和晕光要压下来。返回这一块在哪，0 到 1"""
        b, h, w = self.P['big'], *shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); X, Y = box[0] + (x + .5) / k - b['x'], box[1] + (y + .5) / k - b['y']; K = b['hex'] / 118; soft = lambda d: np.clip(d * k + .5, 0, 1)
        turn = np.radians((-2.2, 1.6, -1.4, 2.0, -1.8, 1.4, -2.6)[i]); c, s = np.cos(turn), np.sin(turn); u, v = X * c + Y * s, -X * s + Y * c; inner = soft((59 - 2.9) * K - np.maximum(np.abs(u), np.abs(u) / 2 + np.abs(v) * .8660254))
        a = turn - np.pi / 2; far = (b['hex'] / 2 + K * 4.4) * 1.1547 - 9 * K * .82; q = K * .82; X, Y = X - far * np.cos(a) - (2, -3, 1, 3, -2, 2, -3)[i] * q, Y - far * np.sin(a); t = np.radians((-13, 8, -5, 13, -9, 6, -16)[i]); u, v = X * np.cos(t) + Y * np.sin(t), -X * np.sin(t) + Y * np.cos(t)
        tape = soft((58, 52, 64, 54, 60, 52, 56)[i] * q / 2 - np.abs(u) + 1) * soft(17 * q / 2 - np.abs(v) + .6); return (inner * (1 - tape))[..., None]

    def lifted(self, layer):
        """东西自己加上它投的影子，合成一张透明的图"""
        L, a, box, k = self.light(f'{layer}_on'); C = self.tone(L, box); under = self.plain(f'{layer}_under'); b = json.loads((self.shot / 'room.json').read_text())['box']; x, y = round((box[0] - b[0]) * k), round((box[1] - b[1]) * k); bare = self.room[y:y + a.shape[0], x:x + a.shape[1]]
        shade = np.clip(1 - (under.mean(-1) + .004) / (bare.mean(-1) + .004), 0, 1); shade = np.clip((cv2.GaussianBlur(shade, (0, 0), .7) - .02) * 1.03, 0, 1); hh, ww = shade.shape; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32); shade *= sm(0, 26 * k, np.minimum(np.minimum(xx, ww - 1 - xx), np.minimum(yy, hh - 1 - yy))) if layer == 'bits' else 1; A = a + (1 - a) * shade; return np.dstack([C * (a / np.maximum(A, 1e-4))[..., None], A])

    def sky(self):
        """云和羽兽：三遍叠成竖的一长条，颜色按那一处的光算"""
        L, _, b, k = self.light('room'); x0, y0, x1, y1 = SKY[self.name]; cut = L[round((y0 - b[1]) * k):round((y1 - b[1]) * k), round((x0 - b[0]) * k):round((x1 - b[0]) * k)]; E = cv2.GaussianBlur(cut / lin(c3(.90, .84, .68)), (0, 0), 24 * k); out = []
        for n in range(3): q = cv2.imread(str(TEX / f'{self.name}-sky{n}_色.png'), cv2.IMREAD_UNCHANGED).astype(np.float32)[round(y0 * 3):round(y1 * 3)] / 255; a = q[..., 3:]; q = np.dstack([q[..., 2::-1] * a, a]); q = cv2.resize(q, (E.shape[1], E.shape[0]), interpolation=cv2.INTER_AREA); a = q[..., 3:]; out.append(np.dstack([self.tone(lin(q[..., :3] / np.maximum(a, 1e-3)) * E, SKY[self.name]) , a]))
        return np.concatenate(out)

    @property
    def room(self):
        if not hasattr(self, '_room'): self._room = self.plain('room')
        return self._room


def save(name, a, quality=84):
    a = np.clip(a * 255 + np.random.default_rng(1).uniform(-.5, .5, a.shape) + .5, 0, 255).astype(np.uint8); f = IMG / f'{name}.webp'; Image.fromarray(a).save(f, quality=quality, method=6, alpha_quality=92, exact=False); print(f.name, a.shape[1], a.shape[0], round(f.stat().st_size / 1024), 'KB', flush=True)


def plan():
    out = {}
    for name, P in PLAN.items():
        if name == 'note': continue
        shot = ROOT / f'out/orgs/glasgow/shot/{name}'; box = lambda k: json.loads((shot / f'{k}.json').read_text())['box']; beam = lambda x: P['beam'][0] + (P['beam'][1] - P['beam'][0]) * x / P['w']; m = P['margin']
        out[name] = dict(w=P['w'], h=P['h'], dense=json.loads((shot / 'room.json').read_text())['dense'], hex=P['hex'] + 2 * m, name=P['name'], thick=P['thick'], beam=P['beam'], tilt=round(float(np.degrees(np.arctan2(P['beam'][1] - P['beam'][0], P['w']))), 2), room=box('room'), bits=box('bits_on'), people=box('people_on'), page=box('p0'), sky=SKY[name], big=dict(P['big'], hex=round(P['big']['hex'] * (1 + 2 * 4.4 / 118), 1)), seats={n: dict(x=q[0], y=q[1], beam=round(beam(q[0]), 1), stand=n == '达格达', name=round(beam(q[0]) + P['thick'] + (9 if name == 'wide' else 7), 1)) for n, q in P['seats'].items()})
    f = ROOT / 'site/orgs/glasgow/plan.js'; f.write_text('// art/orgs/glasgow/pack.py 写的，不手改：书多大、谁坐哪、每张图盖住哪一块。单位是书页的单位，从书页左上角量\nexport const PLAN = ' + json.dumps(out, ensure_ascii=False, indent=1) + '\n'); print(f.relative_to(ROOT))


if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    if what == 'plan': plan()
    elif what == 'dusk':
        for k in ('back', 'front'): a = cv2.imread(str(ROOT / f'out/orgs/glasgow/dusk/dusk-{k}.png'), cv2.IMREAD_UNCHANGED); a = cv2.resize(a, (2560, 1600), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; save(f'dusk-{k}', a[..., [2, 1, 0, 3][:a.shape[2]]], 82)
    else:
        M = Mode(what)
        for layer in rest or ['room', 'bits', 'people', 'sky', *(f'p{i}' for i in range(7))]: save(f'{layer}-{what}', M.room if layer == 'room' else M.sky() if layer == 'sky' else M.lifted(layer) if layer in ('bits', 'people') else M.plain(layer))
