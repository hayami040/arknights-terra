"""八家的灯一块块叠上去，和一次渲出来的比：art/r.sh same_lights.py 界面文件夹 [出一张并排图.jpg]
比两样：网页那样叠的（亮六家、立牌子）对定稿的 look_night.png；白天加牌子对定稿的 look_day.png。只比定稿那一框"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[4]; O = ROOT / 'out/orgs/nuova/town'; D = pathlib.Path(sys.argv[1]); P = json.loads((O / 'web/places.json').read_text())['wide']; L, H = P['size']
img = lambda n: np.asarray(Image.open(D / f'img/{n}.webp').convert('RGBA')).astype(np.float32) / 255
def put(a, b, x, y): h, w = b.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(L, x + w), min(H, y + h); q = b[y0 - y:y1 - y, x0 - x:x1 - x]; a[y0:y1, x0:x1, :3] = a[y0:y1, x0:x1, :3] * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]
def signs(a, t): s = img(f'signs-wide-{t}'); q = P['signs']; w, h = q['cell']; [put(a, s[i // q['columns'] * h:][:h, i % q['columns'] * w:][:, :w], round(P['seats'][n][0] * L - w / 2), round(P['seats'][n][1] * H - q['top'])) for i, n in enumerate(q['order'])]
day, night = img('push-3-3200'), img('night-wide'); signs(day, 'day')
for k in 'court city truck wine band venice'.split(): x, y, _, _ = P['lights'][k]; put(night, img(f'lit-wide-{k}'), round(x * L), round(y * H))
signs(night, 'night'); out = []
for n, a, b in (('白天', day, 'look_day.png'), ('天黑亮六家', night, 'look_night.png')):
    b = cv2.imread(str(O / b))[..., ::-1].astype(np.float32) / 255; h, w = b.shape[:2]; x, y = (L - w) // 2, (H - h) // 2; a = a[y:y + h, x:x + w, :3]; d = np.abs(a - b).max(-1) * 255; print(f'{n}：平均差 {d.mean():.2f}，95% 以内 {np.percentile(d, 95):.0f}，99% 以内 {np.percentile(d, 99):.0f}（满分 255），差超过 24 的地方占 {(d > 24).mean():.2%}'); out.append(np.hstack([a, b, np.repeat(np.clip(d / 64, 0, 1)[..., None], 3, 2)]))
if len(sys.argv) > 2: q = np.vstack(out); Image.fromarray((q * 255).astype(np.uint8)).resize((2400, round(2400 * q.shape[0] / q.shape[1])), Image.LANCZOS).save(sys.argv[2], quality=90)
