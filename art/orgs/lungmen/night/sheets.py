"""并排图：新旧首屏；官方、旧、新三处放大。用法：uv run --no-project --with pillow python -I art/orgs/lungmen/night/sheets.py 旧首屏.png 新首屏.png 输出文件夹"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[4]; old, new, out = (pathlib.Path(p) for p in sys.argv[1:4]); font = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 26); O = Image.open(ROOT / 'references/orgs/lungmen/Avg_bg_bg_lmstreet_1.png').convert('RGB'); Q = Image.open(ROOT / 'references/orgs/lungmen/主题_龙门食坊_总览.png').convert('RGB'); a, b = Image.open(old).convert('RGB'), Image.open(new).convert('RGB')
def cell(im, box, W, H):
    w, h = im.size; im = im.crop([round(v * q) for v, q in zip(box, (w, h, w, h))]); k = max(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))
def sheet(rows, W, H, name):
    n = max(len(r) for r in rows); s = Image.new('RGB', (n * (W + 10) + 10, len(rows) * (H + 50) + 10), (24, 24, 28)); d = ImageDraw.Draw(s)
    for j, r in enumerate(rows):
        for i, (t, c) in enumerate(r): x, y = 10 + i * (W + 10), 10 + j * (H + 50); d.text((x, y + 4), t, font=font, fill=(235, 235, 235)); s.paste(c, (x, y + 40))
    s.save(out / name, quality=90); print(name, s.size)
F = (0, 0, 1, 1); W, H = 1200, 750; sheet([[('旧', cell(a, F, W, H)), ('新', cell(b, F, W, H))]], W, H, '新旧并排.jpg')
W, H = 800, 500; road, sign, shop = (.25, .60, .62, 1), (.29, .10, .70, .50), (.76, .47, 1, .82)
sheet([[('官方：路面', cell(O, (.36, .64, .86, 1), W, H)), ('旧', cell(a, road, W, H)), ('新', cell(b, road, W, H))], [('官方：招牌', cell(O, (.38, .28, .78, .64), W, H)), ('旧', cell(a, sign, W, H)), ('新', cell(b, sign, W, H))], [('官方：龙门食坊', cell(Q, (.12, .0, .88, 1), W, H)), ('旧', cell(a, shop, W, H)), ('新', cell(b, shop, W, H))]], W, H, '和官方并排.jpg')
