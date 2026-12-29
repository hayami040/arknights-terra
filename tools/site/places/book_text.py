#!/usr/bin/env python3
"""把《大地巡旅》的识别文字整理成能读、能搜的样子：去掉坐标，按栏分开，每一栏从上到下连成段。
用法（在项目文件夹里）：python3 -I tools/site/places/book_text.py
出在 research/buildings/_book/<页>.txt，一页一份，栏和栏之间空一行。原文字一个不改（识别错的字也照旧）。只在本机参考，不外传。
"""
import pathlib

PROJECT = pathlib.Path(__file__).resolve().parents[3]
OCR = PROJECT / 'references/near/dadi-xunlv/ocr'
OUT = PROJECT / 'research/buildings/_book'


def columns(path):
    """一页 → 几栏，每栏是从上到下的若干行。左边缘挨着的（差不到 4.4% 页宽，段首缩进约 3%）算同一栏；书边的页码和章名另放"""
    lines = []
    for raw in path.read_text().split('\n'):
        spot, tab, text = raw.partition('\t')
        if tab and text.strip():
            x, y = map(float, spot.split(','))
            lines.append((x, y, text.strip()))
    margin = [line for line in lines if line[0] < .06 or line[0] > .955 or line[1] < .045]
    groups = []
    for line in sorted(line for line in lines if line not in margin):
        if groups and line[0] - groups[-1][-1][0] < .044:
            groups[-1].append(line)
        else:
            groups.append([line])
    return [[text for _, _, text in sorted(group, key=lambda line: line[1])] for group in [*groups, margin] if group]


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    pages = sorted(OCR.glob('*.txt'))
    for page in pages:
        (OUT / page.name).write_text('\n\n'.join('\n'.join(c) for c in columns(page)) + '\n')
    print(f'{len(pages)} 页，出在 {OUT.relative_to(PROJECT)}')
