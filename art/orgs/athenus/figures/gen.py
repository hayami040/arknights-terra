"""重做：sh art/r.sh art/orgs/athenus/figures/gen.py   →  figures.js 和总览图"""
import sys, os, json, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import resvg_py
from io import BytesIO
from PIL import Image
OUT = os.path.join(HERE, '../../../../docs/次级势力/雅赛努斯/_tmp/figures'); os.makedirs(OUT, exist_ok=True)
ORDER = '帕拉斯 缇缇 摆渡人 佩里安德洛斯 调香师 里底娅 行铃 卡珊卓拉 吕刻伊昂 赫卡德墨'.split()
CLAY, BLACK, CUT, RED = '#c98a55', '#231a16', '#dba673', '#8f2f22'

def svg(f, w):
    cut = ''.join(f'<path d="{d}" fill="none" stroke="{CUT}" stroke-width="{s}" stroke-linejoin="miter"/>' for s, d in f['cut'])
    red = f'<path d="{f["red"]}" fill="{RED}" fill-rule="evenodd"/>' if f['red'] else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{w*250/440}" viewBox="0 0 440 250"><rect width="440" height="250" fill="{CLAY}"/><path d="{f["black"]}" fill="{BLACK}" fill-rule="evenodd"/>{red}{cut}</svg>'

def png(f, w):
    b = resvg_py.svg_to_bytes(svg_string=svg(f, w), width=w)
    return Image.open(BytesIO(bytes(b))).convert('RGB')

if __name__ == '__main__':
    figs = {}
    for m in ('draw_a', 'draw_b'):
        try: figs.update(importlib.import_module(m).ALL)
        except ModuleNotFoundError as e:
            if m not in str(e): raise
    only = [a for a in sys.argv[1:] if a in ORDER]
    done = {}
    for n in ORDER:
        if n not in figs or (only and n not in only): continue
        d, b = figs[n]().out(); done[n] = d
        w = b[2] - b[0]; ok = b[0] >= 5.9 and b[2] <= 434.1 and b[1] >= 5.9 and abs(b[3] - 238) < .3 and 340 <= w <= 428.2
        print(n, '框', [round(v, 1) for v in b], '宽', round(w), '刻线', len(d['cut']), '黑块', d['black'].count('M'), '字节', len(json.dumps(d, ensure_ascii=False)), '' if ok else '<<< 越界')
        png(d, 1320).save(os.path.join(OUT, f'{n}.png'))
    if not only:
        with open(os.path.join(HERE, 'figures.js'), 'w') as o:
            o.write('// 十个人陶片背面的黑像画。由 gen.py 生成，不要手改；画布 440×250，地平线 y=238。\n// black 按 evenodd 填；cut 每项 [线宽, 路径]，平头描边；red 盖在黑釉上、刻线下。\nexport const FIGURES = {\n')
            for n, d in done.items(): o.write(f'  {n}: {json.dumps(d, ensure_ascii=False)},\n')
            o.write('}\n')
        for w, cols, name in ((880, 2, '总览.png'), (440, 5, '总览_440.png'), (220, 5, '总览_220.png')):
            g = 8; h = w * 250 // 440; ims = [png(d, w) for d in done.values()]; rows = -(-len(ims) // cols)
            s = Image.new('RGB', (cols * w + (cols + 1) * g, rows * h + (rows + 1) * g), '#6d4325')
            for i, im in enumerate(ims): s.paste(im, (g + i % cols * (w + g), g + i // cols * (h + g)))
            s.save(os.path.join(OUT, name))
