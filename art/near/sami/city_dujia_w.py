"""湿地西边的一小簇度假屋。没有画面，照察帕特的船壳屋顶搭三间。"""
import random
from xiaowu import *
MAT = HUT
def build(m): r = random.Random(27); hut(m, r, -.46, .22, .90, .46, .75, 1); hut(m, r, .46, .36, .82, .44, 2.95, 1, False); hut(m, r, .24, -.42, 1.0, .50, -.2, 2)
