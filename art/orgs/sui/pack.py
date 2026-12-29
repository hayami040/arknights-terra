"""大厅切成网页用的图：每种窗口（横、竖）亮、暗各一整张，加十二幅单独的亮图（连它在地上的倒影），选人时一幅幅亮。
用法：art/r.sh art/orgs/sui/pack.py [横|竖]        读 out/orgs/sui/hall_*.npz，写 site/orgs/sui/img/、hall.json（每张图在底稿里的位置）"""
import json, pathlib, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from grade import graded, BOX
R = pathlib.Path(__file__).resolve().parents[3]; IMG = R / 'site/orgs/sui/img'; IMG.mkdir(exist_ok=True); PLAN = json.load(open(pathlib.Path(__file__).with_name('plan.json'))); FILE = R / 'site/orgs/sui/hall.json'; info = json.load(open(FILE)) if FILE.exists() else {}
def save(a, name, q): Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(IMG / name, quality=q, method=6); return (IMG / name).stat().st_size
for shape in [{'横': 'wide', '竖': 'tall'}[a] for a in sys.argv[1:]] or ['wide', 'tall']:
    lit, index, _, k = graded(f'hall_{shape}_lit'); dim, _, _, k2 = graded(f'hall_{shape}_dim'); assert k == k2, '亮、暗两张不一样大'; b = BOX[shape]; H, W = index.shape; total = save(lit, f'hall-{shape}-lit.webp', 86) + save(dim, f'hall-{shape}-dim.webp', 82); parts = {}
    X, Y = np.arange(W) / k + b[0], np.arange(H) / k + b[2]; floor = (index == 0)
    for i, c in enumerate(PLAN[shape]['cloths']):
        m = (index == 10 + i).astype(np.float32); half = c['w'] / 2; side = 1 / (1 + np.exp((np.abs(X - c['x']) - half * .94) / (half * .07))); down = np.clip((Y - c['y'] + 1) / 6, 0, 1) * np.exp(-np.clip(Y - c['y'], 0, None) / (105 / c['z'])); m = np.clip(G(m, .45 * k / 2), 0, 1); a = np.maximum(m, side[None] * down[:, None] * floor * (Y[:, None] > c['y']))
        rows, cols = np.where(a.max(1) > .01)[0], np.where(a.max(0) > .01)[0]; y0, y1, x0, x1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1; total += save(np.concatenate([lit, a[..., None]], -1)[y0:y1, x0:x1], f'{shape}-{i}.webp', 86); parts[c['name']] = [round(float(v), 2) for v in (x0 / k + b[0], y0 / k + b[2], (x1 - x0) / k, (y1 - y0) / k)]
    info[shape] = dict(box=[b[0], b[2], b[1] - b[0], b[3] - b[2]], parts=parts); print(shape, W, H, '共', total // 1024, 'KB')
FILE.write_text(json.dumps(info, ensure_ascii=False))
