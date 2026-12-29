"""三枚部族徽记描成矢量，并和官方原图叠着比。用法：art/r.sh art/orgs/acahualla/emblems.py
森蚺 Avg_ac12_7（右边被人挡住的一截：扳手和翅尖按左右对称补，吻尖照地图 Avg_ac12_11 上那枚补）；燧石 Avg_ac12_5；依娜姆商会 书 6_065，按几何画。
产物：site/orgs/acahualla/emblems.js（网页用）、art/orgs/acahualla/emblems.json（每枚 { size, parts: [{ role, d }] }，坐标是原图像素减去左上角）、检查/标志_对照.jpg"""
import json, pathlib, re
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur
P = pathlib.Path(__file__).resolve().parents[3]; HERE = pathlib.Path(__file__).parent; REF = P / 'references/orgs/acahualla'
K = 6                                              # 描的时候放大几倍
CHECK = P / 'docs/次级势力/阿卡胡拉诸部族和际崖城/检查'


def big(path, box):
    im = Image.open(path).convert('RGB').crop(box); return np.asarray(im.resize((im.width * K, im.height * K), Image.BICUBIC), float), np.asarray(im, float)


def poly(shape, points, k=K):
    m = Image.new('L', (shape[1], shape[0])); ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in points], fill=255); return np.asarray(m) > 0


def keep(mask, least):
    n, lab, st, _ = cv2.connectedComponentsWithStats(mask.astype('uint8'), connectivity=4); ok = np.zeros(n, bool); ok[1:] = st[1:, 4] >= least * K * K; return ok[lab]


def soft(mask, s=1.6): return blur(mask.astype(float), s) > .5


def trace(mask, eps=.16, least=2):
    mask = ~keep(~soft(mask, 1.6), least) if least else mask; cs, _ = cv2.findContours((mask * 255).astype('uint8'), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); d = ''
    for c in cs:
        if cv2.contourArea(c) < least * K * K: continue
        q = cv2.approxPolyDP(c, eps * K, True).reshape(-1, 2) / K
        d += 'M' + 'L'.join(f'{x + .5 / K:.1f} {y + .5 / K:.1f}' for x, y in q) + 'Z'
    return d


def draw(d, w, h, k):
    """把 path 画回像素，偶奇填充"""
    out = np.zeros((round(h * k), round(w * k)), 'uint8')
    pts = [np.round(np.array([[float(v) for v in p.split()] for p in re.split('L', s)]) * k * 16).astype(int) for s in re.findall(r'M([^Z]+)Z', d)]
    if pts: cv2.fillPoly(out, [p.reshape(-1, 1, 2) for p in pts], 255, cv2.LINE_8, 4)
    return out > 0


def worst(a, b, where, k):
    """两块形状的边差多远（原图像素）：九成五的边在多少以内"""
    ea, eb = (m ^ cv2.erode(m.astype('uint8'), np.ones((3, 3))).astype(bool) for m in (a, b)); da, db = edt(~ea), edt(~eb)
    v = np.concatenate([db[ea & where], da[eb & where]]) / k; return np.percentile(v, 95), np.percentile(v, 99), (a ^ b)[where].sum() / max(1, b[where].sum())


