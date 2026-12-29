"""灯光图合成一整张画面的算式。网页的 hall.js 里是同一份，改要两边一起改；export.py 用它出没有显卡画布时的现成图和预览。"""
import numpy as np
W_ = np.array([.3, .59, .11]); PEAK, BASE = 1.75, .5
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def light(g, w):
    """一盏灯照出来的光。w 是它这时的亮度：烧足了，近处粉白、远处紫下去；只剩火种，是暗红的"""
    e = g * w; k = step(np.log(.012), np.log(1.1), np.log(np.maximum(e, 1e-5)))[..., None]; full = (1 - k) * np.array([.66, .52, 1.10]) + k * np.array([1.19, .78, 1.00]); low = np.array([1.75, .56, .54]); t = np.clip((w - .10) / .5, 0, 1)
    return e[..., None] * ((1 - t) * low + t * full)
def tone(c, exposure=1.):
    c = c * exposure; raw = (c @ W_)[..., None]; c = c * 1.72 * raw / (raw + .055); lum = c @ W_; k = (1 - np.exp(-lum * 1.5)) / np.maximum(lum, 1e-5); d = c * k[..., None]; over = np.clip((lum - .9) / 3.4, 0, 1)[..., None]; d = d + (np.array([1., .95, .98]) - d) * over; d = np.clip(d, 0, 1); return (d ** (1 / 2.1)) * (.92 + .08 * d)
