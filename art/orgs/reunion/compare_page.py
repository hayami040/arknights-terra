"""成品和官方并排。用法：art/r.sh art/orgs/reunion/compare_page.py 首屏.png 点开.png 名册.png"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3]; V = R / 'references/orgs/reunion'; f = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 20); home, pick, book = (Image.open(p).convert('RGB') for p in sys.argv[1:4]); o = lambda n: Image.open(V / n).convert('RGB')
flag = o('cg/Avg_avg_8_31.png'); band = Image.open(V / '头像_敌人_暴徒.png').convert('RGB').crop((14, 80, 74, 125)); page = o('pv/怒号光明_大图_塔露拉档案_0.40.5.jpg').crop((0, 94, 1211, 604)); fire = o('pv/向前_大图_火烧徽记_2.57.jpg').crop((606, 8, 1211, 349))
S = Image.new('RGB', (1500, 1520), '#555'); g = ImageDraw.Draw(S)
def put(im, x, y, w, h, t): k = min(w / im.width, h / im.height); S.paste(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), (x, y + 28)); g.text((x, y), t, font=f, fill='white')
put(band, 10, 8, 350, 260, '官方：暴徒的袖章'); put(flag, 375, 8, 360, 260, '官方画的旗（乌萨斯的）'); put(fire, 375, 260, 360, 230, '官方：先导 2:57 火烧出的标志'); put(home, 750, 8, 740, 470, '成品：首屏')
put(page.crop((300, 60, 1211, 510)), 10, 510, 725, 400, '官方：怒号光明 0:40 从相片拉出去的白绳'); put(pick, 750, 510, 740, 470, '成品：点开塔露拉'); put(page, 10, 1012, 725, 400, '官方：怒号光明 0:40 塔露拉的一页'); put(book, 750, 1012, 740, 470, '成品：名册'); S.save(R / 'docs/次级势力/整合运动/检查/对照_官方和成品.jpg', quality=90)