# ---- 森蚺 ----
def senran():
    box = (180, 90, 720, 500); a, small = big(REF / 'Avg_ac12_7.png', box); r, g, b = a[..., 0], a[..., 1], a[..., 2]; h, w = r.shape; Y = 1 / 3          # 下面的点是按放大三倍的图量的
    pts = lambda *q: [(x * Y, y * Y) for x, y in q]
    zone = poly((h, w), pts((300, 400), (420, 400), (640, 470), (820, 520), (930, 560), (1062, 690), (1085, 775), (1010, 800), (1025, 900), (1100, 1010), (1020, 1170), (500, 1175), (250, 1015), (240, 900), (300, 760)))
    gear = poly((h, w), pts((830, 268), (880, 268), (1070, 405), (1055, 445), (1000, 430), (830, 300)))
    dark = (r < 118) & (b < 70)
    body = keep(dark & zone, 5) | keep(dark & gear, 20)
    drop = poly((h, w), pts((235, 815), (322, 815), (322, 905), (235, 905))) | poly((h, w), pts((285, 420), (335, 420), (335, 490), (285, 490))); body &= ~drop
    ax = 755 * Y * K; flip = np.zeros_like(body); xs = np.arange(w); m = np.round(2 * ax - xs).astype(int); ok = (m >= 0) & (m < w); flip[:, ok] = body[:, m[ok]]
    right = poly((h, w), pts((1040, 600), (1245, 600), (1245, 1015), (1085, 1015), (1015, 930), (1012, 800), (1066, 770))); body = (body & ~right) | (flip & right); body &= ~poly((h, w), pts((1040, 560), (1275, 560), (1275, 668), (1100, 668), (1062, 690)))
    hz = poly((h, w), pts((150, 250), (300, 150), (500, 120), (860, 300), (1110, 470), (1345, 580), (1330, 735), (1215, 720), (1066, 690), (1040, 668), (905, 650), (890, 600), (760, 580), (740, 510), (430, 425), (225, 420)))
    near = cv2.dilate(((b > 62) & (np.abs(r - g) < 26) & (r < 222)).astype('uint8'), np.ones((21, 21))) > 0          # 蓝色那一路在原图里只有一半清楚，边按绿色那一路找
    from scipy.ndimage import maximum_filter
    around = np.kron(maximum_filter(g[::K, ::K], 31), np.ones((K, K)))[:h, :w]; own = np.interp(np.arange(w) / K / Y, [0, 900, 1250, 1620], [128, 130, 178, 178])          # 界线取灰和它旁边的黄的正中间：黄底左暗右亮
    grey = near & (g < (own + blur(around, 12)) / 2) & (g > 72)
    chain = poly((h, w), pts((1095, 520), (1165, 490), (1150, 545), (1120, 600), (1085, 640), (1060, 610)))          # 链子压住的一小截补上
    head = keep((grey | (chain & (g < 178))) & hz, 25)
    d = {'body': trace(body, .16, 3), 'head': trace(np.where(np.arange(w) < 330 * Y * K, soft(head, 6), soft(head, 2.6)), .16, 1)}
    return dict(name='森蚺', src='Avg_ac12_7.png', box=box, size=[540, 410], parts=d), small, dict(body=dark & (zone | gear) & ~right & ~drop, head=keep(grey & hz, 25)), {'body': (zone | gear) & ~right & ~drop & ~cv2.dilate(head.astype('uint8'), np.ones((9, 9))).astype(bool), 'head': hz & ~cv2.dilate(chain.astype('uint8'), np.ones((25, 25))).astype(bool)}


# ---- 燧石 ----
def flint():
    box = (230, 90, 690, 540); a, small = big(REF / 'Avg_ac12_5.png', box); h, w = a.shape[:2]; Y = 1 / 3; pts = lambda *q: [(x * Y, y * Y) for x, y in q]
    zone = poly((h, w), pts((30, 380), (640, 560), (670, 20), (760, 20), (760, 560), (1330, 470), (1345, 540), (1020, 960), (820, 960), (780, 1130), (680, 1320), (580, 1320), (500, 1140), (520, 920), (300, 920), (280, 700), (30, 440)))
    white = (a.min(2) > 170) & zone; n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(white.astype('uint8'), np.ones((9, 9)))); near = np.isin(lab, 1 + np.flatnonzero(st[1:, 4] > 60 * K * K)); bird = keep(white & near, 3)
    gem = keep((a.min(2) > 170) & poly((h, w), pts((640, 690), (710, 690), (710, 760), (640, 760))), 3); lines = bird & ~cv2.dilate(gem.astype('uint8'), np.ones((5, 5))).astype(bool)
    body = poly((h, w), pts((690, 530), (735, 545), (752, 600), (745, 650), (770, 690), (775, 780), (785, 850), (750, 900), (700, 925), (630, 905), (590, 860), (585, 760), (605, 700), (600, 660), (640, 620)))
    return dict(name='燧石', src='Avg_ac12_5.png', box=box, size=[460, 450], parts={'body': trace(body, .3, 3), 'lines': trace(lines, .12, 1.5), 'gem': trace(gem, .15, 1)}), small, dict(lines=white & near), {'lines': zone}


