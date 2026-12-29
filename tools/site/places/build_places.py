"""把介绍和轮廓合成网页要的数据。介绍改了、近景重画了、哪座归次级势力变了，都重跑这一条。

用法（在项目文件夹里，只用系统自带的 python）：python3 -I tools/site/places/build_places.py [--out 别的文件夹]
第一次放进网页、或者加了一国以后，再跑一次 art/r.sh tools/site/build_org.py，它把有档案的国家登记到 site/data/places.json。
读：research/buildings/介绍/*.txt、_shapes.json（轮廓，build_shapes.py 出的）、归次级势力.txt（这些有自己的界面，不出档案）
出：site/data/places/<国>.json：{ name, places: [{ id, name, what, text: [段], lift, box, label, outline }] }
    lift 是靠近以后画面提亮几倍：近景里本来画得暗的几座才大于 1；
    box、label、outline 是近景图上的像素；label 是图上的名字，图上没标名的是 null。
"""
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve()
PROJECT = HERE.parents[3]
sys.path.insert(0, str(HERE.parent))
import texts  # noqa: E402

DATA = PROJECT / 'research/buildings'
OUT = pathlib.Path(sys.argv[2]).resolve() if '--out' in sys.argv else PROJECT / 'site/data/places'
NATIONS = ('aegir bolivar columbia higashi iberia kazdel kazimierz kjerag laterano leithanien minos rhodes '
           'rim-billiton sami sargon siesta siracusa ursus victoria yan').split()
UNIT = re.compile(r'(\d)(?=(?:万吨|平方公里|千米|公里|米))')       # 数字和量的单位之间加窄的不换行空格；年月日交给网页的自动空隙


def taken():
    """归次级势力的：一行一座，“国/代号”，# 后面是备注"""
    lines = (DATA / '归次级势力.txt').read_text().split('\n')
    return {line.split('#')[0].strip() for line in lines} - {''}


def lift(bright):
    """亮部不到六成的提一提，最多 1.45 倍；再多，暗处的笔触会发灰"""
    return round(min(1.45, max(1, .6 / bright)), 2)


def main():
    shapes, orgs = json.loads((DATA / '_shapes.json').read_text()), taken()
    known = {f'{nation}/{code}' for nation in shapes for code in shapes[nation]}
    if orgs - known:
        raise SystemExit(f'归次级势力.txt 里有认不得的：{orgs - known}')
    OUT.mkdir(parents=True, exist_ok=True)
    total = size = 0
    for nation in NATIONS:
        words = texts.read(DATA / f'介绍/{nation}.txt')
        own = json.loads((PROJECT / f'art/near/{nation}/nation.json').read_text())
        places = []
        for code, shape in shapes[nation].items():
            if not shape['name'] or f'{nation}/{code}' in orgs:
                continue
            if code not in words:
                raise SystemExit(f'{nation}/{code}（{shape["name"]}）没有介绍')
            places.append({
                'id': code, 'name': shape['name'], 'what': words[code]['what'],
                'text': [UNIT.sub('\\1\u202f', p) for p in words[code]['text']],
                'lift': lift(shape['bright']), **{key: shape[key] for key in ('box', 'label', 'outline')},
            })
        words_out = json.dumps({'name': own['name'], 'places': places}, ensure_ascii=False, separators=(',', ':'))
        (OUT / f'{nation}.json').write_text(words_out)
        total += len(places)
        size += len(words_out.encode())
    print(f'{len(NATIONS)} 国，{total} 份档案，另有 {len(orgs)} 座归次级势力，出在 {OUT}，共 {size / 1024:.0f} KB')


main()
