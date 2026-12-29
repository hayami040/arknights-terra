"""试取景用的粗体块。城的模型到了就自动不用它。字典里的材质名固定：wall deep glow red rock snow lake deck"""
import math, random
from citykit import M, poly, inside
PAL = {'xincheng': ('#8e96a8', '#4a4456', '#ffb070'), 'xiangzi': ('#6d5f78', '#3a3350', '#ffc070'), 'jiucheng': ('#cbb9c8', '#6a5a78', '#ffc890'), 'zhenzi': ('#8a7078', '#3a3350', '#ffb870'), 'huoshan': ('#d8d0dc', '#5a5068', '#fff0d8')}
HEX = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (30, 90, 150, 210, 270, 330)]


def xincheng(m):
    r = random.Random(5); m.prism('deep', [(x * 1.0, y * 1.0) for x, y in HEX], -.3, .10); m.prism('wall', [(x * .97, y * .97) for x, y in HEX], .10, .115)
    for i in range(13):          # 火山形的一圈高楼：外高内低
        a = i / 13 * 6.283; q = .26 + .03 * math.sin(i * 2.3); x, y = q * math.cos(a) * 1.15, .27 + q * math.sin(a) * .8; h = .50 + .26 * r.random(); m.prism('snow', poly(6, .085, a, x, y), .11, .11 + h * .3, .62); m.box('wall', x, y, .11, .085, .075, h, a * 0)
    for i in range(420):          # 新街和住宅
        x, y = r.uniform(-.84, .84), r.uniform(-.3, .9)
        if inside((x, y), [(p * .92, q * .92) for p, q in HEX]) and math.hypot(x / 1.2, y - .27) > .36: x, y = round(x / .075) * .075, round(y / .085) * .085; m.box('wall', x, y, .11, .062, .07, .05 + .07 * r.random()); r.random() < .3 and m.box('glow', x, y - .036, .125, .03, .006, .02)
    for i in range(9): t = i / 8; x = -.62 + 1.24 * t; y = -.44 - .22 * math.sin(t * 3.14) + .05 * math.sin(i * 2); m.prism('lake', poly(9, .12 + .03 * math.sin(i * 3), i, x, y), .11, .122)          # 风情街的水池连成小海岸
    for i in range(90):
        x, y = r.uniform(-.7, .7), r.uniform(-.86, -.2); t = (x + .62) / 1.24; yc = -.44 - .22 * math.sin(max(0, min(1, t)) * 3.14)
        if inside((x, y), [(p * .9, q * .9) for p, q in HEX]) and abs(y - yc) > .15: m.box('red' if r.random() < .5 else 'snow', x, y, .11, .08, .07, .045)
    m.beam('deck', (-.45, -.62, .125), (.35, -.38, .125), .03, .012)


def xiangzi(m):
    r = random.Random(3); m.prism('deep', [(-.98, -.58), (.98, -.58), (.98, .58), (-.98, .58)], -.3, .06)
    for i in range(5):          # 龙门吊排到远处
        x = -.72 + i * .36; [m.box('wall', x, y, .06, .035, .035, .36) for y in (-.34, .34)]; m.beam('wall', (x, -.52, .42), (x, .52, .42), .05, .05)
    for i in range(46): x, y = round(r.uniform(-.85, .85) / .14) * .14, round(r.uniform(-.45, .45) / .1) * .1; m.box('red' if r.random() < .4 else 'snow', x, y, .06, .11, .05, .045 * r.choice([1, 2]))
    for x, y in ((-.6, .3), (.1, -.3), (.7, .2)): m.box('glow', x, y, .3, .03, .03, .03)


def jiucheng(m):
    r = random.Random(8); [m.box('wall', x, y, 0, .22, .16, .10, .1, .8) for x, y in ((-.5, .2), (-.1, -.3), (.35, .1), (.1, .55))]


def zhenzi(m):
    r = random.Random(9); [(m.box('wall', x, y, 0, .34, .26, .16, .2), m.box('glow', x, y - .135, .04, .08, .01, .06)) for x, y in ((-.6, .3), (-.1, .0), (.4, .35), (.5, -.3), (-.3, -.5), (.0, .7))]