# ---- 依娜姆商会：按几何画 ----
def inam():
    box = (1210, 980, 1630, 1390); a, small = big(P / 'references/near/dadi-xunlv/pages/6_065.jpg', box); Y = 1 / 3
    def spike(x, y, a, hollow):
        t = [(-58, 0), (-15, -44), (0, -144), (15, -44), (58, 0)]; u = [(-52, 0), (-13, -14), (0, -62), (13, -14), (52, 0)]; q = np.array(t + (u[::-1] if hollow else []), float); c, s = np.cos(a), np.sin(a); q = q @ np.array([[c, s], [-s, c]]) + (x, y); return 'M' + 'L'.join(f'{px * Y:.2f} {py * Y:.2f}' for px, py in q) + 'Z'
    def star4(x, y): q = [(0, -52), (13, -13), (52, 0), (13, 13), (0, 52), (-13, 13), (-52, 0), (-13, -13)]; return 'M' + 'L'.join(f'{(x + i) * Y:.2f} {(y + j) * Y:.2f}' for i, j in q) + 'Z'
    rect = lambda x0, y0, x1, y1: f'M{x0 * Y:.2f} {y0 * Y:.2f}L{x1 * Y:.2f} {y0 * Y:.2f}L{x1 * Y:.2f} {y1 * Y:.2f}L{x0 * Y:.2f} {y1 * Y:.2f}Z'; q = np.pi / 2
    def block(x0, y0, x1, y1, hollow): cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; return rect(x0, y0, x1, y1), [spike(cx, y0, 0, hollow[0]), spike(x1, cy, q, hollow[1]), spike(cx, y1, 2 * q, hollow[2]), spike(x0, cy, 3 * q, hollow[3])]
    A = [block(481, 181, 774, 470, (1, 0, 0, 1)), block(187, 470, 480, 761, (0, 0, 1, 1)), block(481, 762, 774, 1051, (0, 1, 1, 0))]; O = block(776, 472, 1067, 763, (0, 0, 0, 0))
    white = [star4(921, 472), star4(1067, 617), star4(921, 763), star4(776, 617)]
    union = lambda blocks: ''.join(r + ''.join(s) for r, s in blocks)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; orange = (r - b > 60) & (r > 150); black = (r < 125) & ~orange
    return dict(name='依娜姆商会', src='大地巡旅 6_065', box=box, size=[420, 410], parts={'squares': union(A), 'gold': union([O]), 'holes': ''.join(white)}), small, dict(squares=black, gold=orange), {k: np.ones(r.shape, bool) for k in ('squares', 'gold')}


# 档案里一笔笔刷出来的次序，照宣传片 0:21.00 到 0:22.92：每笔 [点, 点, …, 粗细]
STROKES = {"senran": [[[250, 235], [180, 300], [250, 330], 110], [[250, 235], [330, 235], [250, 300], 120], [[100, 235], [160, 120], [230, 190], 120], [[60, 95], [200, 120], [460, 215], 130], [[300, 95], [370, 150], 80], [[85, 300], [230, 350], [340, 380], 130], [[430, 300], [280, 340], [170, 380], 130], [[250, 250], [250, 400], 90]], "flint": [[[5, 130], [210, 240], 100], [[100, 260], [200, 260], [190, 300], 110], [[240, 10], [225, 240], 80], [[225, 190], [225, 320], 90], [[185, 290], [215, 440], 100], [[270, 290], [235, 400], 100], [[255, 240], [445, 165], 100], [[260, 285], [340, 290], 110]], "inam": [[[10, 205], [215, 205], 210], [[210, 10], [210, 210], 210], [[210, 205], [210, 400], 210], [[210, 205], [410, 205], 210]]}

