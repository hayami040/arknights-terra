"""和官方并排：旗和袖标。用法：art/r.sh art/orgs/reunion/compare.py cloth"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3]; V = R / 'references/orgs/reunion'; f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 20); D = R / 'docs/次级势力/整合运动/检查'
t = Image.open(R / 'out/orgs/reunion/t.png').convert('RGB'); a = Image.open(V / 'pv/向前_大图_橙袖标特写_1.15.6到1.18.6.jpg'); b = Image.open(V / '头像_敌人_暴徒.png').convert('RGBA'); c = Image.open(V / 'cg/Avg_avg_8_31.png').convert('RGB')
S = Image.new('RGB', (1500, 1330), '#555'); g = ImageDraw.Draw(S)
def put(im, x, y, w, h, text): im = im.convert('RGBA'); k = min(w / im.width, h / im.height); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); S.paste(im, (x, y + 28), im); g.text((x, y), text, font=f, fill='white')
put(a.crop((404, 8, 808, 293)), 10, 8, 480, 340, '官方：先导 1:16.2 橙袖标'); put(b.crop((14, 80, 74, 125)), 505, 8, 480, 340, '官方：暴徒的袖章'); put(c, 1000, 8, 490, 340, '官方画的旗（乌萨斯的）：左边绑杆')
put(t, 10, 390, 1130, 700, '我们的旗'); put(t.crop((0, 0, 380, 330)), 1150, 390, 340, 330, '绑绳和缝上去的标志'); put(t.crop((1290, 300, 1530, 560)), 1150, 740, 340, 330, '撕破的旗梢'); S.crop((0, 0, 1500, 1100)).save(D / '对照_旗和袖标.jpg', quality=90)
