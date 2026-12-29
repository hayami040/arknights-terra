"""把 street.py 渲的几遍合成网页图（档位 2：鹰角剧情背景级——真光影反射 + 暗部概括）：
- 路面、积水洼与发光体/玻璃高光几乎不抹笔触（权重 0.00–0.05），保留清晰水洼边界、细沥青颗粒与锐利霓虹倒影；
- 暗部墙面以 0.30 权重做轻 Kuwahara 概括（r=1.2px），收净杂点让 20 枚头像与人名清晰跳出；
- 取消对高光的全局压暗，改用双半径光学霓虹辉光（阈值 0.36）并降低 gov 路心泛白。
用法：art/r.sh art/orgs/lungmen/street_paint.py wide|tall [--raw]
产物：site/orgs/lungmen/img/street-<…>.webp、glow-<…>-<块>.webp；看图用 out/orgs/lungmen/look_<…>.png"""
import json, pathlib, sys
import cv2, numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[3]
which = sys.argv[1]; raw = '--raw' in sys.argv
IN, OUT = ROOT / 'out/orgs/lungmen', ROOT / 'site/orgs/lungmen/img'
L = json.loads((pathlib.Path(__file__).parent / 'layout.json').read_text())[which]
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

D = np.load(IN / f'street_{which}_base.npz')
a = np.maximum(D['rgb'].astype(np.float32), 0)
z = np.minimum(D['depth'], 500.)
pos_z = D['pos_z'].astype(np.float32) if 'pos_z' in D else np.full_like(z, 5.0)
h, w = z.shape; k = w / L['size'][0]
Y, X = np.mgrid[:h, :w].astype(np.float32); X, Y = (X + .5) / k, (Y + .5) / k; VX, VY = L['vp']

G = lambda q, s: cv2.GaussianBlur(q.astype(np.float32), (0, 0), max(s * k, .3))
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-8) ** (1 / 2.4) - .055).astype(np.float32)
screen = lambda p, q: 1 - (1 - np.clip(p, 0, 1)) * (1 - np.clip(q, 0, 1))
lum = lambda q: q @ np.array([.2126, .7152, .0722], np.float32)
# Filmic 柔和滚降，保住霓虹峰值饱和度不发灰
tone = lambda x, e: srgb(x * e * (1 + x * e / 18) / (1 + x * e))

def brush(q, r):
    """Kuwahara 轻笔触：仅用于暗部墙面概括"""
    r = max(1, round(r * k)); n = r + 1; g = lum(q); m, s = [], []
    for ay in (0, r):
        for ax in (0, r):
            m.append(cv2.boxFilter(q, -1, (n, n), anchor=(ax, ay)))
            e = cv2.boxFilter(g, -1, (n, n), anchor=(ax, ay))
            s.append(cv2.boxFilter(g * g, -1, (n, n), anchor=(ax, ay)) - e * e)
    i = np.argmin(np.stack(s), 0)
    return np.take_along_axis(np.stack(m), i[None, ..., None], 0)[0]

sky = z > 420
b = tone(a, 1.45)

# 双半径光学霓虹辉光（阈值 0.36，保住红/橙/蓝/青高饱和光晕）
hi_tight = np.clip(b - .36, 0, 1)
hi_wide = np.clip(b - .32, 0, 1)
b = screen(b, G(hi_tight, 3.0) * .45 + G(hi_wide, 16.0) * .35)

# 远景城市大气雾（烘托雨夜摩天楼纵深与灯海潮湿空气，参考 lmstreet_1 / rooftop_2）
far = 1 - np.exp(-np.clip(z - 22, 0, 500) / 135)
far = np.where(sky, 1, far)
up = np.clip((VY - Y) / L['size'][1], -.2, 1)
corridor = np.exp(-((X - VX) / 380) ** 2 - ((Y - VY) / 210) ** 2)
haze = hx('#0b1124') * (1 - corridor[..., None]) + hx('#262244') * corridor[..., None]
b = b * (1 - far * .48)[..., None] + haze * (far * .48)[..., None]

# 夜空渐变：地平线透出都市薄雾冷灰蓝，高空沉入深夜
sky_col = hx('#141c38') * (1 - np.clip(up * 1.4, 0, 1))[..., None] + hx('#060916') * np.clip(up * 1.4, 0, 1)[..., None] + hx('#242246') * corridor[..., None] * .45
b = np.where(sky[..., None], sky_col, b)

