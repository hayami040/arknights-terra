"""成品和官方图并排，再量每个名字四周底图有多亮。用法：art/r.sh art/orgs/blacksteel/compare.py 首屏.png 工牌.png（1440×900 的两张截图，工牌那张开着香草的）"""
import sys
import re, numpy as np
from PIL import Image, ImageDraw, ImageFont
R = 'references/orgs/blacksteel/'; C = 'docs/次级势力/黑钢国际/检查/'; F = ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc', 24); op = lambda p: Image.open(p).convert('RGB')
def cell(im, t, w): im = im.resize((w, round(im.height*w/im.width)), 3); o = Image.new('RGB', (w, im.height+40), 'white'); o.paste(im, (0, 40)); ImageDraw.Draw(o).text((4, 6), t, font=F, fill='black'); return o
book = op('references/near/dadi-xunlv/pages/6_020.jpg').crop((4, 1396, 1604, 2108)); d = op(R+'pv/细节_工牌_BS奖章_黄带_徽记.jpg'); s1, s6 = op(sys.argv[1]), op(sys.argv[2])
P = [(cell(book, '书 6_020 靶场', 1000), cell(s1, '成品 首屏', 1000)), (cell(d.crop((130, 60, 390, 370)), 'PV 1:17 工牌', 700), cell(d.crop((80, 400, 340, 700)), 'PV 1:05 工牌怎么挂', 630), cell(s6.crop((340, 0, 1100, 900)), '成品 工牌', 650)), (cell(d.crop((735, 105, 1000, 370)), 'PV 0:47 BS 奖章', 500), cell(s1.crop((1060, 120, 1240, 340)), '成品 没有头像的人', 500), cell(s1.crop((860, 300, 1080, 600)), '成品 钢牌', 460), cell(s6.crop((640, 590, 800, 900)), '成品 黄带', 330))]
W = 2020; y = 0; H = sum(max(c.height for c in r)+16 for r in P); S = Image.new('RGB', (W, H), 'white')
for r in P:
    x = 0
    for c in r: S.paste(c, (x, y)); x += c.width+20
    y += max(c.height for c in r)+16
S.save(C+'对照_官方和成品.jpg', quality=90)
L = lambda a: np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)@np.array([.2126, .7152, .0722]); import json  # noqa: E702
for k, q in json.load(open('art/orgs/blacksteel/plan.json')).items():
    if k == 'note': continue
    (sw, sh), (cw, ch) = q['sheet'], q['canvas']; f = {'wide': 2100, 'tall': 1300}[k]; Y = L(np.asarray(op(f'site/orgs/blacksteel/img/room-{k}-{f}.webp').resize((cw, ch), 3)).astype(float)/255)
    for n, (x, y, s) in q['at'].items(): t = int((ch-sh)/2+y+s*.739+2); u = int((cw-sw)/2+x); c = Y[t:t+42, u-50:u+50]; print(k, n, '白字对底图：平均 %.1f，最亮一成 %.1f' % ((.836+.05)/(c.mean()+.05), (.836+.05)/(np.quantile(c, .9)+.05)))
