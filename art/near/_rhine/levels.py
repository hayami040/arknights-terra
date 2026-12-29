"""几档推近的镜头：都站在“近景镜头 → 最后停的镜头”那条直线上，每档离屋顶平面的高度按同一个倍数往下降。改这里的数，跑一遍就写好 view_1.json … view_5.json 和 end.json
用法：python3 art/near/_rhine/levels.py"""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; P = math.radians(43.5); COT, SIN = 1 / math.tan(P), math.sin(P)
PLANE = 10.8                                   # 顶层大白壳的高度：各档拿这张平面来对
END = dict(at=(320.09, 274.29, 10.80), h=2.35)   # 最后对着白壳上哪一点、离屋顶平面多高：画面里只剩白壳
N, LAST = 5, 4.9                               # 几档、最近一档离屋顶平面多高（再近就靠把最后一档放大）
RES = [.08, .06, .045, .035, .03]              # 地形每格多大：越近越细
if __name__ == '__main__':
    near = json.load(open(HERE.parent / 'columbia/nation.json'))['camera']; a = (near['target'][0], near['target'][1] + PLANE * COT, near['dist'] * SIN - PLANE); x, y, z = END['at']; b = (x, y - (z - PLANE) * COT, END['h'])
    def cam(h): t = (a[2] - h) / (a[2] - b[2]); X, Y = (a[i] + (b[i] - a[i]) * t for i in (0, 1)); return dict(target=[round(X, 3), round(Y - PLANE * COT, 3)], dist=round((h + PLANE) / SIN, 3), fov=near['fov'])
    for i in range(N):
        h = a[2] * (LAST / a[2]) ** ((i + 1) / N); c = cam(h); g = c['dist'] * SIN; w = 1.28 * g / SIN * math.tan(math.radians(near['fov'] / 2)) + 6; X, Y = c['target']; crop = [math.floor(X - w), math.floor(Y - w * .95 - 34), math.ceil(X + w), math.ceil(Y + w * .62 + 10)]          # 北边多留，山和塔的影子才照得进来
        json.dump(dict(camera=c, crop=crop, res=RES[i]), open(HERE / f'view_{i + 1}.json', 'w')); print(i + 1, '离屋顶', round(h, 1), c, crop, '每格', RES[i], '画面宽', round(1.249 * h, 1), '个地图单位')
    json.dump(dict(camera=cam(END['h'])), open(HERE / 'end.json', 'w')); print('终点', cam(END['h']))
