import numpy as np
from overlay import grad, hexc, mix
from thick import ramp, G
def colour(c):
    """整张都是水下：不分本国邻国，own 全部给 1"""
    l = np.clip(c.l * 1.15, 0, 1); return dict(land=grad(l, [(0, '#0c232b'), (.35, '#1c3e47'), (.7, '#3a7a8e'), (1, '#a8d8c8')]), own=np.ones((c.h, c.w), np.float32), light=l)
def water(c, C): return C, np.zeros((c.h, c.w), np.float32)
def air(c, C):
    """离城越远越沉进深青"""
    dd = np.hypot(c.mx - 740, c.my - 698) / c.S; f = np.clip(ramp(dd, 40, 150) * .75, 0, .9).astype(np.float32); return mix(C, hexc('#0c232b'), f), f * .3
