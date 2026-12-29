"""湿地东边的一小簇度假屋（5_190：湿地已经有几座旅游城镇）。没有画面，照察帕特的船壳屋顶搭四间。"""
import random
from xiaowu import *
MAT = HUT
def build(m): r = random.Random(21); hut(m, r, -.42, .30, .92, .46, .35, 1); hut(m, r, .52, .34, .80, .42, 2.75, 1); hut(m, r, .02, -.42, 1.0, .50, .08, 2); hut(m, r, .78, -.34, .60, .34, .9, 1, False)
