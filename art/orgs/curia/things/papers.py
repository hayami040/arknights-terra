"""贴在信物上的字和图样：R 是铅笔、墨水，B 是那一处蓝。纸上写的话都出自原文（光环和信物_原文.md），其余用看不清的笔迹。
用法：art/r.sh art/orgs/curia/things/papers.py"""
import glob, math, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent; O = H / 'paper'; O.mkdir(exist_ok=True); R = H.parents[3]; rng = np.random.default_rng(5)
face = lambda name, size, index=0: ImageFont.truetype(glob.glob(f'/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/{name}')[0], size, index=index)
KID = lambda s: face('WawaSC-Regular.otf', s); PEN = lambda s: face('Hanzipen.ttc', s)


class Sheet:
    def __init__(self, w, h): self.r, self.b = (Image.new('L', (w, h), 0) for _ in range(2)); self.dr, self.db = ImageDraw.Draw(self.r), ImageDraw.Draw(self.b); self.w, self.h = w, h
    def pen(self, blue): return self.db if blue else self.dr
    def line(self, pts, w=5, blue=False, v=225, close=False):
        p = [tuple(q) for q in pts] + ([tuple(pts[0])] if close else []); d = self.pen(blue); d.line(p, fill=v, width=w, joint='curve'); [d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=v) for x, y in p]
    def text(self, at, s, font, blue=False, v=235, anchor='la'): self.pen(blue).text(at, s, font=font, fill=v, anchor=anchor)
    def scrawl(self, x, y, long, size=15, w=4, v=170):
        """看不清的笔迹：像写了字，又不是字"""
        end = x + long; at = x
        while at < end - size:
            n = rng.integers(2, 5); one = [(at + size * rng.uniform(0, .85), y + size * rng.uniform(-.55, .55)) for _ in range(n + 2)]; self.line(one, w, v=v); at += size * rng.uniform(1.15, 1.5) + (size * 1.3 if rng.random() < .16 else 0)
    def disc(self, c, r, w=0, blue=False, v=235): self.pen(blue).ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], **({'outline': v, 'width': w} if w else {'fill': v}))
    def save(self, name): Image.merge('RGB', (self.r, Image.new('L', (self.w, self.h), 0), self.b)).save(O / f'{name}.png')


wave = lambda x0, x1, y, a=3, n=24: [(x0 + (x1 - x0) * i / n, y + a * math.sin(i * 1.3) * rng.uniform(.4, 1)) for i in range(n + 1)]
# 见行者的笔记本。“他会将所需的原料、用量、比例、手法通通记录在自己的笔记本上”；“有稚嫩的字体写着‘想吃拉特兰的点心’，下面则是艾泽尔记下的甜点配方”
s = Sheet(1050, 1500)
for i, word in enumerate(('原料', '用量', '比例', '手法')):
    y = 130 + i * 330; s.text((110, y), word, PEN(66)); s.line(wave(110, 262, y + 92, 2), 4)
    for j in range(3): s.scrawl(110, y + 138 + j * 54, rng.uniform(560, 800) * (.6 if j == 2 else 1), 22, 5)
s.save('note_left'); s = Sheet(1050, 1500); s.text((90, 110), '想吃拉特兰', KID(150), True); s.text((90, 280), '的点心', KID(150), True)
cx, cy = 800, 440; s.disc((cx, cy), 118, 14, True); [s.disc((cx + 118 * .56 * math.cos(a) * q, cy + 118 * .56 * math.sin(a) * q), 15, 0, True) for a, q in ((.2, 1), (1.5, .9), (2.7, 1), (3.9, 1), (5.1, 1.05), (0, 0))]          # 小孩画的一块饼干
s.text((110, 610), '曲奇饼干', PEN(72)); s.line(wave(110, 410, 712, 2), 4)
for j in range(9): s.scrawl(110, 780 + j * 70, rng.uniform(640, 830) * (.5 if j in (3, 8) else 1), 22, 5)
s.save('note_right')
# 隐现的食谱。“他几乎将记载的砂糖投入量翻了两番”，翻两番就是四倍；糖霜甜甜圈
s = Sheet(1300, 1700); s.text((120, 110), '糖霜甜甜圈', PEN(120)); s.line(wave(120, 730, 268, 3), 6)
for j, word in enumerate(('面粉', '黄油', '砂糖', '牛奶')):
    y = 350 + j * 150; s.text((130, y), word, PEN(84))
    if word == '砂糖': s.scrawl(400, y + 54, 190, 30, 7); s.line([(380, y + 70), (610, y + 36)], 10, v=240); s.line([(384, y + 40), (604, y + 72)], 10, v=240); s.text((690, y - 44), '×4', KID(170), v=250); s.line([(800 + 176 * math.cos(a), y + 74 + 100 * math.sin(a)) for a in np.linspace(.4, 6.9, 40)], 8)
    else: s.scrawl(400, y + 54, 330, 30, 6)
