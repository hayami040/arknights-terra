"""纸和布共用的：噪声、折痕、水渍。别的脚本 import 它（要先把本文件夹加进 sys.path）。长度都是图上的像素"""
import cv2, numpy as np
ramp = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1)
soft = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(ramp(a, b, v))
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def noise(h, w, size, o=3, seed=0, sx=1., sy=1.):
    r = np.random.default_rng(seed); t = np.zeros((h, w), np.float32); a = 1.
    for i in range(o): t += a * cv2.resize(r.normal(size=(max(4, int(h / size / sy) + 3), max(4, int(w / size / sx) + 3))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC); size /= 2; a *= .55
    return t / t.std()


def creases(h, w, items, seed=0, bend=5., broken=0.):
    """一道道折痕合成的高低。折痕两边各是一个斜面，在线上突然转向，离开一段就平了；所以打上光是一边亮一边暗，不是一条线。
    items：(x, y, 朝哪边 弧度, 多长, 斜面多宽, 多陡 正是凸负是凹)。返回高低，和只在线上的那道窄印"""
    T = np.zeros((h, w), np.float32); line = np.zeros((h, w), np.float32); wx, wy = noise(h, w, 420, 2, seed + 900) * bend, noise(h, w, 420, 2, seed + 901) * bend; fade = noise(h, w, 160, 2, seed + 902)          # broken：折痕断断续续的程度，纸上几乎不断
    for x, y, a, L, R, A in items:
        reach = L / 2 + R * 3; x0, x1, y0, y1 = int(max(0, x - reach)), int(min(w, x + reach)), int(max(0, y - reach)), int(min(h, y + reach))
        if x1 - x0 < 3 or y1 - y0 < 3: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); xx += wx[y0:y1, x0:x1] - x; yy += wy[y0:y1, x0:x1] - y; along = xx * np.cos(a) + yy * np.sin(a); d = np.sqrt((-xx * np.sin(a) + yy * np.cos(a)) ** 2 + .8); win = soft(1, .3, np.abs(along) / (L / 2)) * (1 - broken * ramp(.6, -1.2, fade[y0:y1, x0:x1])); T[y0:y1, x0:x1] += A * R * np.exp(-d / R) * win; line[y0:y1, x0:x1] += np.exp(-(d / 1.3) ** 2) * win * min(1, abs(A) * 6)
    return T, np.clip(line, 0, 1)


def slopes(T): return cv2.Sobel(np.float32(T), cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(np.float32(T), cv2.CV_32F, 0, 1, ksize=3) / 8


def tide(h, w, x, y, rx, ry, seed, rough=.34):
    """水渍：里头淡淡一片，干的时候脏东西都推到边上，所以外沿有一道细而清楚的线。返回 里头、外沿"""
    yy, xx = np.mgrid[:h, :w].astype(np.float32); d = np.hypot((xx - x) / rx, (yy - y) / ry) + rough * .35 * noise(h, w, max(rx, ry) * .8, 4, seed); inside = soft(1.0, .97, d); rim = np.exp(-np.maximum(1 - d, 0) / .035) * inside * ramp(-1.2, .8, noise(h, w, max(rx, ry) * .5, 2, seed + 1)); return inside, rim
