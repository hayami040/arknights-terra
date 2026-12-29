"""布伦特伍德镇，只有几栋：一条宽马路，两三层的楼，电线杆，还没修完的一角。照 Avg_bg_43_g6_townbuildingsite.png（红色尖角是战时的法术装置，不画）。半径 1 在成品里约 75 像素"""
from citykit import *
from city_cunzi import gable
MAT = {'wall': ('#9a907c', .8, 0), 'brick': ('#744637', .8, 0), 'roof': ('#45423f', .85, 0), 'stack': ('#5e463a', .8, 0), 'wood': ('#3c332b', .9, 0), 'glow': ('#ffc446', .7, 1.8), 'road': ('#6c6b64', .95, 0), 'steel': ('#5b5a52', .7, 0), 'hedge': ('#27351f', .95, 0), 'blue': ('#33507f', .7, 0)}


def block(m, x, y, w, d, h, a, k, lit):
    m.box(k, x, y, -.3, w, d, .3 + h, a); gable(m, x, y, h, w, d, .10, a); c, s = math.cos(a), math.sin(a); n = max(2, round(w / .10))
    for f in range(2):
        for i in range(n): X = (i - (n - 1) / 2) * w / n; Y = -d / 2 - .006; m.box('glow' if (i * 3 + f * 5 + int(x * 40)) % 7 < lit else 'wood', x + c * X - s * Y, y + s * X + c * Y, .05 + f * h * .46, .045, .012, h * .22, a)
    m.box('stack', x + c * w * .38, y + s * w * .38, h + .03, .05, .06, .15, a)


def build(m):
    a = .16; c, s = math.cos(a), math.sin(a); R = lambda u, v: (u * c - v * s, u * s + v * c); m.beam('road', (*R(-1.05, -.02), -.03), (*R(1.0, -.02), -.03), .17, .045); m.beam('road', (*R(.18, .06), -.03), (*R(.30, .82), -.03), .10, .043)
    for u, w, h, k, l in ((-.80, .28, .24, 'wall', 2), (-.48, .30, .32, 'brick', 3), (-.14, .28, .27, 'wall', 1), (.50, .30, .34, 'brick', 2), (.82, .26, .25, 'wall', 2)): block(m, *R(u, .26), w, .22, h, a, k, l)
    for u, w, h, k, l in ((-.66, .30, .22, 'brick', 2), (-.30, .28, .27, 'wall', 3), (.08, .30, .22, 'brick', 1), (.44, .26, .25, 'wall', 2)): block(m, *R(u, -.34), w, .20, h, a, k, l)
    for u, v, w, h, k in ((-.40, .62, .26, .20, 'wall'), (.02, .66, .24, .22, 'brick'), (.56, .66, .28, .20, 'wall')): block(m, *R(u, v), w, .19, h, a, k, 1)
    x, y = R(.80, -.36); m.box('steel', x, y, -.3, .24, .20, .38, a); [m.box('steel', *R(.80 + i * .10, -.36 + j * .08), .08, .018, .018, .20, a) for i in (-1, 0, 1) for j in (-1, 1)]; m.box('blue', *R(.62, -.56), -.1, .16, .07, .17, a)
    for i in range(6): u = -.92 + i * .36; m.box('wood', *R(u, .10), 0, .016, .016, .36, a); m.box('wood', *R(u, .10), .30, .09, .014, .016, a)
    for u, v in ((-.98, .36), (-.95, -.40), (.32, .52), (1.0, .10), (-.2, -.62), (.3, -.60)): x, y = R(u, v); m.prism('hedge', poly(7, .075, 0, x, y), 0, .10, .9); m.prism('hedge', poly(7, .068, .3, x, y), .10, .17, .35)
