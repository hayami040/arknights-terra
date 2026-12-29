"""叙拉古林子里的小移动城镇和红云的木屋。书 2_014：叙拉古分布着各种小型的“移动城镇”；2_015 的结构图：直边厚平台，上面盖房，侧面露出下层，底下是履带。没有官方画面，所以只有几十间屋、一个小塔、不写名字。
瓦顶的坡做得缓（12 到 14 度）：太阳高 17 度从背后来，坡再陡，朝镜头的一面就全黑，红看不见。沃尔西尼、蒙特卢佩的瓦照这里的颜色和坡度。"""
import math, random
MAT = {'tile': ('#8f3820', .55, 0), 'tile2': ('#7a3524', .6, 0), 'tile3': ('#6f5a45', .6, 0), 'plaster': ('#a89c90', .8, 0), 'deck': ('#77736e', .75, 0), 'edge': ('#a29c94', .7, 0), 'low': ('#34363a', .8, 0), 'track': ('#232426', .9, 0), 'glow': ('#ef973f', .7, 2.0)}
PITCH = .24          # 屋脊高 ÷ 半个进深，约 13.5 度


def hip(m, k, x, y, z, w, d, a=0, ridge=None, over=.012, pitch=PITCH):
    """四坡或两坡的缓瓦顶。脊沿长边；ridge 是脊长占长边的比例，1 就是两坡（山墙到顶）"""
    if d > w: w, d, a = d, w, a + math.pi / 2
    W, D = w / 2 + over, d / 2 + over; r = W * (ridge if ridge is not None else max(.12, 1 - d / w * .9)); h = D * pitch; ca, sa = math.cos(a), math.sin(a); T = lambda X, Y, Z: (x + ca * X - sa * Y, y + sa * X + ca * Y, Z)
    m.add(k, [T(-W, -D, z), T(W, -D, z), T(W, D, z), T(-W, D, z), T(-r, 0, z + h), T(r, 0, z + h)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)]); return h


def house(m, r, x, y, z, w, d, h, a=0, roof=None):
    """灰泥墙露一条边，上面压缓瓦顶"""
    m.box('plaster', x, y, z, w, d, h, a); hip(m, roof or r.choices(('tile', 'tile2', 'tile3'), (68, 24, 8))[0], x, y, z + h, w, d, a, 1. if r.random() < .5 else None)


def slab(m, x, y, w, d, top=.34):
    """一块地块：履带、下层竖肋、两道边沿"""
    n = max(2, round(w / .32))
    for i in range(n):
        for s in (-1, 1): m.box('track', x - w / 2 + (i + .5) * w / n, y + s * (d / 2 - .10), -.3, w / n * .68, .20, .38)
    m.box('low', x, y, .04, w - .06, d - .06, top - .12); m.box('edge', x, y, top - .10, w, d, .05); m.box('deck', x, y, top - .05, w - .03, d - .03, .05); q = max(3, round(w / .13))
    for i in range(q): m.box('edge', x - w / 2 + (i + .5) * w / q, y - d / 2 + .035, .08, .035, .03, top - .17)


def town(m, seed):
    r = random.Random(seed); two = seed % 2; P = [(-.42, .05, .92, 1.16), (.47, -.08, .82, 1.02)] if two else [(0, 0, 1.56, 1.12)]; tw = (.62, .28) if two else (-.45, .34)
    for x, y, w, d in P:
        slab(m, x, y, w, d); nx, ny = max(2, round(w / .27)), max(2, round(d / .235)); sx, sy = (w - .08) / nx, (d - .08) / ny; ln = r.randrange(1, nx)
        for i in range(nx):
            for j in range(ny):
                u, v = x - w / 2 + .04 + (i + .5) * sx, y - d / 2 + .04 + (j + .5) * sy
                if math.hypot(u - tw[0], v - tw[1]) < .15 or r.random() < .06: continue
                house(m, r, u + (.012 if i >= ln else -.012), v, .34, sx * r.uniform(.82, .96), sy * r.uniform(.68, .84), r.uniform(.08, .17))
                if r.random() < .22: m.box('glow', u, v - sy * .43, .37, .035, .012, .04)
    m.box('plaster', *tw, .34, .15, .15, .52); hip(m, 'tile2', *tw, .86, .15, .15, 0, .1, .02, .5)


def hut(m):
    """红云的小屋：密林里一间木屋，一扇亮窗"""
    m.box('low', 0, 0, -.3, 1.3, 1.0, .72); hip(m, 'tile3', 0, 0, .42, 1.3, 1.0, 0, 1., .12, .5); m.box('plaster', .38, .1, .4, .16, .16, .5); m.box('glow', -.1, -.51, .1, .26, .03, .2)