if __name__ == '__main__':
    INK = {'森蚺': ('#ffdc00', {'body': '#000', 'head': '#828282'}), '燧石': ('#36a388', {'body': '#2a2119', 'lines': '#fff', 'gem': '#fff'}), '依娜姆商会': ('#f6f6f6', {'squares': '#141215', 'gold': '#f0a637', 'holes': '#f6f6f6'})}
    out, rows, font = {}, [], ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 26)
    for key, make in (('senran', senran), ('flint', flint), ('inam', inam)):
        e, small, want, where = make(); w, h = e['size']; bg, ink = INK[e['name']]; k = 3; note = []
        for part, m in want.items():
            d = draw(e['parts'][part], w, h, K)
            if part == 'gold': d &= ~draw(e['parts']['holes'], w, h, K)
            p95, p99, area = worst(d, soft(m), where[part], K); note.append(f'{part} 九成五的边差 {p95:.2f}，九成九 {p99:.2f} 像素')
        print(e['name'], '；'.join(note), {p: len(d) for p, d in e['parts'].items()})
        ours = Image.new('RGB', (w * k, h * k), bg); src = Image.fromarray(small.astype('uint8')).resize((w * k, h * k), Image.LANCZOS); over = np.asarray(src).copy()
        for part, colour in ink.items(): ours.paste(Image.new('RGB', ours.size, colour), mask=Image.fromarray((draw(e['parts'][part], w, h, k * 3) * 255).astype('uint8')).resize(ours.size, Image.BOX))
        for part in ink:
            m = draw(e['parts'][part], w, h, k); over[m ^ cv2.erode(m.astype('uint8'), np.ones((3, 3))).astype(bool)] = (255, 0, 200)
        row = Image.new('RGB', (w * k * 3 + 40, h * k + 44), 'white'); t = ImageDraw.Draw(row); t.text((4, 6), f"{e['name']}　左官方 {e['src']}　中描的　右叠着看（粉线是描的边）　" + '；'.join(note), font=font, fill='black')
        for i, im in enumerate((src, ours, Image.fromarray(over))): row.paste(im, (i * (w * k + 20), 44))
        rows.append(row); out[key] = dict(size=e['size'], parts=[dict(role=p, d=d) for p, d in e['parts'].items() if d])
    (HERE / 'emblems.json').write_text(json.dumps(out, separators=(',', ':')))
    J = lambda v: json.dumps(v, separators=(',', ':'))
    (P / 'site/orgs/acahualla/emblems.js').write_text('// 三枚部族徽记，art/orgs/acahualla/emblems.py 写出来的，不手改；出处和误差见 检查/标志_对照.jpg\n// 森蚺右边的扳手和翅尖被官方图里的人挡住，是按左右对称补的。strokes 是档案里刷出来的次序：每笔 [点, 点, …, 粗细]\nexport const EMBLEMS = {\n' + ''.join(f"  {k}: {{ size: {J(e['size'])}, strokes: {J(STROKES[k])}, parts: {J(e['parts'])} }},\n" for k, e in out.items()) + '}\n')
    W = max(r.width for r in rows); sheet = Image.new('RGB', (W, sum(r.height for r in rows)), 'white'); y = 0
    for r in rows: sheet.paste(r, (0, y)); y += r.height
    sheet.resize((W // 2, sheet.height // 2), Image.LANCZOS).save(CHECK / '标志_对照.jpg', quality=88)
