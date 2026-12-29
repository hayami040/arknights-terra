"""标题四字、橙子切面、太阳谷机械工业的徽记：照官方图描成矢量，写 site/orgs/routezero/logos.js 和 badge.svg，再叠着原图比，出 检查/标志_对照.jpg。
用法：art/r.sh art/orgs/routezero/logos.py"""
import json, math, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[3]; UP = 8
banner = np.asarray(Image.open(ROOT / 'references/orgs/routezero/活动预告_夏活2026_12.jpg').convert('RGB')).astype(np.float32); book = np.asarray(Image.open(ROOT / 'references/near/dadi-xunlv/pages/6_037.jpg').convert('L')).astype(np.float32)


def share(im, ink, paper):
    """每个像素里墨占几成：在墨色和纸色之间投影"""
    ink, paper = (np.array(c, np.float32) for c in (ink, paper)); d = ink - paper; return np.clip((im - paper) @ d / (d @ d), 0, 1)


def outlines(cover, least):
    """放大以后取半墨半纸的边，返回一圈圈的点（原图像素）和是不是洞"""
    big = cv2.GaussianBlur(cv2.resize(cover, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC), (0, 0), UP * .38); found, tree = cv2.findContours((big > .5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    return [((c[:, 0, :].astype(float) + .5) / UP - 0, tree[0][i][3] >= 0) for i, c in enumerate(found) if cv2.contourArea(c) > least * UP * UP]


def curve(points, every=2.6, turn=38):
    """一圈点 → 贝塞尔：平滑以后每隔几个像素取一点，拐得急的地方留尖角"""
    p = points; n = len(p); w = max(2, int(UP * .8)); k = np.hanning(2 * w + 1); k /= k.sum(); s = np.stack([np.convolve(np.r_[p[-w:, i], p[:, i], p[:w, i]], k, 'valid') for i in (0, 1)], 1); step = max(6, round(n / max(8, round(np.linalg.norm(np.roll(s, -1, 0) - s, axis=1).sum() / every)))); q = s[::step]; m = len(q); out = f'M{q[0][0]:.2f} {q[0][1]:.2f}'
    corner = [abs(math.degrees((math.atan2(*(q[(i + 1) % m] - q[i])[::-1]) - math.atan2(*(q[i] - q[i - 1])[::-1]) + math.pi) % (2 * math.pi) - math.pi)) > 95 - turn for i in range(m)]
    for i in range(m): a, b, c, d = q[i - 1], q[i], q[(i + 1) % m], q[(i + 2) % m]; u = b if corner[i] else b + (c - a) / 6; v = c if corner[(i + 1) % m] else c - (d - b) / 6; out += f'C{u[0]:.2f} {u[1]:.2f} {v[0]:.2f} {v[1]:.2f} {c[0]:.2f} {c[1]:.2f}'
    return out + 'Z'


def shift(d, dx, dy, scale=1):
    out, i = '', 0; import re
    for token in re.findall(r'[MCLZ]|-?[\d.]+', d):
        if token.isalpha(): out += token; i = 0; first = True
        else: out += ('' if first else ' ') + f'{(float(token) - (dx if i % 2 == 0 else dy)) * scale:.2f}'; first = False; i += 1
    return out


# ── 标题 ──
X, Y, W, H = 597, 126, 346, 124; blue = share(banner[Y:Y + H, X:X + W], (37, 136, 198), (255, 255, 255)); hue = banner[Y:Y + H, X:X + W]; blue *= (hue[..., 2] - hue[..., 0] > 40) | (blue < .3)
count, lab, stats, _ = cv2.connectedComponentsWithStats((blue > .45).astype(np.uint8), connectivity=8); keep = np.zeros_like(blue)
for i in range(1, count):
    x, y, w, h, area = stats[i]
    if area > 28 and x > 3 and not (x > 300 and y < 14) and w < 95 and h < 95 and y + h < H - 1 and y < 92 and not (x + w > 300 and y > 78): keep = np.maximum(keep, cv2.dilate((lab == i).astype(np.uint8), np.ones((3, 3))))
blue = blue * keep; rings = outlines(blue, 6); word = ''.join(curve(p) for p, _ in rings); every = np.concatenate([p for p, _ in rings]); x0, y0 = every.min(0) - .5; x1, y1 = every.max(0) + .5; WORD = dict(viewBox=[0, 0, round(x1 - x0, 2), round(y1 - y0, 2)], d=shift(word, x0, y0))
# ── 橙子 ──
OX, OY, OW, OH = 540, 255, 100, 95; orange = share(banner[OY:OY + OH, OX:OX + OW], (255, 170, 59), (255, 255, 255)); part = banner[OY:OY + OH, OX:OX + OW]; orange = orange * ((part[..., 0] > 200) & (part[..., 2] < 215) & (part[..., 1] < 228)); fine = cv2.resize(orange, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC); fine = fine - .9 * np.clip(cv2.GaussianBlur(fine, (0, 0), UP * 1.3) - fine, 0, 1) * 2; count, lab, stats, _ = cv2.connectedComponentsWithStats((fine > .80).astype(np.uint8), connectivity=4)          # 瓣和瓣之间的白线只有一两个像素，放大、压深以后才分得开
order = sorted(range(1, count), key=lambda i: -stats[i][4]); solid = (orange > .5).astype(np.uint8); n0, l0, s0, _ = cv2.connectedComponentsWithStats(solid, connectivity=4); rind = cv2.resize((lab == order[0]).astype(np.uint8), (OW, OH), interpolation=cv2.INTER_AREA); rind = (cv2.resize((lab == order[0]).astype(np.float32), (OW, OH), interpolation=cv2.INTER_AREA) > .4).astype(np.uint8); wedges = [i for i in order[1:] if stats[i][4] > 25 * UP * UP]; full = lambda i: (lambda c: cv2.contourArea(c) / cv2.contourArea(cv2.convexHull(c)))(max(cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)); strip = min(wedges, key=full); wedges.remove(strip)          # 皮被别的图案断成两截，细长的那截不是瓣; print('橙瓣', len(wedges), [int(stats[i][4]) for i in wedges])
edge = np.concatenate([c[:, 0, :] for i in (order[0], strip) for c in cv2.findContours((lab == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]]).astype(np.float32); hull = (cv2.convexHull(edge)[:, 0, :].astype(float) + .5) / UP          # 右上、右下被别的图案挡住一点，取外包的一圈
walk = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[hull, hull[:1]], axis=0), axis=1))]; at_ = np.linspace(0, walk[-1], 1200, endpoint=False); ring = np.stack([np.interp(at_, walk, np.r_[hull[:, i], hull[0, i]]) for i in (0, 1)], 1); k_ = np.hanning(121); k_ /= k_.sum(); ring = np.stack([np.convolve(np.r_[ring[-60:, i], ring[:, i], ring[:60, i]], k_, 'valid') for i in (0, 1)], 1); centre = ring.mean(0); ring = centre + (ring - centre) * 1.022
rim = ring[::24]
def through(q): m = len(q); s = f'M{q[0][0]:.2f} {q[0][1]:.2f}'; return s + ''.join('C' + ' '.join(f'{v[0]:.2f} {v[1]:.2f}' for v in (q[i] + (q[(i + 1) % m] - q[i - 1]) / 6, q[(i + 1) % m] - (q[(i + 2) % m] - q[i]) / 6, q[(i + 1) % m])) for i in range(m)) + 'Z'
grown = np.zeros(fine.shape, np.uint8)
for i in wedges: grown |= (lab == i).astype(np.uint8)
grown = cv2.morphologyEx(cv2.dilate(grown, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (UP * 8 + 1,) * 2)), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (UP * 16 + 1,) * 2)); white = (max(cv2.findContours(grown, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :].astype(float) + .5) / UP
flesh = ''
for i in wedges:
    c = max(cv2.findContours(cv2.dilate((lab == i).astype(np.uint8), np.ones((7, 7), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); flesh += curve((c[:, 0, :].astype(float) + .5) / UP, 3)
span = rim; a0, b0 = span.min(0); a1, b1 = span.max(0); SLICE = dict(viewBox=[0, 0, round(a1 - a0, 2), round(b1 - b0, 2)], rind=shift(through(span), a0, b0), pith=shift(curve(white, 5), a0, b0), flesh=shift(flesh, a0, b0))
# ── 太阳谷机械工业 ──
page = np.clip((235 - book) / (235 - 34), 0, 1); BX, BY, BW, BH = 189, 607, 360, 367; dark = page[BY:BY + BH, BX:BX + BW]; ys, xs = np.where(cv2.blur(dark, (9, 9)) > .5); l, t, rr, bb = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1; mask = (cv2.resize(dark[t:bb, l:rr], None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC) > .5).astype(np.uint8); side = 100 / (rr - l); bolts = []
frame = np.pad(1 - mask, 1); 
for c in cv2.findContours(frame, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
    if cv2.contourArea(c) > 4000: q = (cv2.approxPolyDP(c, 6.5, True)[:, 0, :] - .5) / 4; bolts.append('M' + 'L'.join(f'{x * side:.2f} {y * side:.2f}' for x, y in np.clip(q, 0, [rr - l, bb - t])) + 'Z')
VALLEY = dict(viewBox=[0, 0, 100, round((bb - t) * side, 2)], d=''.join(bolts)); print('闪电', len(bolts))
target = ROOT / 'site/orgs/routezero'; target.mkdir(parents=True, exist_ok=True)
(target / 'logos.js').write_text('// 照官方图描的矢量，art/orgs/routezero/logos.py 写的，不手改。\n// 标题四字、橙子切面照 活动预告_夏活2026_12.jpg；太阳谷机械工业的徽记照《大地巡旅》6_037\n' + ''.join(f'export const {k} = {json.dumps(v, default=float)}\n' for k, v in (('WORD', WORD), ('SLICE', SLICE), ('VALLEY', VALLEY))))
w, h = SLICE['viewBox'][2:]; (target / 'badge.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -3 {w + 6:.2f} {h + 6:.2f}"><path d="{SLICE["rind"]}" fill="#f5e6cc" stroke="#f5e6cc" stroke-width="5"/><path d="{SLICE["rind"]}" fill="#e8893a"/><path d="{SLICE["pith"]}" fill="#f8ecd6"/><path d="{SLICE["flesh"]}" fill="#eb9a4a"/></svg>\n')
json.dump(dict(word=[X + x0, Y + y0], slice=[OX + a0, OY + b0], valley=[BX + int(l), BY + int(t), int(rr - l)]), open(ROOT / 'art/orgs/routezero/out/logos.json', 'w')); print('字', WORD['viewBox'], '橙', SLICE['viewBox'], '谷', VALLEY['viewBox'])

# ── 叠着比：左原图，中矢量，右两张叠在一起（原图墨青，矢量描边红） ──
import subprocess
place = json.load(open(ROOT / 'art/orgs/routezero/out/logos.json')); page_ = lambda size, box, body: f'<!doctype html><body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" viewBox="{box}">{body}</svg>'
at = lambda d, x, y, fill, s=1, extra='': f'<path transform="translate({x} {y}) scale({s})" d="{d}" fill="{fill}" {extra}/>'
sets = [('标题：横幅 12', (590, 120, 356, 128), 'references/orgs/routezero/活动预告_夏活2026_12.jpg', at(WORD['d'], *place['word'], '#2588c6'), at(WORD['d'], *place['word'], 'none', 1, 'stroke="#f00" stroke-width=".5"')),
        ('橙子：横幅 12', (538, 250, 102, 102), 'references/orgs/routezero/活动预告_夏活2026_12.jpg', at(SLICE['rind'], *place['slice'], '#ffaa3b') + at(SLICE['pith'], *place['slice'], '#fff') + at(SLICE['flesh'], *place['slice'], '#ffaa3b'), ''.join(at(SLICE[k], *place['slice'], 'none', 1, 'stroke="#f00" stroke-width=".4"') for k in ('rind', 'pith', 'flesh'))),
        ('太阳谷机械工业：书 6_037', (180, 598, 378, 378), 'references/near/dadi-xunlv/pages/6_037.jpg', f'<rect x="{place["valley"][0]}" y="{place["valley"][1]}" width="{place["valley"][2]}" height="{place["valley"][2] * VALLEY["viewBox"][3] / 100}" fill="#231f1e"/>' + at(VALLEY['d'], *place['valley'][:2], '#fff', place['valley'][2] / 100), at(VALLEY['d'], *place['valley'][:2], 'none', place['valley'][2] / 100, 'stroke="#f00" stroke-width=".35"'))]
tmp = ROOT / 'art/orgs/routezero/out'; rows = []; font = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 22); chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
for i, (label, (x, y, w, h), source, solid_, line) in enumerate(sets):
    W2 = 620; H2 = round(W2 * h / w); src = Image.open(ROOT / source).convert('RGB').crop((x, y, x + w, y + h)).resize((W2, H2), Image.BICUBIC); src.save(tmp / f'l{i}.png'); body = solid_ + f'<g transform="translate({w} 0)"><image href="l{i}.png" x="{x}" y="{y}" width="{w}" height="{h}" opacity=".55"/>{line}</g>'; (tmp / 'l.html').write_text(page_((W2 * 2, H2), f'{x} {y} {w * 2} {h}', body))
    subprocess.run([chrome, '--headless=new', f'--user-data-dir={tmp}/chrome', '--disable-component-update', '--disable-background-networking', '--allow-file-access-from-files', '--hide-scrollbars', f'--window-size={W2 * 2},{H2}', f'--screenshot={tmp}/l.png', f'file://{tmp}/l.html'], capture_output=True); row = Image.new('RGB', (W2 * 3, H2 + 34), 'white'); row.paste(src, (0, 34)); row.paste(Image.open(tmp / 'l.png').convert('RGB'), (W2, 34)); ImageDraw.Draw(row).text((6, 5), label, font=font, fill='black'); rows.append(row)
S = Image.new('RGB', (1860, sum(r.height for r in rows)), 'white'); y = 0
for r in rows: S.paste(r, (0, y)); y += r.height
S.save(ROOT / 'docs/次级势力/零号公路/检查/标志_对照.jpg', quality=90)
