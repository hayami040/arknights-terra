"""官方那面盒墙和成品并排，出 docs/…/检查/对照_官方和成品.jpg。用法：art/r.sh art/orgs/volcano/compare.py 首屏.png 点一个人.png 背面.png"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
P = pathlib.Path(__file__).resolve().parents[3]; V = P / 'references/orgs/volcano/pv'; D = P / 'docs/次级势力/市长家和风情街/检查'
big = Image.open(V / '嘉年华_大图_人物卡_纸盒墙_邮戳.jpg').convert('RGB'); flip = Image.open(V / '嘉年华_纸盒墙翻面_0分39.7到42.6_每0.1秒.jpg').convert('RGB'); paper = Image.open(V / '先导_意见书落下_1分35到40_每0.2秒.jpg').convert('RGB')
one, two, three = (Image.open(f).convert('RGB') for f in sys.argv[1:4])
rows = [('官方：嘉年华 0:40.95，盒面朝外', big.crop((1200, 58, 2400, 617)), '成品：首屏', one), ('官方：0:41.6，翻到青绿背面，剩一枚', big.crop((0, 733, 1200, 1292)), '成品：点一个人，没关系的翻过去', two), ('官方：锡兰时装页的邮戳（2:48.6）', big.crop((2070, 1075, 2260, 1222)), '成品：再点一次，明信片背面', three)]
f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 24); W = 1000; S = Image.new('RGB', (2 * W + 60, 3 * 690), 'white'); d = ImageDraw.Draw(S)
for i, (a, x, b, y) in enumerate(rows):
    for j, (t, im) in enumerate(((a, x), (b, y))):
        im = im.copy(); k = min(W / im.width, 625 / im.height); im = im.resize((round(im.width * k), round(im.height * k)), 3); d.text((20 + j * (W + 20), i * 690 + 10), t, font=f, fill=(20, 20, 20)); S.paste(im, (20 + j * (W + 20), i * 690 + 46))
S.save(D / '对照_官方和成品.jpg', quality=92)
