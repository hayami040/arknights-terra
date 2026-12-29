"""和官方图并排：上排书 5_020、背景图 g8，下排我们的傍晚、暮色。art/r.sh art/orgs/twintowers/compare.py 输出.jpg"""
import sys
from PIL import Image
f = [Image.open('references/near/dadi-xunlv/pages/5_020.jpg').convert('RGB').crop((30, 0, 1800, 990)), Image.open('references/near/leithanien/Avg_bg_44_g8_towersquare.png').convert('RGB'), Image.open('out/orgs/twintowers/look_wide_day.jpg'), Image.open('out/orgs/twintowers/look_wide_dusk.jpg')]
S = Image.new('RGB', (1930, 1190), '#777')
for i, p in enumerate(f): p.thumbnail((960, 600), Image.LANCZOS); S.paste(p, (i % 2 * 970, i // 2 * 590))
S.save(sys.argv[1], quality=92)
