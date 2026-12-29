"""中控室上色：只调明暗和冷暖，不仿笔触（2026-12-29 起，仿笔触会让金属和水像油画加塑料）。
用法：SITE_COPY=… art/r.sh art/orgs/milliarium/room_finish.py [high tall low]      出 <网页>/orgs/milliarium/img/room-<镜头>.webp、room-<镜头>-wet.webp，并把四边离盘心多远写进 rooms.json"""
import json, os, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(os.environ.get('SITE_COPY', ROOT / 'site')) / 'orgs/milliarium/img'
IN = ROOT / 'out/orgs/milliarium'
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
GROUND = hexc('#0b151a')
# 每个镜头：曝光、暗部再压多少、饱和
LOOK = {'high': (1.9, 1.10, 1.12), 'tall': (1.9, 1.10, 1.12), 'low': (1.25, 1.12, 1.10)}


def film(x):
    """线性光转屏幕：亮处慢慢收住，暗处留得住"""
    x = np.maximum(x, 0)
    y = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14)
    return np.where(y <= .0031308, y * 12.92, 1.055 * np.clip(y, 1e-6, 1) ** (1 / 2.4) - .055)


known = json.loads((OUT / 'rooms.json').read_text()) if (OUT / 'rooms.json').exists() else {}
for shot in sys.argv[1:] or ['high', 'tall', 'low']:
    a = np.load(IN / f'{shot}.npy').astype(np.float32)
    gain, power, rich = LOOK[shot]
    h, w = a.shape[:2]
    bright = np.maximum(a - 1.2, 0)                                       # 灯自己晕开一圈
    halo = sum(cv2.GaussianBlur(np.minimum(bright, 6), (0, 0), w * s) * k for s, k in ((.002, .10), (.010, .05)))
    x = film((a + halo) * gain * .6) ** power
    grey = (x * np.array([.3, .59, .11], np.float32)).sum(-1, keepdims=True)
    x = grey + (x - grey) * rich
    dark = np.clip(1 - grey / .30, 0, 1) ** 1.6                           # 暗部偏青，亮部偏金
    x = x * (1 - dark * np.array([.14, .05, .0], np.float32)) + dark * np.array([.0, .006, .012], np.float32)
    lit = np.clip((grey - .35) / .5, 0, 1)
    x = x * (1 + lit * (np.array([1.05, 1.0, .90], np.float32) - 1))
    out = (np.clip(x, 0, 1) * 255 + np.random.default_rng(2).uniform(0, 1, (h, w, 1))).clip(0, 255).astype(np.uint8)
    file, wet = f'room-{shot}.webp', f'room-{shot}-wet.webp'
    Image.fromarray(out).save(OUT / file, quality=88, method=5)
    Image.open(IN / f'{shot}_wet.png').convert('L').save(OUT / wet, quality=80, method=5)
    known[shot] = dict(file=file, mask=wet, **{k: v for k, v in json.loads((IN / f'{shot}.json').read_text()).items() if k != 'size'})
    print(shot, w, h, (OUT / file).stat().st_size // 1024, 'KB')
(OUT / 'rooms.json').write_text(json.dumps(known))
