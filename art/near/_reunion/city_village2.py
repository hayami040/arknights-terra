"""第二处小村：和 city_village.py 同一套屋子，少几间。不标名字"""
from city_village import MAT, house
from citykit import *


def build(m):
    r = random.Random(21)
    for i, (x, y, w, l, a) in enumerate(((-.62, .20, .36, .24, .12), (-.10, .44, .40, .25, .02), (.52, .22, .36, .24, -.10), (-.30, -.28, .34, .22, -.05), (.34, -.34, .36, .24, .08))): house(m, x, y, w, l, a, i != 3)
    m.box('fire', .06, .02, -.02, .07, .07, .10, .4, .3)
    for x0, y0, n, sx in ((-.85, .72, 10, .20), (.75, .74, 8, .16)):
        for _ in range(n): h = r.uniform(.22, .42); m.prism('pine', poly(6, h * .28, 0, x0 + r.gauss(0, sx), y0 + r.gauss(0, .08)), -.1, h, .04)
