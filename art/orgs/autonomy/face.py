"""木雕小熊正面的画：从正前方贴上去的一张图。六只用同一张脸，不带表情，不对应谁。
用法：art/r.sh art/orgs/autonomy/face.py    产物 out/orgs/autonomy/face.png"""
import math, pathlib, random
from PIL import Image, ImageDraw, ImageFilter
OUT = pathlib.Path(__file__).resolve().parents[3] / 'out/orgs/autonomy'
S = 6; W, H = 140 * S, 200 * S
im = Image.new('RGB', (W, H), '#6f463c'); d = ImageDraw.Draw(im); r = random.Random(5)
E = lambda x, y, a, b, c: d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=c)
for i in range(420):                                                            # 木纹
    x = r.uniform(0, 140); y = r.uniform(-20, 200); l = r.uniform(20, 90); c = r.choice(['#6a4137', '#754b40', '#64392f']); d.line([(x * S, y * S), ((x + r.uniform(-2, 2)) * S, (y + l) * S)], fill=c, width=r.randint(1, 4))
d.rectangle([0, 104 * S, W, H], fill=None)
low = Image.new('L', (W, H), 0); ImageDraw.Draw(low).rectangle([0, 100 * S, W, H], fill=70); im.paste(Image.new('RGB', (W, H), '#3a1d1a'), (0, 0), low.filter(ImageFilter.GaussianBlur(4))); d = ImageDraw.Draw(im)
def tuft(x, y, a, l=6, w=1.7, c='#d9c3a4'): dx, dy = math.sin(a) * l, math.cos(a) * l; d.line([(x * S, y * S), ((x + dx) * S, (y + dy) * S)], fill=c, width=int(w * S)); [E(*p, w / 2, w / 2, c) for p in ((x, y), (x + dx, y + dy))]
for k, (rad, n) in enumerate(((34, 13), (43, 15), (52, 17))):                    # 脸四周的刻毛
    for i in range(n):
        t = math.pi * (i / (n - 1) * 1.7 - .35) + math.pi; x, y = 70 + rad * 1.02 * math.cos(t), 62 + rad * .92 * math.sin(t)
        if 16 < x < 124 and 12 < y < 92 and not (abs(x - 70) < 30 and 40 < y): tuft(x, y, math.atan2(x - 70, 26), r.uniform(4, 6.5))
for sx in (-1, 1):                                                               # 两只前爪
    for j in range(4): tuft(70 + sx * (40 - j * 3.4), 138 + j * 6, sx * -.5, 9, 2)
for i in range(7): tuft(46 + i * 8, 178 + (i % 2) * 5, r.uniform(-.3, .3), 5)
E(70, 72, 23, 16, '#e9dcc4'); E(70, 65, 8, 5.4, '#3b2524'); d.line([(70 * S, 68 * S), (70 * S, 76 * S)], fill='#3b2524', width=9); d.arc([61 * S, 71 * S, 70 * S, 81 * S], 20, 150, fill='#3b2524', width=9); d.arc([70 * S, 71 * S, 79 * S, 81 * S], 30, 160, fill='#3b2524', width=9)
for x in (44, 96): E(x, 54, 6.6, 7.6, '#eadfcb'); E(x, 55, 5, 6, '#251514'); E(x - 1.6, 52.6, 1.4, 1.7, '#f6efe0')
im.filter(ImageFilter.GaussianBlur(1.2)).save(OUT / 'face.png'); print('好了')
