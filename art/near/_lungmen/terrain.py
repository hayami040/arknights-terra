"""炎国自己的地貌：江口补一道裂口；西边沙地的沙丘和风蚀岩；南边的梯田；树林。原样搬自 art/near/world_fine.py"""
import numpy as np


def before(g):
    """江口地砖上有一道细裂口，是拼接留下的，抹掉"""
    sq = g.blur(g.up('H'), 1.4); g.H = g.H + (sq - g.H) * np.exp(-(np.hypot((g.xx - 1020) / 7, (g.yy - 306) / 8)) ** 4) * (g.pl > .3) * g.ramp(g.d, 1.5, 4)


def shape(g):
    xx, yy, ramp, noise = g.xx, g.yy, g.ramp, g.noise
    sand = (1 - ramp(xx + (yy - 250) * .2 + noise(.05, 70, 3) * 4, 936, 966)) * ramp(yy, 206, 240) * (1 - ramp(yy, 300, 326)) * (1 - ramp(g.hill, .05, .3)) * ramp(g.d, 2, 6); g.dunes(sand); rock = g.rocks(sand)
    south = ramp(yy + noise(.04, 76, 3) * 6, 298, 316) * g.own * g.land; terr, pad, slp = g.terraces(south)
    green = np.clip(south + g.own * ramp(yy, 250, 290) * .35 + g.own * ramp(xx, 1070, 1092) * .5 + ramp(g.hill, .1, .3) * g.own * .4, 0, 1) * (1 - ramp(slp, .7, 1.2)); wood = g.trees(green, (1 - terr * .85, g.land, 1 - sand))
    return dict(sand=sand, rock=rock, terr=terr, pad=pad, wood=wood)
