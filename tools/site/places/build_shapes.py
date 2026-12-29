"""二十国近景上每座城、每处小地方的轮廓和框，从近景自己的渲染里取（每座城有自己的编号）。近景重画过才要重跑。
用法（在项目文件夹里）：art/r.sh tools/site/places/build_shapes.py [国 …]
出在 research/buildings/_shapes.json：国 → 代号 → {name, box, outline, label, bright}，都是 3200×2000 图上的像素；label 是图上的名字，没标名的是 null；
bright 是这座建筑在画里有多亮（0～1，亮的那四分之一的平均），档案里靠它决定要不要提亮。
"""
import json
import pathlib
import sys

import cv2
import numpy as np

PROJECT = pathlib.Path(__file__).resolve().parents[3]
OUT = PROJECT / 'research/buildings/_shapes.json'
NATIONS = ('aegir bolivar columbia higashi iberia kazdel kazimierz kjerag laterano leithanien minos rhodes '
           'rim-billiton sami sargon siesta siracusa ursus victoria yan').split()


def outline_of(mask):
    """一座城的像素 → 一圈平滑的外框。先把零碎补成一整块，再往外让两像素，描亮边时不压着墙"""
    grow = max(9, int(np.sqrt(mask.sum()) / 14)) | 1
    solid = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow, grow)))
    solid = cv2.dilate(solid, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    solid = (cv2.GaussianBlur(solid * 255, (0, 0), 2.2) > 127).astype(np.uint8)
    found, _ = cv2.findContours(solid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    most = max(cv2.contourArea(c) for c in found)
    keep = [cv2.approxPolyDP(c, 1.3, True)[:, 0] for c in found if cv2.contourArea(c) > most * .06]
    path = ''.join('M' + 'L'.join(f'{x} {y}' for x, y in c) + 'Z' for c in keep)
    points = np.concatenate(keep)
    return path, [int(v) for v in (*points.min(0), *points.max(0))]


def main():
    result = json.loads(OUT.read_text()) if OUT.is_file() else {}
    for nation in sys.argv[1:] or NATIONS:
        own = json.loads((PROJECT / f'art/near/{nation}/nation.json').read_text())
        boxes = json.loads((PROJECT / f'out/near/{nation}/boxes.json').read_text())['box']
        labels = {b['id']: b['box'] for b in boxes if b['kind'] == '城名'}
        base = cv2.cvtColor(cv2.imread(str(PROJECT / f'out/near/{nation}/base.png')), cv2.COLOR_BGR2GRAY) / 255
        index = np.round(np.load(PROJECT / f'out/near/{nation}/3200/render.npz')['Object Index']).astype(int)
        result[nation] = {}
        for start, kind in ((10, 'cities'), (20, 'hamlets')):
            for i, (code, place) in enumerate(own.get(kind, {}).items()):
                mask = (index == start + i).astype(np.uint8)
                if mask.sum() < 60:
                    print(f'注意：{nation} {code} 在画面上看不见（{mask.sum()} 像素）')
                    continue
                path, box = outline_of(mask)
                result[nation][code] = {'name': place.get('name'), 'box': box, 'label': labels.get(code), 'outline': path,
                                        'bright': round(float(np.sort(base[mask > 0])[-(int(mask.sum()) // 4):].mean()), 3)}
        print(nation, len(result[nation]), '处')
    OUT.write_text(json.dumps(result, ensure_ascii=False))
    print('出在', OUT.relative_to(PROJECT), f'{OUT.stat().st_size / 1024:.0f} KB')


main()
