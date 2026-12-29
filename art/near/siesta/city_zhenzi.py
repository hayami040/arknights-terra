"""航道边的固定乡镇：六座矮房，一两点暖灯。书里只有一句话，没有画面，所以只搭成几间屋"""
from citykit import *
import math
MAT = {'wall': ('#b7a3a0', .85, 0), 'red': ('#95564e', .8, 0), 'grey': ('#6f6a80', .8, 0), 'white': ('#e2d9d6', .8, 0), 'glow': ('#ffc27a', .7, 2.0), 'yard': ('#6a5a5e', .9, 0)}


def gable(m, k, x, y, w, d, h, r, a):
    """人字顶的小屋，屋脊顺着长边"""
    ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z); m.box('wall', x, y, -.2, w, d, h + .2, a); W, D = w * .56, d * .60
    m.add(k, [T(-W, -D, h - .02), T(W, -D, h - .02), T(W, D, h - .02), T(-W, D, h - .02), T(-W, 0, h + r), T(W, 0, h + r)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)])


def build(m):
    for i, (x, y, w, d, h, a, k) in enumerate(((-.62, .28, .40, .26, .13, .30, 'red'), (-.10, .10, .34, .24, .12, .34, 'grey'), (.40, .34, .44, .26, .15, .26, 'red'), (.46, -.26, .30, .24, .11, .38, 'white'), (-.36, -.42, .38, .24, .12, .30, 'grey'), (.02, .66, .30, .22, .11, .32, 'white'))):
        gable(m, k, x, y, w, d, h, .10, a); i in (0, 2, 3, 4) and m.box('glow', x + math.sin(a) * d * .52, y - math.cos(a) * d * .52, .035, .07, .02, .05, a)
    m.box('yard', -.02, -.16, -.2, 1.1, .16, .212, .32)
