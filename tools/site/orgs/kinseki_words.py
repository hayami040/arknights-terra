"""标题和名字那套又窄又高的字：把兰亭黑特黑的字形转成矢量，写 site/orgs/kinseki/words.js。换一台没有这个字体的电脑也不走样。
用法：uv run --no-project --python 3.12 --with fonttools python -I tools/site/orgs/kinseki_words.py"""
import json, pathlib, subprocess
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
ROOT = pathlib.Path(__file__).resolve().parents[3]; TALL = 1.2            # 竖着拉高多少，照宣传片的字
path = subprocess.run(['fc-list', ':family=Lantinghei SC', 'file'], capture_output=True, text=True).stdout.split(':')[0].strip()
font = next(f for f in TTCollection(path).fonts if f['name'].getDebugName(6) == 'FZLTTHK--GBK1-0'); glyphs, cmap, unit = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm
plan = json.loads((ROOT / 'tools/site/orgs/kinseki.json').read_text()); words = [s['name'] for s in plan['sections'].values()] + [s['head'] for s in plan['sections'].values() if s.get('head')] + list(plan['members'])
def lay(lines):
    """几行字居中摞起来，返回 [宽, 高, path]，一个字宽 100"""
    k = 100 / unit; out, wide = [], max(len(l) for l in lines); y = 0; box = [1e9, 1e9, -1e9, -1e9]
    for line in lines:
        x = (wide - len(line)) * 50
        for c in line:
            g = glyphs[cmap[ord(c)]]; t = (k, 0, 0, -k * TALL, x, y + 88 * TALL); pen = SVGPathPen(glyphs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')); g.draw(TransformPen(pen, t)); out.append(pen.getCommands()); b = BoundsPen(glyphs); g.draw(TransformPen(b, t))
            if b.bounds: box = [min(box[0], b.bounds[0]), min(box[1], b.bounds[1]), max(box[2], b.bounds[2]), max(box[3], b.bounds[3])]
            x += 100
        y += 104 * TALL
    return {'box': [round(box[0], 1), round(box[1], 1), round(box[2] - box[0], 1), round(box[3] - box[1], 1)], 'd': ''.join(out)}
data = {w: lay([w]) for w in words}; data.update({w + '/': lay([w.split('·')[0] + '·', w.split('·')[1]]) for w in words if '·' in w})          # 名字里有间隔号的，另备一份折成两行的
f = ROOT / 'site/orgs/kinseki/words.js'; f.write_text('// 标题和名字的字形，tools/site/orgs/kinseki_words.py 出的，不手改。box 是 [左, 上, 宽, 高]，一个字约 100 宽；名字后面带 / 的是折成两行的\nexport const WORDS = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'); print(len(data), '个词，', f.stat().st_size, '字节')
