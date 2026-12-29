"""近景上一座建筑的外轮廓：指到它时描的那圈亮边，也是点得到的范围。从近景的渲染里按编号认出它，填洞、抹平树尖和被挡掉的小缺口。
用法（在项目文件夹里）：
  art/r.sh tools/site/outline.py <国> <城的代号> [--look 图.png] [--close 25] [--soft 3.2]      打出一座的路径
  art/r.sh tools/site/outline.py <国> --all [--look 图.png]                                     这一国每一座，打成一份 JSON：{ 代号: { name, outline, box, label } }
城的代号是 art/near/<国>/nation.json 里 cities、hamlets 的键。坐标是近景图上的像素（3200×2000）。
box 是轮廓的外框，label 是图上写的那个名字的框（没写名字的是 null）。--look 把描的边画在近景图上。
描得太碎就把 --close 加大（多宽的缝算连着），边太毛就把 --soft 加大。"""
import json
import pathlib
import sys

import cv2
import numpy as np

PROJECT = pathlib.Path(__file__).resolve().parents[2]


def ellipse(size):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))


def solid(mask):
    """填洞，只留最大的一块"""
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    edge = cv2.findContours((labels == 1 + stats[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]
    filled = np.zeros(mask.shape, np.uint8)
    cv2.drawContours(filled, edge, -1, 1, -1)
    return filled > 0


def trace(mask, close=25, soft=3.2, tolerance=.9):
    """一座建筑占的像素 → 'M…L…Z'，图上像素"""
    joined = solid(cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, ellipse(close)) > 0)
    smooth = solid(cv2.GaussianBlur(joined.astype(np.float32), (0, 0), soft) > .5)
    edge = max(cv2.findContours(smooth.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    points = cv2.approxPolyDP(edge, tolerance, True)[:, 0] + .5
    return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in points) + 'Z'


class Buildings:
    """一国近景上的建筑"""

    def __init__(self, place):
        self.place = place
        self.nation = json.loads((PROJECT / f'art/near/{place}/nation.json').read_text())
        self.known = {**self.nation['cities'], **self.nation.get('hamlets', {})}
        # 和 art/near/common/scene.py 的 INDEX 同一个算法
        self.index = {**{n: 10 + i for i, n in enumerate(self.nation['cities'])}, **{n: 20 + i for i, n in enumerate(self.nation.get('hamlets', {}))}}
        render = np.load(PROJECT / f'out/near/{place}/3200/render.npz')
        self.pixels = np.round(render['Object Index']).astype(int)
        boxes = json.loads((PROJECT / f'out/near/{place}/boxes.json').read_text())['box']
        self.labels = {b['name']: b['box'] for b in boxes if b['kind'] == '城名'}

    def code_of(self, name):
        """中文名 → 代号；给的就是代号也行"""
        if name in self.known:
            return name
        return next((code for code, city in self.known.items() if city.get('name') == name), None)

    def outline(self, code, **options):
        mask = self.pixels == self.index[code]
        return trace(mask, **options) if mask.sum() > 60 else None

    def label(self, code):
        return self.labels.get(self.known[code].get('name'))


def box_of(outline):
    points = np.array([[float(v) for v in p.split()] for p in outline[1:-1].split('L')])
    return [round(float(v)) for v in (*points.min(0), *points.max(0))]


def main():
    args = sys.argv[1:]
    options = {}
    for name in ('--look', '--close', '--soft'):
        if name in args:
            at = args.index(name)
            options[name[2:]] = args[at + 1]
            del args[at:at + 2]
    if len(args) != 2:
        raise SystemExit(__doc__)
    look = options.pop('look', None)
    options = {k: int(v) if k == 'close' else float(v) for k, v in options.items()}
    buildings = Buildings(args[0])
    codes = list(buildings.known) if args[1] == '--all' else [buildings.code_of(args[1])]
    if None in codes:
        raise SystemExit(f'{args[0]} 近景上没有 {args[1]}，有：{"、".join(buildings.known)}')
    result = {}
    for code in codes:
        outline = buildings.outline(code, **options)
        if outline:
            result[code] = {'name': buildings.known[code].get('name'), 'outline': outline, 'box': box_of(outline), 'label': buildings.label(code)}
    if not result:
        raise SystemExit('近景渲染里看不到它')
    if look:
        image = cv2.imread(str(PROJECT / f'out/near/{args[0]}/final.png'))
        for item in result.values():
            points = np.array([[float(v) for v in p.split()] for p in item['outline'][1:-1].split('L')]).round().astype(np.int32)
            cv2.polylines(image, [points], True, (0, 220, 255), 3, cv2.LINE_AA)
        cv2.imwrite(look, image)
    print(json.dumps(result, ensure_ascii=False) if args[1] == '--all' else result[codes[0]]['outline'])


if __name__ == '__main__':
    main()
