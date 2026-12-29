"""小样和官方图并排：左官方，右小样。用法：art/r.sh art/orgs/nuova/town/compare.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[4]; O = R / 'docs/次级势力/新沃尔西尼/线框/第二轮/法院小样'; N = R / 'references/near/siracusa'; F = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc' if pathlib.Path('/System/Library/Fonts/PingFang.ttc').exists() else '/System/Library/Fonts/STHeiti Medium.ttc', 26)
W, H = 1180, 780
def cut(p, box):
    i = Image.open(p).convert('RGB'); w, h = i.size; i = i.crop((round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h))); k = max(W / i.width, H / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - W) // 2, (i.height - H) // 2; return i.crop((x, y, x + W, y + H))
ROWS = [('官方：法院，白天', N / 'Avg_bg_56_g5_courtsquare_d.png', (.30, .02, 1, .78), '小样：白天', O / '小样_白天.png', (.13, .05, .52, .49)), ('官方：法院，夜里', N / 'Avg_bg_56_g6_courtsquare_n.png', (.30, .02, 1, .78), '小样：天黑', O / '小样_天黑.png', (.13, .05, .52, .49)), ('官方：新城大街的路口', N / 'Avg_bg_56_g1_newvolsiniistreet_d.png', (0, .12, 1, 1), '小样：路口', O / '小样_白天.png', (.40, .36, .72, .70))]
c = Image.new('RGB', (W * 2 + 30, (H + 56) * 3), 'white'); d = ImageDraw.Draw(c)
for r, (a, p, b, a2, p2, b2) in enumerate(ROWS):
    y = r * (H + 56); d.text((6, y + 10), a, 'black', F); d.text((W + 36, y + 10), a2, 'black', F); c.paste(cut(p, b), (0, y + 50)); c.paste(cut(p2, b2), (W + 30, y + 50))
c.save(O / '和官方并排.jpg', quality=90); print(O / '和官方并排.jpg')
