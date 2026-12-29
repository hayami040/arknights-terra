"""新旧并排、和官方并排。用法：art/r.sh art/orgs/volcano/street/side.py"""
import sys, pathlib; from PIL import Image, ImageDraw, ImageFont
P = pathlib.Path(__file__).resolve().parents[4]; D = P / 'docs/次级势力/市长家和风情街/静帧'; R = P / 'references'; F = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 34) if pathlib.Path('/System/Library/Fonts/PingFang.ttc').exists() else ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 34)
def sheet(out, rows, w=1200, gap=20):
    ims = [[(t, Image.open(f).convert('RGB') if not box else Image.open(f).convert('RGB').crop(box)) for t, f, box in r] for r in rows]; H = [max(round(i.height * w / i.width) for _, i in r) for r in ims]; s = Image.new('RGB', (w * 2 + gap * 3, sum(h + 60 for h in H) + gap), (245, 242, 236)); y = gap; d = ImageDraw.Draw(s)
    for r, h in zip(ims, H):
        for k, (t, i) in enumerate(r): x = gap + k * (w + gap); d.text((x, y), t, font=F, fill=(40, 30, 30)); s.paste(i.resize((w, round(i.height * w / i.width)), Image.LANCZOS), (x, y + 48))
        y += h + 60
    s.save(out, quality=90); print(out, s.size)
old = D / '旧版'
sheet(D / '新旧并排.jpg', [[('旧　首屏', old / 'cur_1.png', None), ('新　首屏', D / '1_首屏.png', None)], [('旧　点锡兰', old / 'cur_2.png', None), ('新　点锡兰', D / '2_点锡兰.png', None)], [('旧　锡兰的档案', old / 'cur_3.png', None), ('新　锡兰的档案', D / '3_档案_锡兰.png', None)]])
pv = R / 'orgs/volcano/pv/先导_通看_每3秒.jpg'
sheet(D / '和官方并排.jpg', [[('官方　汐斯塔第一印象（g13）', R / 'near/siesta/Avg_bg_41_g13_siestafirstimpression.png', None), ('新　首屏', D / '1_首屏.png', None)], [('官方　先导 PV 1:40', pv, (1441, 1334, 1919, 1552)), ('新　点锡兰', D / '2_点锡兰.png', None)], [('官方　活动大厅的风情街圆章和店招', R / 'orgs/volcano/火山旅梦_大厅差分_白日.png', (1060, 80, 1260, 260)), ('新　档案', D / '3_档案_苍苔.png', None)]])
