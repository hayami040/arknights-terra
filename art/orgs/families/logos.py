"""把官方的徽记描成矢量：放大、取轮廓、拟合成曲线，写成 site/orgs/families/logos.js、badge.svg，再和原图叠着量差多少。
用法（项目文件夹里）：uv run --no-project --python 3.12 --with pillow --with numpy --with potracer --with opencv-python-headless python -I art/orgs/families/logos.py
产物里 texas 是复原的，不是描的，写在 TEXAS 里。对照图：docs/次级势力/沃尔西尼的家族/检查/标志_对照.jpg"""
import json
import pathlib
import cv2
import numpy as np
import potrace
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
FROM = ROOT / 'references/orgs/families'
UP = 4
SOURCES = {'bellone': '贝洛内家族周边', 'saluzzo': '萨卢佐家族周边', 'rossetti': '罗塞蒂家族周边', 'court': '法院外围', 'city': '新城区市政厅外围', 'theatre': '剧院外围', 'tv': '电视塔外围'}
TEXAS = json.loads((ROOT / 'art/orgs/families/logo/texas.json').read_text())
font = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 20)


def alpha_of(name):
    a = np.array(Image.open(FROM / f'叙拉古人_地图_{name}.png').convert('RGBA'))[..., 3].astype(np.float32) / 255
    return np.pad(a, 3)


def trace(a):
    big = cv2.resize(a, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), UP * .22)
    curves = potrace.Bitmap(big <= .5).trace(turdsize=UP * UP // 2, alphamax=1.0, opttolerance=.7)
    p = lambda q: f'{q.x / UP:.2f} {q.y / UP:.2f}'  # noqa: E731
    d = ''
    for curve in curves:
        d += 'M' + p(curve.start_point)
        for s in curve.segments:
            d += f'L{p(s.c)}L{p(s.end_point)}' if s.is_corner else f'C{p(s.c1)} {p(s.c2)} {p(s.end_point)}'
        d += 'Z'
    return d, big


def fill(d, shape, k):
    """把 path 画回去：只有 M L C Z 四样"""
    import re
    out = np.zeros((round(shape[0] * k), round(shape[1] * k)), np.uint8)
    loops, at = [], None
    for op, rest in re.findall(r'([MLCZ])([^MLCZ]*)', d):
        v = np.array([float(n) for n in rest.split()]).reshape(-1, 2) if rest.strip() else None
        if op == 'M':
            loops.append([v[0]]); at = v[0]
        elif op == 'L':
            loops[-1].append(v[0]); at = v[0]
        elif op == 'C':
            t = np.linspace(0, 1, 12)[1:, None]
            loops[-1] += list((1 - t) ** 3 * at + 3 * t * (1 - t) ** 2 * v[0] + 3 * t * t * (1 - t) * v[1] + t ** 3 * v[2]); at = v[2]
    cv2.fillPoly(out, [np.round(np.array(q) * k * 16).astype(np.int32) for q in loops], 255, cv2.LINE_AA, 4)
    return out.astype(np.float32) / 255


logos, sheet = {}, []
for key, name in SOURCES.items():
    a = alpha_of(name)
    d, big = trace(a)
    logos[key] = {'viewBox': [0, 0, a.shape[1], a.shape[0]], 'd': d}
    drawn = fill(d, a.shape, UP)
    edge = lambda m: cv2.morphologyEx((m > .5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))  # noqa: E731
    raw = cv2.resize(a, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    off = cv2.distanceTransform(1 - edge(raw), cv2.DIST_L2, 5)[edge(drawn) > 0] / UP
    print(key, a.shape, 'path', len(d), '边缘差：中位 %.2f 九成九 %.2f 最大 %.2f 原图像素' % (np.median(off), np.percentile(off, 99), off.max()))
    k = 300 / max(a.shape)
    size = (round(a.shape[1] * k), round(a.shape[0] * k))
    one, two = cv2.resize(raw, size, interpolation=cv2.INTER_AREA), cv2.resize(drawn, size, interpolation=cv2.INTER_AREA)
    tile = Image.new('RGB', (960, 340), (58, 62, 70))
    for i, m in enumerate((np.dstack([one] * 3), np.dstack([two] * 3), np.dstack([one, two, two]))):
        tile.paste(Image.fromarray((np.clip(m, 0, 1) * 230 + (1 - np.clip(m, 0, 1)) * 40).astype(np.uint8)), (10 + i * 320, 34))
    ImageDraw.Draw(tile).text((10, 6), f'{name}：原图、描的、叠在一起（红青边是差）  最大差 {off.max():.2f} 像素', font=font, fill='white')
    sheet.append(tile)
logos['texas'] = TEXAS
src = Image.open(FROM / '道具_带框_德克萨斯的信物.png').convert('RGB').resize((300, 300), 3)
tile = Image.new('RGB', (960, 340), (58, 62, 70))
tile.paste(src, (10, 34))
m = np.zeros((300, 300), np.float32)
w, h = TEXAS['viewBox'][2:]
m[:] = cv2.resize(fill(TEXAS['d'], (h, w), 6), (300, 300), interpolation=cv2.INTER_AREA)
tile.paste(Image.fromarray((np.dstack([m] * 3) * np.array([232, 201, 140]) + (1 - m)[..., None] * 40).astype(np.uint8)), (330, 34))
ImageDraw.Draw(tile).text((10, 6), '德克萨斯家族的标牌：官方信物（斜拍、左下被挡）、复原', font=font, fill='white')
sheet.append(tile)
out = Image.new('RGB', (1920, 340 * 4), (58, 62, 70))
for i, t in enumerate(sheet):
    out.paste(t, (i % 2 * 960, i // 2 * 340))
out.save(ROOT / 'docs/次级势力/沃尔西尼的家族/检查/标志_对照.jpg', quality=92)
(ROOT / 'site/orgs/families/logos.js').write_text('// 官方徽记描成的矢量，由 art/orgs/families/logos.py 写，不手改。texas 是照官方信物复原的\nexport const LOGOS = ' + json.dumps(logos, ensure_ascii=False).replace('}, "', '},\n  "') + '\n')
q = logos['city']
(ROOT / 'site/orgs/families/badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {q["viewBox"][2]} {q["viewBox"][3]}"><path fill="#f2e6d6" fill-rule="evenodd" d="{q["d"]}"/></svg>\n')
