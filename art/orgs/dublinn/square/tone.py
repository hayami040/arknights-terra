"""把渲出来的 .exr 变成屏幕上的颜色：layers.py、flames.py 都用这几条，保证静帧和网页一致"""
import cv2, numpy as np, OpenEXR
INK = np.float32([17, 21, 21]) / 255
def read(f):
    c = OpenEXR.File(f, separate_channels=True).channels(); k = {n.split('.')[-1]: n for n in c}; return np.maximum(np.stack([c[k[i]].pixels for i in 'RGB'], -1).astype(np.float32), 0)
def screen(x, gain=1., knee=.55):
    """线性的光 → 屏幕上的值。亮过头的往白里收，不硬切，紫的不掉色"""
    x = x * gain; m = x.max(-1, keepdims=True); k = np.where(m > knee, knee + (1 - knee) * (1 - np.exp(-(m - knee) / (1 - knee))), m); y = x * k / np.maximum(m, 1e-6); w = np.clip((m - 1.1) / 5, 0, .75); y = y * (1 - w) + k * w; return np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-8) ** (1 / 2.4) - .055)
def blur(a, r):
    s = max(1, int(r / 6)); b = cv2.resize(a, None, fx=1 / s, fy=1 / s, interpolation=cv2.INTER_AREA) if s > 1 else a; b = cv2.GaussianBlur(b, (0, 0), r / s); return cv2.resize(b, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR) if s > 1 else b
def glow(f, S, bone=None):
    """火外面那圈光晕。f 线性的火，S 每个画布单位几像素，bone 骨架的遮罩：光晕少罩在骨头上，钢才黑得下去"""
    h = np.minimum(f, 6); g = blur(h, 5 * S) * .10 + blur(h, 20 * S) * .085 + blur(h, 70 * S) * np.float32([.070, .060, .100]); return f + g * (1 if bone is None else 1 - .86 * bone)
