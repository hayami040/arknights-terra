"""把官方的图和成品并排：检查/对照_官方和成品.jpg，以及先做的那一关 检查/夜街_和官方并排.jpg。成品截图先放在 docs/次级势力/龙门/_tmp/ 里（1 首屏、2 点一个人、3 档案、7 门升到一半）。
用法：art/r.sh art/orgs/lungmen/compare.py street|all"""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3]; T = R / 'docs/次级势力/龙门/_tmp'; O = R / 'docs/次级势力/龙门/检查'; P = R / 'references/orgs/lungmen'; F = ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc', 24)
def cut(f, b=None):
    i = Image.open(f).convert('RGB')
    if b: w, h = i.size; i = i.crop((int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)))
    return i
street = ('先行短片 2:45.6', cut(P / 'pv/鲤氏先行短片_大图_夜街162.6到165.6_灯箱168.jpg', (0, .667, .497, .995))); bg = ('剧情背景 lmstreet_1', cut(P / 'Avg_bg_bg_lmstreet_1.png'))
def sheet(rows, out, W=1000):
    C = []
    for row in rows:
        ims = [(t, i.resize((W, round(i.height * W / i.width)), 1)) for t, i in row]; H = max(i.height for _, i in ims) + 36; s = Image.new('RGB', (W * len(ims) + 16 * (len(ims) - 1), H), (28, 28, 32))
        for k, (t, i) in enumerate(ims): s.paste(i, (k * (W + 16), 36)); ImageDraw.Draw(s).text((k * (W + 16) + 6, 4), t, fill=(255, 255, 255), font=F)
        C.append(s)
    S = Image.new('RGB', (max(c.width for c in C), sum(c.height + 12 for c in C)), (28, 28, 32)); y = 0
    for c in C: S.paste(c, (0, y)); y += c.height + 12
    S.save(out, quality=88); print(out, S.size)
if sys.argv[1] == 'street': sheet([[street, bg], [('我们的街：牌子的光都开着', cut(R / 'out/orgs/lungmen/look_wide.png')), ('我们的街：牌子的光都灭了', cut(R / 'site/orgs/lungmen/img/street-wide.webp'))]], O / '夜街_和官方并排.jpg')
else:
    G = P / 'pv/鲤氏第1话_大图_卷帘门219.8_220.6_221.0_招牌28.0_灯灭31.6_夜路478.jpg'
    sheet([[street, ('成品 首屏', cut(T / '1.png'))], [bg, ('成品 点一个人', cut(T / '2.png'))], [('第 1 话 0:26.5 招牌', cut(P / 'pv/鲤氏第1话_招牌大图_26.5.jpg', (0, 0, 1, .66))), ('成品 首屏右上', cut(T / '1.png', (.7, 0, 1, .3)))], [('活动名称图 下城区路牌', cut(P / '活动名称_喧闹法则.png', (.42, .1, 1, 1))), ('成品 首屏右下', cut(T / '1.png', (.62, .55, .92, .75)))], [('第 1 话 3:40.6 拉卷帘门', cut(G, (.5, 0, .997, .33))), ('成品 门升到一半', cut(T / '7.png'))], [('第 1 话 3:41.0', cut(G, (0, .335, .497, .662))), ('成品 档案', cut(T / '3.png'))]], O / '对照_官方和成品.jpg')
