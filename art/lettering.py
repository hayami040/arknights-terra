"""字：势力大标题、地名、人名。两种画法共用，摆哪、多大写在 layout.json 的 "title" 和 "labels" 里。"""
import json, os, pathlib, re, subprocess, tempfile, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; FONTS = pathlib.Path(os.environ.get('TERRA_FONTS', HERE.parent / 'references/fonts'))


def hexc(c): return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def raster(svg, px):
    """SVG 标题 → 高 px 的灰度图。用 qlmanage 以外的办法：无界面 Chrome 太慢，这里直接解析路径（只有直线和贝塞尔）"""
    s = pathlib.Path(svg).read_text(); k = px / 1000; ss = 3; im = np.zeros((px * ss, px * ss), np.uint8)
    for tag in re.findall(r'<path[^>]*?>', s):
        d = re.search(r'\sd="([^"]+)"', tag).group(1); polys = path(d); pts = [np.round(np.array(p) * k * ss * 16).astype(np.int32) for p in polys if len(p) > 2]; m = np.zeros_like(im); cv2.fillPoly(m, pts, 255, lineType=cv2.LINE_AA, shift=4); im = np.maximum(im, m)
    for tag in re.findall(r'<polygon[^>]*?>', s):
        v = [float(x) for x in re.findall(r'-?[\d.]+', re.search(r'points="([^"]+)"', tag).group(1))]; m = np.zeros_like(im); cv2.fillPoly(m, [np.round(np.array(v).reshape(-1, 2) * k * ss * 16).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=4); im = np.maximum(im, m)
    return cv2.resize(im, (px, px), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def path(d):
    tok = re.findall(r'[MmLlHhVvCcQqSsZz]|-?\d*\.?\d+(?:e-?\d+)?', d); i = 0; out = []; cur = []; x = y = sx = sy = 0.0; c = 'M'; last = None

    def num(n):
        nonlocal i
        v = [float(t) for t in tok[i:i + n]]; i += n; return v
    while i < len(tok):
        if re.match(r'[A-Za-z]', tok[i]): c = tok[i]; i += 1
        r = c.islower(); C = c.upper(); ox, oy = (x, y) if r else (0, 0)
        if C == 'Z':
            if cur: out.append(cur)
            cur = []; x, y = sx, sy; continue
        if C == 'M':
            if cur: out.append(cur)
            a, b = num(2); x, y = ox + a, oy + b; sx, sy = x, y; cur = [(x, y)]; c = 'l' if r else 'L'
        elif C == 'L': a, b = num(2); x, y = ox + a, oy + b; cur.append((x, y))
        elif C == 'H': a, = num(1); x = ox + a; cur.append((x, y))
        elif C == 'V': b, = num(1); y = oy + b; cur.append((x, y))
        elif C in 'CS':
            v = num(6 if C == 'C' else 4); v = [q + (ox, oy)[j % 2] for j, q in enumerate(v)]
            if C == 'S': v = [2 * x - last[0] if last else x, 2 * y - last[1] if last else y] + v
            for t in np.linspace(0, 1, 25)[1:]: cur.append(tuple((1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3 for p0, p1, p2, p3 in ((x, v[0], v[2], v[4]), (y, v[1], v[3], v[5]))))
            last = (v[2], v[3]); x, y = v[4], v[5]; continue
        elif C == 'Q':
            v = [q + (ox, oy)[j % 2] for j, q in enumerate(num(4))]
            for t in np.linspace(0, 1, 21)[1:]: cur.append(tuple((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2 for p0, p1, p2 in ((x, v[0], v[2]), (y, v[1], v[3]))))
            x, y = v[2], v[3]
        last = None
    if cur: out.append(cur)
    return out


def title(L, style, w, h):
    """返回整张大小的标题遮罩（0～1）。位置按画面比例写：x、y 是左上角，s 是字高占画面高的比例，可以超出画面"""
    t = L.get('title', {}).get(style)
    if not t: return None
    px = round(t['s'] * h); a = raster(HERE / 'title' / t['svg'], px); out = np.zeros((h, w), np.float32); x, y = round(t['x'] * w), round(t['y'] * h); l, tt, r, b = max(0, x), max(0, y), min(w, x + px), min(h, y + px)
    out[tt:b, l:r] = a[tt - y:b - y, l - x:r - x]; return out


def font(size, wght=900, name='NotoSerifSC.ttf'):
    f = ImageFont.truetype(str(FONTS / name), size)
    try: f.set_variation_by_axes([wght])
    except OSError: pass
    return f


def text(s, size, wght, track=.06, name='NotoSerifSC.ttf', vertical=False):
    """一行字的遮罩，字距按字号算。竖排时从上往下"""
    f = font(size, wght, name); step = round(size * (1 + track)); n = len(s); pad = size // 3; im = Image.new('L', (size + 2 * pad, step * n + 2 * pad) if vertical else (step * n + 2 * pad, size + 2 * pad), 0); d = ImageDraw.Draw(im)
    for i, c in enumerate(s): d.text((pad + size / 2, pad + step * i + size / 2) if vertical else (pad + step * i + size / 2, pad + size / 2), c, font=f, fill=255, anchor='mm')
    return np.asarray(im, np.float32) / 255, pad


def names(C, L, M, style):
    """人名和地名。labels 里每条：[字, 画面 x, 画面 y（比例）, 字高（占画面高）, 种类 person|place, 可选 v 竖排]"""
    h, w = C.shape[:2]; auto = []
    for n, p in L['people'].items():
        x, y, d = M.px(*p['at']); z = .0265 if p['h'] >= 60 else .0215; dx, dy = p.get('name', [0, 0]); auto.append([n, x / w - z * h * (len(n) * 1.1) / 2 / w + dx, y / h - z * .9 + dy, z, 'person'])
    for n, p in L['places'].items():
        if p.get('label'): auto.append([p['name'], *p['label'], .0195, 'place'])
    for q in auto + L.get('labels', []):
        s, x, y, z, kind = q[:5]; v = len(q) > 5 and q[5] == 'v'; a, pad = text(s, round(z * h), 900, .06 if kind == 'person' else -.02, vertical=v); a = a if kind == 'person' or v else cv2.resize(a, (round(a.shape[1] * .86), a.shape[0]), interpolation=cv2.INTER_AREA); ah, aw = a.shape; X, Y = round(x * w) - pad, round(y * h) - pad; l, t, r, b = max(0, X), max(0, Y), min(w, X + aw), min(h, Y + ah)
        if r <= l or b <= t: continue
        a = a[t - Y:b - Y, l - X:r - X]; R = C[t:b, l:r]; k = w / 1600
        if style == 'ink': r_ = int(2.6 * k); g = cv2.GaussianBlur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r_ + 1,) * 2)), (0, 0), .5 * k); R[:] = R + (hexc('#ebe9e3') - R) * g[..., None]; col = '#15161a'
        else: g = np.clip(cv2.GaussianBlur(a, (0, 0), 3.2 * k) * 1.5, 0, 1); R *= (1 - g * .62)[..., None]; col = '#fff8ea' if kind == 'person' else '#ffe7bd'
        R[:] = R + (hexc(col) - R) * a[..., None]
    return C
