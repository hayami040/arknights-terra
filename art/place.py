"""人物站位的公用函数：地图坐标 → 画面坐标，读立绘。也能单独跑，快速看构图：R place.py 底图.jpg 渲染.npz 输出.jpg"""
import json, sys, pathlib, functools, numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).resolve().parent; RAW = HERE.parent / 'references/people/raw'
def layout(): return json.load(open(HERE / 'layout.json'))
class Map:
    def __init__(s, D, W=None): W = W or np.load(HERE.parent / 'out/world.npz'); s.H = W['H']; s.res, s.X0, s.Y0 = float(W['res']), float(W['X0']), float(W['Y0']); s.P = D['proj']; s.o = D['origin']; s.h, s.w = D['Depth'].shape
    def ground(s, x, y, r=1.2): k = s.res; j, i = int((x - s.X0) / k), int((y - s.Y0) / k); q = max(1, int(r / k)); return float(np.median(s.H[max(0, i - q):i + q, max(0, j - q):j + q]))
    def px(s, x, y, z=None): z = max(0, s.ground(x, y)) if z is None else z; v = s.P @ np.array([x - s.o[0], s.o[1] - y, z, 1.0]); return np.array([(v[0] / v[3] * .5 + .5) * s.w, (.5 - v[1] / v[3] * .5) * s.h, v[3]])
    def unit(s, x, y): """这一点上，一个地图单位有多少像素（按立着的牌子算，不缩短）"""; a = s.px(x, y); b = s.px(x + 1, y, max(0, s.ground(x, y))); return float(np.hypot(*(b - a)[:2]))
@functools.lru_cache(64)
def figure(name, crop=True): im = Image.open(RAW / f'立绘_{name}.png').convert('RGBA'); return im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()) if crop else im
def export(L):
    """裁好的小立绘，给 Blender 投影子用"""
    o = HERE.parent / 'out/people'; o.mkdir(exist_ok=True)
    for n, p in L['people'].items():
        if not (o / (n + '.png')).exists(): f = figure(p['img']); f.resize((round(f.width * 700 / f.height), 700)).save(o / (n + '.png'))
def stand(M, p):
    """返回（立绘, 左上角x, 左上角y, 脚底y, 深度）"""
    im = figure(p['img']); sd = p.get('side', [0, 1]); im = im.crop((round(im.width * sd[0]), 0, round(im.width * sd[1]), round(im.height * p.get('cut', 1)))); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()); x, y, d = M.px(*p['at']); hp = p['h'] * M.unit(*p['at']); f = p.get('foot', [.5, .985]); top = p.get('top', 0); k = hp / (im.height * (f[1] - top)); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    if p.get('flip'): im = im.transpose(Image.FLIP_LEFT_RIGHT); f = [1 - f[0], f[1]]
    return im, round(x - im.width * f[0]), round(y - im.height * f[1]), y, d
if __name__ == '__main__':
    L = layout(); D = np.load(sys.argv[2]); M = Map(D); bg = Image.open(sys.argv[1]).convert('RGB').resize((M.w, M.h)); S = {n: stand(M, p) for n, p in L['people'].items()}; dr = ImageDraw.Draw(bg)
    export(L)
    for a, b in L['ties']: (xa, ya, _), (xb, yb, _) = M.px(*L['people'][a]['at']), M.px(*L['people'][b]['at']); dr.line([(xa, ya), (xb, yb)], fill=(255, 240, 210), width=3)
    for n, (im, x, y, f, d) in sorted(S.items(), key=lambda t: -t[1][4]): bg.paste(im, (x, y), im); print(n, x, y, im.size)
    bg.save(sys.argv[3], quality=90)