# 档位 2 核心调色：只压暗中暗部（L* < 28）以托起 20 枚头像，不压死霓虹与高光峰值！
g = lum(b)
dark_mask = np.clip((.34 - g) / .24, 0, 1)[..., None]          # 越暗越接近 1，高亮区为 0
b = b * (1.0 - .26 * dark_mask) + hx('#090c1a') * (.06 * dark_mask)
# 微提彩色饱和度，让红/橙/电蓝/青霓虹在深夜中鲜明立住
g2 = lum(b)[..., None]
b = np.clip(g2 + (b - g2) * 1.24, 0, 1)
# 轻度边缘暗角（比旧版 42% 温和，保留两侧骑楼与橱窗质感）
edge = np.clip(np.hypot((X - VX) / (L['size'][0] * .68), (Y - VY) / (L['size'][1] * .74)) - .50, 0, 1)
b *= (1 - .26 * edge * (1 - np.clip(g * 2.2, 0, 1)))[..., None]

# 档位 2 分区笔触：路面（pos_z < 0.35）与高亮区（lum > 0.22）几乎零抹平，仅暗部楼墙给 0.30 轻概括
if not raw:
    br = brush(b, 1.2)
    is_road = (pos_z < .35) & (~sky)
    wall_dark = np.clip((.24 - lum(b)) / .14, 0, 1)
    w_brush = np.where(is_road, 0.04, 0.30 * wall_dark)[..., None]
    b = b * (1 - w_brush) + br * w_brush

grain = np.random.default_rng(3).normal(0, .0045, (h, w, 1)).astype(np.float32)
b = np.clip(b + grain, 0, 1)

save = lambda q, n, qual: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / n, quality=qual, method=6)
save(b, f'street-{which}.webp', 88)
look = b.copy()
avg_l = float((116 * np.cbrt(np.maximum(lum(np.where(b <= .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4)), .0089)) - 16).mean())
print('底图平均明度', round(avg_l, 2))

# 四块组织牌照在街面与水洼上的动态溢光（gov 大幅降温减白，lgd/pl/lee 彩色水洼反射更利落）
POWER = dict(gov=.28, lgd=1.15, pl=1.25, lee=1.25)
BOX = {}
for n, e in POWER.items():
    f = IN / f'street_{which}_{n}.npz'
    if not f.exists():
        print('还没有', n); continue
    q = tone(np.maximum(np.load(f)['rgb'].astype(np.float32), 0) * (1 - far * .32)[..., None], e)
    q = screen(q, G(q, 5.5) * .32)
    q = np.clip(q - .035, 0, 1) * 1.06
    # 溢光在路面上保留清晰水洼倒影，仅对非路面暗溢光做极轻柔化
    if not raw:
        qb = brush(q, 1.1)
        is_road = (pos_z < .35) & (~sky)
        wq = np.where(is_road, 0.03, 0.22)[..., None]
        q = q * (1 - wq) + qb * wq
    al = q.max(-1); al = np.clip(al * 1.08, 0, 1)
    ys, xs = np.where(cv2.blur(al, (15, 15)) > .012)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    c = np.clip(q / np.maximum(al, .02)[..., None], 0, 1)
    im = np.dstack([c, al])[y0:y1, x0:x1]
    Image.fromarray((im * 255 + .5).astype(np.uint8)).save(OUT / f'glow-{which}-{n}.webp', quality=84, alpha_quality=90, method=6)
    BOX[n] = [round(float(v) / k, 2) for v in (x0, y0, x1 - x0, y1 - y0)]
    look = look * (1 - al[..., None]) + c * al[..., None]

J = ROOT / 'site/orgs/lungmen/glows.js'
A = json.loads(J.read_text().split('GLOWS = ')[1]) if J.exists() else {}
A[which] = BOX
J.write_text('// 每块牌照在街上的光，在底图上占哪一块 [左, 上, 宽, 高]。art/orgs/lungmen/street_paint.py 写的\nexport const GLOWS = ' + json.dumps(A) + '\n')
Image.fromarray((np.clip(look, 0, 1) * 255 + .5).astype(np.uint8)).save(IN / f'look_{which}.png')
print('看', IN / f'look_{which}.png')
