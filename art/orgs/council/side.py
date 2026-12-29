"""大殿和官方图并排：art/r.sh art/orgs/council/side.py 大殿.png 输出.jpg   大殿取舞台那一块（横）"""
import sys, pathlib
from PIL import Image
B = pathlib.Path(__file__).resolve().parents[3]; a = Image.open(sys.argv[1]).convert('RGB'); k = a.width / 2160; a = a.crop((round(360 * k), round(200 * k), round(1800 * k), round(1100 * k))).resize((1440, 900), 3)
o = Image.new('RGB', (1440 * 2 + 20, 900 + 20 + 810), 'white'); r = B / 'references/orgs/council'; o.paste(Image.open(r / 'Avg_24_i03.png').convert('RGB').resize((1440, 810), 3), (0, 45)); o.paste(a, (1460, 0)); o.paste(Image.open(r / 'Avg_bg_24_g3_mainhall.png').convert('RGB').resize((1440, 810), 3), (0, 920)); w = a.resize((360, 225), 3); o.paste(w, (1460, 920)); o.paste(Image.open(r / 'Avg_24_i03.png').convert('RGB').resize((360, 203), 3), (1840, 931)); o.save(sys.argv[2], quality=92)
