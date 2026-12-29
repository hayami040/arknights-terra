"""档案表底淡印的楼：把 city.py 单独渲的那几处切成网点。亮的地方是浅黄的点，暗的地方是深黄的点，中间留空，透出表的黄。
用法：art/r.sh art/orgs/dossoles/whitecity/print.py        读 out/orgs/dossoles/whitecity/print_*.npz，写 site/orgs/dossoles/img/print-*.webp
官方排行榜（references/orgs/dossoles/Avg_20_I07.png）表里那只电话和羽毛就是这么印的：比底浅一档，带网点，不抢字。"""
import sys, pathlib, cv2, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(HERE)); import comp
NAMES = {'社区': 'slums', '艺术馆': 'gallery', '市长楼': 'mayor', '贸易部': 'trade', '老街': 'oldtown', '游轮': 'liner', '接应船': 'launch', '转播台': 'stand', '阳伞': 'parasol'}
PITCH = 9.0                                                                 # 网点多密，图上的像素；图按一半大用
for name, code in NAMES.items():
    D = np.load(ROOT / f'out/orgs/dossoles/whitecity/print_{name}.npz'); a = (D['idx'] >= 10).astype(np.float32); g = comp.to_srgb(np.clip(D['rgb'].astype(np.float32), 0, 1)) @ np.array([.30, .59, .11], np.float32); ys, xs = np.where(a > 0); y0, y1, x0, x1 = max(0, ys.min() - 6), min(a.shape[0], ys.max() + 7), max(0, xs.min() - 6), min(a.shape[1], xs.max() + 7)
    a, g = a[y0:y1, x0:x1], g[y0:y1, x0:x1]; a = cv2.GaussianBlur(a, (0, 0), .8); v = g[a > .9]; lo, hi = np.percentile(v, [4, 96]); g = np.clip((g - lo) / (hi - lo), 0, 1); h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = np.cos(np.pi / 4)
    u, t = (xx + yy) * r / PITCH, (yy - xx) * r / PITCH; dot = (np.cos(2 * np.pi * u) + np.cos(2 * np.pi * t)) / 4 + .5; soft = lambda e: np.clip(e / .16 + .5, 0, 1)
    light = soft(.18 + g * .95 - (1 - dot)) * a; dark = soft((1 - g) * .80 - .06 - dot) * a * (1 - light)
    col = np.zeros((h, w, 3), np.float32) + np.array([255, 243, 120], np.float32) / 255; col[dark > light] = np.array([238, 158, 0], np.float32) / 255; al = np.clip(light * .92 + dark * .50, 0, 1)
    im = Image.fromarray((np.concatenate([col, al[..., None]], -1) * 255 + .5).astype(np.uint8), 'RGBA'); f = ROOT / f'site/orgs/dossoles/img/print-{code}.webp'; im.save(f, quality=82, alpha_quality=80, method=6); print(name, im.size, f.stat().st_size // 1024, 'KB')
