"""活的炉火：炉口那一小块逐格合好（火苗、柴挡住的地方、炉膛砖跟着明暗），拼成一张大图给网页一格格放。
静止的那张（room-*.webp）里烧的就是第 STILL 格，所以从静止接到会动，看不出换图。
用法：先跑 hollow.sh，再 art/r.sh art/orgs/autonomy/fire_web.py        产物 site/orgs/autonomy/img/fire-wide.webp、fire-tall.webp，和 fire.js 里的火势"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from fire import FPS, HU, N, STILL, TEX, WU, colour
out = {}
for shape, fx, floor, cx, cy, crop in (('wide', 514, 646, 720, 380, (424, 530, 604, 656)), ('tall', 372, 880, 410, 500, (282, 764, 462, 890))):
    sys.argv = ['', shape]; sys.modules.pop('finish', None); import finish as Q
    Q.only(crop); T = np.load(TEX / '火.npz')['T'].astype(np.float32); f, l, b = (np.load(Q.D / f'hollow_{shape}_{n}.npy').astype(np.float32) for n in ('火', '灯', '底')); M = [np.load(Q.D / f'mask_{shape}_{i}_罩.npy').astype(np.float32)[..., :1].clip(0, 1) for i in (0, 1)]; h, w = f.shape[:2]; k = w / (crop[2] - crop[0])
    x0, y0 = (-380, 20) if shape == 'wide' else (-30, 20); y1, x1 = round((crop[1] - y0) * k), round((crop[0] - x0) * k); lit = np.load(Q.D / f'room_{shape}_火.npy')[y1:y1 + h, x1:x1 + w].astype(np.float32); m = np.maximum(*M); f = f * m + lit * (1 - m)          # 火苗挡不到的地方（铜边、柴、石头）用正式图的，那上面有火的反光
    def place(img, layer):
        """火这层贴图在画面上落在哪：离镜头近一点就大一点"""
        y, dx, zz = ((-.60, 0., .02), (-.30, .10, .05))[layer]; s = 17 / (17 + y); left = cx + (fx / 100 - WU / 2 + dx - cx / 100) * 100 * s; top = cy + (floor / 100 - zz - HU - cy / 100) * 100 * s; q = 100 * s / (img.shape[1] / WU); return cv2.warpAffine(img, np.array([[q * k, 0, (left - crop[0]) * k], [0, q * k, (top - crop[1]) * k]], np.float32), (w, h), flags=cv2.INTER_LINEAR if q * k > .7 else cv2.INTER_AREA)
    heat = T.mean((1, 2)); heat = (heat + np.roll(heat, 31 - 0)) / 2; heat = heat / heat.mean(); frames = []
    for i in range(N):
        a = f * (1 + .55 * (heat[i] - heat[STILL[0]])) + l + b
        for layer, e in ((1, .55), (0, 1.)):
            c, al = colour(T[(i + (STILL[1] - STILL[0]) * layer) % N]); c, al = (c[:, ::-1], al[:, ::-1]) if layer else (c, al); c, al = place(c.copy(), layer), place(al.copy(), layer)[..., None]; a = a * (1 - al * M[layer]) + c * e * M[layer]
        frames.append(Q.grade(a)[0])
    still = np.asarray(Image.open(Q.D / f'room_{shape}_画.png'), np.float32) / 255; S = still[y1:y1 + h, x1:x1 + w]; F = np.array(frames); diff = np.abs(F[STILL[0]] - S).mean(-1)
    # 边上羽化，和静止的那张接得上；只留炉口
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); px, py = (xx + .5) / k + crop[0], (yy + .5) / k + crop[1]; st = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); al = st(82, 70, np.abs(px - fx)) * st(crop[1] + 2, crop[1] + 12, py) * st(floor + 4, floor - 4, py); box = [round(v * k) for v in (fx - 84 - crop[0], 2, fx + 84 - crop[0], floor + 6 - crop[1])]; F = F[:, box[1]:box[3], box[0]:box[2]]; A = al[box[1]:box[3], box[0]:box[2]]; H, W = A.shape
    sheet = np.zeros((8 * H, 8 * W, 4), np.uint8); [sheet.__setitem__((slice(i // 8 * H, i // 8 * H + H), slice(i % 8 * W, i % 8 * W + W)), np.dstack([F[i] * 255 + .5, A * 255 + .5]).astype(np.uint8)) for i in range(N)]
    p = Q.ROOT / 'site/orgs/autonomy/img' / f'fire-{shape}.webp'; Image.fromarray(sheet, 'RGBA').save(p, quality=76, method=6); Image.fromarray(sheet[..., :3]).save(Q.D / f'活火_{shape}.png'); print(p.name, sheet.shape[1::-1], p.stat().st_size // 1024, 'KB', '第一格和静止那张平均差', round(float((diff * al).sum() / al.sum()), 4), '最大', round(float((diff * al).max()), 3))
    out[shape] = dict(box=[fx - 84, crop[1] + 2, fx + 84, floor + 6], cell=[W, H])
g = (heat - heat.min()) / (heat.max() - heat.min()); (Q.ROOT / 'site/orgs/autonomy/fire.js').write_text('// 炉火一圈多少格、每格火有多旺（0～1）、每张大图里一格多大、贴在设计稿的哪里。由 art/orgs/autonomy/fire_web.py 写出来，不手改\n' + f'export const FIRE = {json.dumps(dict(fps=FPS, across=8, still=STILL[0], heat=[round(float(v), 2) for v in g], **out), ensure_ascii=False)}\n')
