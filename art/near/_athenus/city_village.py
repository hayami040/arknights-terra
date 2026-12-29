"""城外的红瓦小村（书 5_185：每座城外都有归它管的城镇和村庄）。没有专属画面，只是几间屋、几棵尖柏"""
import random, math
from huts import *


def village(m, seed, n=20, a=.1, size=(.17, .27)):
    r = random.Random(seed)
    for x, y, w, d, q in lanes(r, n, .86, a, .05, .30, lambda x, y: math.hypot(x - .05, y) > .16, size): hut(m, r, x, y, w, d, r.choice((.15, .17, .21, .26)), q)
    for _ in range(7): b = r.uniform(0, 6.28); cypress(m, .98 * math.cos(b), .92 * math.sin(b), r.uniform(.36, .56), .06)
    for _ in range(4): b = r.uniform(0, 6.28); tree(m, r, 1.05 * math.cos(b), .98 * math.sin(b), .10)


def build(m): village(m, 4)
