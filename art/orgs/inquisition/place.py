"""内壁上每样东西在哪，surfaces.py（贴图）和 hall.py（模型）读同一份。1 个单位 = 设计稿 100 像素；X 往右，Z 往上，画面中心是原点。"""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent
def plan(name):
    H = json.load(open(HERE / '_seats.json'))[name]; L, T, SW, SH = H['shot']; CX, CY = L + SW / 2, T + SH / 2; X = lambda x: (x - CX) / 100; Z = lambda y: (CY - y) / 100
    st = H['stairs']; HW, HH = SW / 200 + 1, SH / 200 + 1; POST = X(H['post']); tread = lambda k, x: Z(st['y'][k] + st['slope'] * (x * 100 + CX - st['at']))
    seams = [x for x in [POST + 1.02 + (i - 4) * 2.46 for i in range(-4, 14)] if abs(x) < HW]; near = max(x for x in seams if x < POST)          # 竖的模板缝；near 是铁柱左边那条
    lamp = X(H['seat']['圣徒卡门'][1]); door = [lamp + .56, lamp + 1.40, tread(0, lamp + .98) - .05, tread(0, lamp + .98) + 1.70]                    # PV 0:36 楼梯后面那扇门
    wx = near + .70; wz = tread(0, wx) + .62; slit = [wx - .13, wx + .13, wz + .34, wz + 1.66]                                                      # 一道窄窗，冷光从这里进来
    pipes = [(near - .56, 2.4 if name == 'wide' else 4.2, HH), (seams[-2] - .6, .25, HH) if name == 'wide' else (POST + 2.62, 2.1, HH)]          # 都从顶上下来，拐弯的地方躲开人的名字
    return dict(H=H, S=100., SW=SW, SH=SH, X=X, Z=Z, HW=HW, HH=HH, POST=POST, GY=Z(H['ground']), slope=st['slope'], stairs=st, tread=tread, seams=seams, lifts=[-HH + 1.7 + 3.3 * i for i in range(12) if -HH + 1.7 + 3.3 * i < HH], door=door, slit=slit, pipes=pipes)
