"""和官方并排的对照图。成品截图先放在 site/orgs/salvage/_tmp/all/ 和 检查/salvage_*.png。用法：art/r.sh art/orgs/salvage/compare.py <成品截图文件夹>"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3]; P = R / 'references/orgs/salvage/pv'; S = pathlib.Path(sys.argv[1]); O = R / 'docs/次级势力/港都打捞/检查'; F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 24)
def cell(f, box): i = Image.open(f).convert('RGB'); return i.crop(box) if box else i
hexes, push, big = P / '大图_环中六角牌_1分32到35.jpg', P / '大图_起重机环_0分31.2_32.2_和推进_1分35.8_36.2.jpg', P / '大图_环_海底城_标题_旅骨_克莱门莎_海底_船坞_标志.jpg'
film = O / 'salvage_file.png'; w, h = Image.open(film).size; cw, ch = w // 4, h // 2
rows = [('片子 1:34.4 环中六角牌', cell(hexes, (0, 811, 1280, 1357)), '成品 首屏', cell(S / 'home.png', None)),
        ('片子 1:32.4 起重机环', cell(hexes, (300, 87, 960, 520)), '成品 桥和吊臂', cell(S / 'home.png', (60, 0, 780, 472))),
        ('片子 1:36.2 黑牌、金牌、大牌', cell(push, (1700, 811, 2360, 1357)), '成品 牌', cell(S / 'p_4.png', (420, 40, 1080, 453))),
        ('片子 1:05 缆绳收在红灯上', cell(big, (560, 1212, 960, 1460)), '成品 点开圣徒卡门', cell(S / 'p_7.png', None)),
        ('片子 1:36.2 冲进牌堆，近处的牌糊掉', cell(push, (1284, 811, 2564, 1357)), '成品 打开档案 0.3 秒', cell(film, (cw * 2 + 4, 4, cw * 3 - 4, ch - 4))),
        ('片子 1:35.8 金牌', cell(push, (640, 1060, 830, 1240)), '成品 档案', cell(S / 'f_9.png', None))]
W, H = 960, 560; K = Image.new('RGB', (W * 2 + 12, (H + 40) * len(rows)), '#fff'); d = ImageDraw.Draw(K)
for i, (a, x, b, y) in enumerate(rows):
    for j, (t, im) in enumerate(((a, x), (b, y))): k = min(W / im.width, H / im.height); im = im.resize((round(im.width * k), round(im.height * k)), 3); d.text((j * (W + 12) + 4, i * (H + 40) + 6), t, font=F, fill='#111'); K.paste(im, (j * (W + 12), i * (H + 40) + 38))
K.save(O / '对照_官方和成品.jpg', quality=88)
