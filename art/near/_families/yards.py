"""湖边小码头和林间伐木场。书 5_162：渔业、林业可观，一直在伐林造田。没有官方画面，只搭几间小屋、栈桥、原木垛"""
import math, random
from towns import MAT as T, hip
MAT = {**T, 'wood': ('#5a4634', .85, 0), 'log': ('#8a6a45', .8, 0), 'cut': ('#c2a070', .8, 0), 'boat': ('#5d666c', .7, 0), 'white': ('#b9b0a4', .7, 0)}


def shack(m, x, y, w, d, h, a=0, k='tile2'): m.box('plaster', x, y, -.3, w, d, h + .3, a); hip(m, k, x, y, h, w, d, a, 1., .02)


def pier(m, s=1):
    """s=1 栈桥朝西伸进湖里，-1 朝东。水面在城脚下一点"""
    r = random.Random(5 + s); [shack(m, s * x, y, .34, .24, .2, .1 * i, k) for i, (x, y, k) in enumerate(((.62, .34, 'tile2'), (.70, -.06, 'tile'), (.52, -.42, 'tile3')))]
    for y, l in ((.22, 1.05), (-.28, .8)): m.beam('wood', (s * .5, y, -.02), (s * (.5 - l), y + .08, -.02), .085, .05); [m.box('wood', s * (.4 - i * .24), y + .03 + (.05 if i % 2 else -.03), -.5, .035, .035, .56) for i in range(4)]
    for x, y, a in ((-.38, .40, .1), (-.30, .02, -.2), (-.12, -.44, .15)): m.box('boat', s * x, y, -.22, .27, .09, .13, a, .8); m.box('white', s * (x + .05), y, -.10, .08, .06, .08, a)
    m.box('glow', s * .52, .215, .05, .06, .02, .06)


def logs(m, seed):
    r = random.Random(seed); shack(m, -.62, .42, .36, .28, .2, .2, 'tile3')
    for x, y, n, a in ((-.05, .30, 5, .3), (.48, .05, 6, .3), (-.30, -.30, 4, .3)):
        for lv in range(3):
            for i in range(n - lv): o = (i - (n - lv - 1) / 2) * .075; m.beam('log' if (i + lv) % 3 else 'cut', (x - .26 * math.cos(a) - o * math.sin(a), y - .26 * math.sin(a) + o * math.cos(a), lv * .06), (x + .26 * math.cos(a) - o * math.sin(a), y + .26 * math.sin(a) + o * math.cos(a), lv * .06), .066, .056)
    for _ in range(16): x, y = r.uniform(-.85, .85), r.uniform(-.8, .7); m.box('cut', x, y, -.1, .055, .055, .15)          # 树桩
    m.box('white', .15, -.42, -.05, .26, .11, .14, .3); m.box('boat', .32, -.36, -.05, .09, .11, .11, .3)          # 运木头的卡车
