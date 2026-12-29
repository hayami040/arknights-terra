"""大厅渲出来的线性数据调成画面。用法：art/r.sh art/orgs/sui/grade.py <名字，如 hall_wide_lit_bare> [出图]   只看：底稿那一块的 jpg"""
import sys, pathlib, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
R = pathlib.Path(__file__).resolve().parents[3]; OUT = R / 'out/orgs/sui'
BOX = {'wide': (-260, 1700, -520, 900), 'tall': (-180, 1000, -420, 1180)}; BASE = {'wide': (1440, 900), 'tall': (820, 1180)}
TIMBER = 5                                                                                  # 木作的编号，见 timber.py
def tone(rgb, index, lit, shape, k, top, exposure=None):
    """线性数据调成画面。top 是这块图最上一行在底稿里的高度，k 是一个底稿单位几个像素"""
    c = np.clip(rgb * (exposure or (1.5 if lit else 3.6)), 0, 8); wood = G((index == TIMBER).astype(np.float32), .5 * k / 2)[..., None]
    glow = np.stack([G(c[..., i], 26 * k) for i in range(3)], -1); c = np.maximum(c * 1.045 - glow * .06 * (1 - wood), 0) + glow * .035                                   # 厅里有一点灰，亮处往外漫
    l = c @ np.array([.2126, .7152, .0722]); t = l * (1 + l / 5.5) / (1 + l * 1.12); c = c * (t / np.maximum(l, 1e-6))[..., None]; c = np.clip(c, 0, 1); c = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); g = c.mean(-1, keepdims=True); c = g + (c - g) * (.92 - .42 * np.clip((g - .55) / .35, 0, 1))
    c = np.where(c < .5, c * (.80 + .4 * c + wood * .10 * (1 - 2 * c)), c)                    # 亮处别发黄；暗处沉一点，墨才黑，木头少沉一点，纹路才留得住
    y = np.arange(c.shape[0]) / k + top; f = np.clip((y - (520 if shape == 'wide' else 690)) / (230 if shape == 'wide' else 260), 0, 1); f = f * f * (3 - 2 * f); c = c * (1 - (.66 - .26 * wood[..., 0]) * f[:, None])[..., None]                     # 近处的地面沉下去，人站在暗里，字才读得清
    return np.clip(c, 0, 1).astype(np.float32)
def graded(name, exposure=None):
    d = np.load(OUT / f'{name}.npz'); shape = name.split('_')[1]; k = d['rgb'].shape[1] / (BOX[shape][1] - BOX[shape][0])
    return tone(d['rgb'], d['index'], '_lit' in name, shape, k, BOX[shape][2], exposure), d['index'], shape, k
if __name__ == '__main__':
    c, i, shape, k = graded(sys.argv[1]); b = BOX[shape]; w, h = BASE[shape]; x, y = round(-b[0] * k), round(-b[2] * k); im = Image.fromarray((c * 255).astype(np.uint8)); im.crop((x, y, x + round(w * k), y + round(h * k))).resize((w, h), 3).save(sys.argv[2], quality=92); im.save(str(sys.argv[2]).replace('.jpg', '_全.jpg'), quality=88)
