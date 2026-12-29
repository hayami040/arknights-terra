"""东北那处小矿场，和 kuang1 同一套，换个摆法"""
from city_kuang1 import MAT, heap, headframe, gable
import random


def build(m):
    r = random.Random(9); headframe(m, .16, .10, 1.05, -.35); gable(m, 'wall', 'roof', -.34, .10, .40, .20, .14, .10, .2); m.box('glow', -.30, -.012, .05, .05, .01, .05, .2)
    for x, y, R, h in ((.58, .22, .28, .24), (.42, -.42, .32, .28), (-.30, -.42, .26, .18), (-.70, .34, .20, .16)): heap(m, r.choice(('heap', 'heap2')), x, y, R, h, r)
