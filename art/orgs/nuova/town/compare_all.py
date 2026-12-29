"""七家里官方画过相关场景的，和成品并排：左官方，右整城样图里的局部。用法：art/r.sh art/orgs/nuova/town/compare_all.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[4]; O = R / 'docs/次级势力/新沃尔西尼/线框/第二轮/整城'; N, A = R / 'references/near/siracusa', R / 'references/orgs/nuova'; F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 24); W, H = 900, 560
def cut(p, box):
    i = Image.open(p).convert('RGB'); w, h = i.size; i = i.crop(tuple(round(v * s) for v, s in zip(box, (w, h, w, h)))); k = max(W / i.width, H / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - W) // 2, (i.height - H) // 2; return i.crop((x, y, x + W, y + H))
D, B = O / '整城_白天.png', O / '整城_天黑_斥罪.png'
ROWS = [('大街左边：拱柱廊、灯箱、橱窗', N / 'Avg_bg_56_g1_newvolsiniistreet_d.png', (.15, 0, .58, .85), '威尼斯家族', B, (.58, .16, .85, .43)), ('大街正中：双尖塔', N / 'Avg_bg_56_g1_newvolsiniistreet_d.png', (.33, 0, .55, .62), '双尖塔的楼（不属于哪家）', D, (.86, .06, 1, .39)), ('卡车营地', N / 'Avg_bg_56_g9_truckcamp.png', (0, 0, 1, 1), '卡车互助会', D, (0, .58, .20, .80)), ('萨卢佐酒窖：砖拱、酒桶', A / 'Avg_bg_56_g12_saluzzowinery.png', (0, 0, 1, 1), '萨卢佐酒业', B, (.19, .55, .42, .76)), ('大街夜里：绛色楼、灯泡雨棚', N / 'Avg_bg_56_g2_newvolsiniistreet_n.png', (.55, 0, 1, 1), '黑绒幕乐团', B, (.29, .72, .44, .92)), ('裁缝店里面：深色木头', A / 'Avg_bg_56_g7_tailorshop.png', (0, 0, 1, 1), '德蒙塔诺裁缝店', D, (.58, .54, .76, .74)), ('市政办公室：高窗、白百叶', A / 'Avg_bg_56_g8_governmentoffice_d.png', (0, 0, 1, 1), '新沃尔西尼市政厅', D, (0, .10, .19, .45))]
c = Image.new('RGB', (W * 2 + 20, (H + 44) * len(ROWS)), 'white'); d = ImageDraw.Draw(c)
for r, (a, p, b, a2, p2, b2) in enumerate(ROWS): y = r * (H + 44); d.text((4, y + 8), '官方：' + a, 'black', F); d.text((W + 24, y + 8), '样图：' + a2, 'black', F); c.paste(cut(p, b), (0, y + 40)); c.paste(cut(p2, b2), (W + 20, y + 40))
c.save(O / '七家和官方并排.jpg', quality=88); print(O / '七家和官方并排.jpg')
