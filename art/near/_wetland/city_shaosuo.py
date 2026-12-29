"""萨乌边境的哨所：官方只画了空雪原，剪影上只留一棵枯树（FD-ST1）。脚下三截半埋的木桩，不编哨所的样子。"""
import random
from xiaowu import *
MAT = {'bark': ('#3a312b', .9, 0), 'wood': ('#6b5040', .85, 0), 'snow': ('#ccd3de', .95, 0)}
def build(m):
    r = random.Random(9); tube(m, 'bark', (0, 0, -.3), (.05, .02, .35), .13, .085, 8); tube(m, 'bark', (.05, .02, .35), (0, .04, .72), .085, .066, 8)
    for a, z in ((.5, .60), (2.5, .66), (1.5, .72), (4.0, .70), (5.4, .55)): branch(m, r, (.02, .03, z), (math.cos(a) * .9, math.sin(a) * .9, .75), .34, .050, 3)
    for i in range(5): a = i * 1.3 + .4; tube(m, 'bark', (.03 * math.cos(a), .03 * math.sin(a), .04), (.34 * math.cos(a), .34 * math.sin(a), -.12), .06, .02)
    for x, y, h in ((.66, -.34, .15), (.84, -.18, .10), (.52, -.52, .08)): m.box('wood', x, y, -.3, .045, .045, .3 + h, .3, .8)
