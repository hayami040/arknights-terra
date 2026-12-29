"""铺子与档案舱材质（路线 1：深夜金属卷帘 + 暗夜玻璃幕墙与室外霓虹虚化反光）：
- shop-door.webp：深枪灰金属波纹防盗卷帘（高光金属棱 + 暗缝 + 边缘微弱街灯反光）
- shop-wall.webp：深墨蓝建筑玻璃与暗钢内壁（叠入新渲染 street-wide.webp 的离线大半径虚化霓虹光斑，零实时 backdrop-filter 开销）
- shop-board.webp：深邃曜石雾面玻璃档案底板（高对比、极轻斜向玻璃光泽，替代旧绿黑板）
- shop-counter.webp：深灰拉丝金属窗台与底座
用法：art/r.sh art/orgs/lungmen/shop.py      产物 site/orgs/lungmen/img/shop-*.webp"""
import pathlib
import cv2, numpy as np
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parents[3] / 'site/orgs/lungmen/img'
rng = np.random.default_rng(19)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

def nz(h, w, sy, sx, wrap=False):
    a = rng.normal(size=(h * (3 if wrap else 1), w)).astype(np.float32)
    if wrap:
        a = np.concatenate([a[:h]] * 3)
    a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx, sigmaY=sy)
    a = a[h:2 * h] if wrap else a
    return (a - a.mean()) / (a.std() + 1e-6)

def save(name, a, q=88):
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f'shop-{name}.webp', quality=q, method=6)
    print(name, a.shape)

# 1. 深枪灰金属防盗卷帘（1800×480，10 片金属波纹横栅，可垂直无缝拼接）
h, w, n = 480, 1800, 10
y = (np.arange(h) % (h / n)) / (h / n)
prof = np.interp(y, [0, .04, .09, .18, .48, .82, .91, .95, 1.0], [.22, .52, 1.22, .96, .84, .68, .46, .20, .14])[:, None]
X = np.linspace(-1, 1, w)[None]
plank = np.repeat(rng.normal(0, .022, n), h // n)[:, None]
# 水平拉丝金属纹 + 竖向雨水微渍 + 两侧暗角
brush_h = nz(h, w, .7, 28, True) * .026
grime = np.clip(nz(h, w, 55, 6, True) - .85, 0, 2) * .045 + np.abs(X) ** 4 * .14
v = np.clip(prof * (1 + plank) + brush_h - grime, 0, 1.6)
door = v[..., None] * hx('#2b3348') + np.clip(v - .95, 0, .65)[..., None] * hx('#7e92ba') * .75
# 两侧边缘吃一点室外红/青霓虹侧光
left_glow = np.exp(-((X + 1.0) / .28) ** 2)[..., None] * hx('#2d7fff') * .09 * np.clip(prof, .3, 1.2)[..., None]
right_glow = np.exp(-((X - 1.0) / .28) ** 2)[..., None] * hx('#ff5844') * .07 * np.clip(prof, .3, 1.2)[..., None]
save('door', door + left_glow + right_glow, 88)

# 2. 深夜建筑玻璃与暗钢墙面（1800×900）：离线叠入新夜街的大半径虚化光斑（18% 权重），保持 60fps 零模糊开销
h, w = 900, 1800
Y, X = np.mgrid[:h, :w].astype(np.float32)
u, t = X / w, Y / h
base_wall = hx('#090d1a') * (1 - t[..., None]) + hx('#0d1222') * t[..., None]
# 顶部冷白架构灯槽柔光
top_wash = np.exp(-t / .30) * (1 - .45 * np.abs(u - .5) ** 1.6 * 2)
wall = base_wall + top_wash[..., None] * hx('#425a8c') * .16
# 离线叠加夜街虚化霓虹光斑（优先取刚渲好的 street-wide.webp）
street_path = OUT / 'street-wide.webp'
if street_path.exists():
    st = np.asarray(Image.open(street_path).convert('RGB'), np.float32) / 255.0
    st = cv2.resize(st, (w, h), interpolation=cv2.INTER_AREA)
    bokeh = cv2.GaussianBlur(st, (0, 0), sigmaX=34, sigmaY=34)
    # 提亮霓虹高光色斑，压低暗底，让玻璃边缘隐约透出城市散景
    bokeh = np.clip((bokeh - .04) * 1.45, 0, 1)
    edge_mask = .35 + .65 * np.clip(np.hypot((u - .5) * 1.6, (t - .5) * 1.1), 0, 1)
    wall = wall + bokeh * edge_mask[..., None] * .24
# 极细竖向建筑幕墙金属分隔线 + 微妙玻璃雨痕
seam_x = np.exp(-((u - .24) / .0012) ** 2) + np.exp(-((u - .985) / .0012) ** 2)
rain = np.clip(nz(h, w, 42, 1.1) - 1.45, 0, 2) * .018
fine = nz(h, w, 1.2, 1.2) * .004
wall = wall * (1 - .35 * seam_x[..., None]) + rain[..., None] * hx('#88a8dc') + fine[..., None]
save('wall', wall, 86)

# 3. 曜石雾面玻璃档案底板（1800×1000）：高对比净面，极轻斜向玻璃光泽，彻底替换旧绿黑板
h, w = 1000, 1800
Y, X = np.mgrid[:h, :w].astype(np.float32)
u, t = X / w, Y / h
board = hx('#0c1020') * (1 - t[..., None] * .25) + hx('#090c18') * (t[..., None] * .25)
# 极柔斜向玻璃反光带（不干扰文字阅读，幅度 < 0.03）
diag = np.exp(-((u * .75 + t * .45 - .52) / .24) ** 2) * .028 + np.exp(-((u * .75 + t * .45 - .85) / .10) ** 2) * .016
# 四周极轻磨砂玻璃边晕
edge = np.clip(1 - np.minimum(np.minimum(u, 1 - u) * w / h, np.minimum(t, 1 - t)) / .08, 0, 1)
board = board + diag[..., None] * hx('#7da4e8') + edge[..., None] * hx('#243356') * .16 + nz(h, w, 1.0, 1.0)[..., None] * .0035
save('board', board, 86)

# 4. 深灰拉丝金属窗台与底座（1800×200）
h, w = 200, 1800
Y, X = np.mgrid[:h, :w].astype(np.float32)
u, t = X / w, Y / h
brushed = nz(h, w, 1.0, 22) * .020 + nz(h, w, 35, 2.5) * .014
# 顶部一条清晰冷金属倒角棱（t < 0.14）
top_mask = np.clip((.14 - t) / .015, 0, 1)[..., None]
top_metal = (hx('#3a4560') + brushed[..., None] * .5) * (1.05 - .25 * np.abs(u - .5) * 2)[..., None]
body_metal = (hx('#111626') * (1.10 - .45 * t)[..., None] + brushed[..., None] * .3)
# 窗台下沿微妙投影过渡
body_metal *= (1 - .42 * np.exp(-np.clip(t - .15, 0, 1) / .055))[..., None]
# 窗台两侧承接一点室外蓝/暖微弱反光
edge_tint = np.exp(-(u / .22) ** 2)[..., None] * hx('#3c7cff') * .055 + np.exp(-((1 - u) / .22) ** 2)[..., None] * hx('#ff7e42') * .045
counter = top_metal * top_mask + body_metal * (1 - top_mask) + edge_tint
save('counter', counter, 88)
