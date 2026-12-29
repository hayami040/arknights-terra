"""官方图和成品并排。用法：art/r.sh art/orgs/milliarium/compare.py 首屏.png 点一个人.png 档案.png      出 检查/对照_官方和成品.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFont
R, D = 'references/orgs/milliarium/', 'docs/次级势力/深海猎人和弥利亚留姆/检查/'; home, pick, file = (Image.open(f).convert('RGB') for f in sys.argv[1:4]); op = lambda f: Image.open(f).convert('RGB')
big = op(R + 'pv/生路_大图_八格.jpg'); cw, ch = big.width // 2, big.height // 4; cell = lambda i: big.crop((i % 2 * cw, i // 2 * ch + 18, (i % 2 + 1) * cw, (i // 2 + 1) * ch))
i4 = op('references/near/aegir/Avg_51_i04.png'); room = op(R + 'Avg_bg_51_g3_beaconctrlroom.png')
rows = [('官方：信标塔中控室的全息海图', room, '成品：档案那一层，海图放倒', file), ('官方片子 0:50.9：城在海底正中', cell(3), '成品：首屏', home), ('官方：全息里的一页，指尖套着四角框', i4.crop((400, 130, 860, 420)), '成品：选中的人和他的线', pick.crop((180, 140, 900, 594))), ('官方片子 1:04：不是猎人的阿戈尔人挂国徽', Image.merge('RGB', cell(4).split()).crop((0, 90, 960, 460)), '成品：没有头像的人用国徽', home.crop((700, 240, 1240, 580)))]
w = 900; f = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 24); tiles = [[(t, x.resize((w, x.height * w // x.width), 1)) for t, x in ((a, p), (b, q))] for a, p, b, q in rows]; hs = [max(x.height for _, x in r) + 44 for r in tiles]; s = Image.new('RGB', (w * 2 + 20, sum(hs)), 'white'); d = ImageDraw.Draw(s); y = 0
for r, hh in zip(tiles, hs):
    for k, (t, x) in enumerate(r): d.text((k * (w + 20) + 6, y + 8), t, fill='black', font=f); s.paste(x, (k * (w + 20), y + 40))
    y += hh
s.save(D + '对照_官方和成品.jpg', quality=88)
