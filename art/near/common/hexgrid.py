"""六边形版图：每格六个角的地图坐标、每国的外轮廓。公式和 art/terra_comp.py 的 hexes() 一样，只多一个文件参数"""
import json, numpy as np
from terra_comp import borders


def hexes(f):
    j = json.load(open(f)); p = j['p']; own = {(a, b): n for a, b, n in j['cells']}; ang = np.deg2rad(np.arange(6) * 60 + 30)
    def pos(uv): q = uv @ np.array([[p[0], p[2]], [p[1], p[3]]]).T; return q / (1 + p[6] * q[:, :1] / 1000 + p[7] * q[:, 1:] / 1000) + np.array([p[4], p[5]])
    def corners(a, b, s=1.0): return pos(np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]) + np.stack([np.cos(ang), np.sin(ang)], -1) / np.sqrt(3) * s)
    def centre(a, b): return pos(np.array([[a + (b % 2) * .5, b * np.sqrt(3) / 2]]))[0]
    return own, corners, centre