for j in range(9): s.scrawl(130, 1010 + j * 74, rng.uniform(800, 1040), 26, 6)
s.save('recipe')
# 奥伦的申请。“我刚刚亲自提交的申请，亲手盖的章”
s = Sheet(1300, 1750); s.text((650, 120), '爆炸申请', PEN(130), anchor='ma'); s.line([(120, 330), (1180, 330)], 5)
for j in range(10): s.scrawl(130, 410 + j * 78, rng.uniform(860, 1030) * (.45 if j in (4, 9) else 1), 26, 6)
s.text((130, 1330), '申请人', PEN(74)); s.line([(370, 1420), (660, 1420)], 5); s.line([(390, 1396), (430, 1330), (446, 1402), (480, 1340), (500, 1398), (560, 1352), (540, 1400), (640, 1366)], 8)
logo = Image.open(R / 'references/orgs/curia/Logo_拉特兰.png').convert('RGBA'); alpha = np.asarray(logo)[..., 3]; ys, xs = np.where(alpha > 40); logo = logo.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); a = logo.getchannel('A'); cx, cy, r = 940, 1380, 225; q = 300 / max(a.size); a = a.resize((round(a.width * q), round(a.height * q)), Image.LANCZOS)
s.disc((cx, cy), r, 22, True, 255); s.disc((cx, cy), r - 36, 6, True, 255); s.b.paste(255, (cx - a.width // 2, cy - a.height // 2), a); s.save('permit')
# 阿摩斯的终端。“所以这份申请，一直躺在我的邮箱里”；申请函上有“签字确认栏”，空着
s = Sheet(1600, 1100); s.line([(0, 118), (1600, 118)], 5, v=150); s.disc((64, 60), 17, 5, v=170); s.scrawl(110, 60, 180, 20, 5, 150); [s.line([(1480 + i * 34, 80), (1480 + i * 34, 60 - i * 10)], 12, v=170) for i in range(3)]
x0, x1, y0, y1 = 330, 1270, 500, 1010; s.db.polygon([(x0, y0), (800, y0 + 300), (x1, y0), (x1, y1), (x0, y1)], fill=255)                                                                       # 拆开的信封，信抽出来一半
s.db.line([(x0, y1), (690, y0 + 230)], fill=150, width=6); s.db.line([(x1, y1), (910, y0 + 230)], fill=150, width=6)
paper = [(430, 180), (1170, 180), (1170, 560), (800, 797), (430, 560)]; s.line(paper, 7, close=True); s.text((800, 210), '万国信使申请', PEN(84), anchor='ma'); s.line([(480, 330), (1120, 330)], 4, v=170); [s.scrawl(490, 372 + j * 42, 600 if j < 2 else 300, 18, 4) for j in range(3)]
s.text((490, 505), '签字确认', PEN(54)); s.line([(730, 500), (1080, 500), (1080, 586), (730, 586)], 5, close=True); s.save('mail')
# 吉亚洛夫妇教的读情感的画法。“他画下的那些线条组成种种几何图形，有序地排列在纸上”
s = Sheet(1500, 1900); P = lambda c, r, n, a0=0.: [(c[0] + r * math.sin(a0 + i * math.tau / n), c[1] - r * math.cos(a0 + i * math.tau / n)) for i in range(n)]
for i in range(12):
    c = (300 + (i % 3) * 450, 270 + (i // 3) * 450); r = 150; L = lambda p, **k: s.line(p, 8, **k)
    if i == 0: s.disc(c, r, 8); L([(c[0] - r, c[1]), (c[0] + r, c[1])]); L([(c[0], c[1] - r), (c[0], c[1] + r)])
    if i == 1: [L([(x, y + 30) for x, y in P(c, r * 1.1 * .5 ** j, 3, math.pi * (j % 2))], close=True) for j in range(4)]
    if i == 2: [s.disc((c[0] + d, c[1]), r * .72, 8) for d in (-48, 48)]
    if i == 3: [L(P(c, r * .71 ** j, 4, math.pi / 4 * (j % 2)), close=True) for j in range(5)]
    if i == 4: s.disc(c, r, 0, True); s.disc(c, r, 8); p = P(c, r, 6); s.line(p, 8, True, 0, True); L(p, close=True)                                                                         # 蓝的这一个
    if i == 5: L([(c[0] + 6.6 * t * math.cos(t), c[1] + 6.6 * t * math.sin(t)) for t in np.linspace(0, 22, 260)])
    if i == 6: [L(P(c, r * .66 ** j, 5, math.pi / 5 * j), close=True) for j in range(3)]; [L([a, b]) for a, b in zip(P(c, r, 5), P(c, r * .66 ** 2, 5))]
    if i == 7: [s.disc((c[0], c[1] + r - q), q, 8) for q in (150, 110, 70, 32)]
    if i == 8: [L([(c[0] - r, c[1] - r + j * 60), (c[0] - r + j * 60, c[1] + r)]) for j in range(6)]; L([(c[0] - r, c[1] - r), (c[0] - r, c[1] + r), (c[0] + r, c[1] + r)])
    if i == 9: p = P(c, r, 8); [L([p[j], p[(j + 3) % 8]]) for j in range(8)]
    if i == 10: [s.dr.arc([c[0] - r + d, c[1] - r, c[0] + r + d, c[1] + r], *q, fill=225, width=8) for d, q in ((-75, (-60, 60)), (75, (120, 240)))]; s.disc(c, 34, 8)
    if i == 11: L(P(c, r, 6), close=True); [L([c, q]) for q in P(c, r, 6)[::2]]
s.save('feelings')
# 八音盒：“装饰纹样却是鲁珀图案”（菲亚梅塔密录2）。盒盖里一枚狼头
s = Sheet(1400, 840); c = (700, 420); s.line([(60, 60), (1340, 60), (1340, 780), (60, 780)], 8, close=True); s.line([(90, 90), (1310, 90), (1310, 750), (90, 750)], 4, close=True); s.disc(c, 290, 8); s.disc(c, 262, 0, True, 255)
half = [(0, -96), (34, -120), (120, -214), (138, -96), (176, -10), (124, 22), (134, 72), (72, 96), (44, 178), (0, 204)]; head = [(c[0] + x, c[1] + y) for x, y in half] + [(c[0] - x, c[1] + y) for x, y in half[::-1]]; s.db.polygon(head, fill=0)
for m in (-1, 1):
    X = lambda p, m=m: [(c[0] + m * x, c[1] + y) for x, y in p]; s.db.polygon(X([(30, 6), (92, -26), (78, 12), (44, 20)]), fill=255); s.db.polygon(X([(66, -124), (108, -170), (112, -96)]), fill=255); s.line(X([(12, -70), (30, 60), (26, 120)]), 5, v=200); s.line(X([(124, 22), (60, 62), (44, 130)]), 5, v=200)
    stem = lambda t: (c[0] + m * (480 - 110 * math.cos(t * 1.25)), c[1] + 235 * t); s.line([stem(t) for t in np.linspace(-1, 1, 40)], 6)                                       # 两边各一枝叶子
    for t in np.linspace(-.86, .86, 8):
        for q in (-1, 1): x, y = stem(t); w = math.atan2(-1, m * q * 1.1); s.line([(x + 62 * u * math.cos(w) + 15 * math.sin(u * math.pi) * e * -math.sin(w), y + 62 * u * math.sin(w) + 15 * math.sin(u * math.pi) * e * math.cos(w)) for e, us in ((1, np.linspace(0, 1, 12)), (-1, np.linspace(1, 0, 12))) for u in us], 5, close=True)
s.db.polygon([(c[0] - 26, c[1] + 150), (c[0] + 26, c[1] + 150), (c[0], c[1] + 184)], fill=255); s.save('wolf')
# 伞面：蓝底，“伞沿有几行白线”。横着是一圈，竖着从伞顶（图底）到伞沿（图顶）
s = Sheet(64, 1024); s.db.rectangle([0, 0, 64, 1024], fill=255); [s.db.rectangle([0, 1023 - int(v * 1024) - 9, 64, 1023 - int(v * 1024) + 9], fill=0) for v in (.80, .86, .92)]; s.save('hem')
# 蛋筒的格纹：横着是一圈，竖着从筒尖（图底）到筒口（图顶）。线在筒上一样粗，所以越往尖上在图里越宽
w, h, turns, rise = 1024, 1536, 9, 6.5; u, v = (np.arange(w) + .5) / w, 1 - (np.arange(h) + .5)[:, None] / h; r = .56 * np.maximum(v, .03); slope = np.hypot(turns / (math.tau * r), rise / 2.6)
grid = np.maximum.reduce([np.clip(1.6 - np.abs((turns * u + q * rise * v) % 1 - .5) / slope / .014, 0, 1) for q in (1, -1)]) * 190
Image.merge('RGB', (Image.fromarray(np.broadcast_to(grid, (h, w)).astype(np.uint8)), *[Image.new('L', (w, h), 0)] * 2)).save(O / 'waffle.png')
print(sorted(p.name for p in O.iterdir()))
