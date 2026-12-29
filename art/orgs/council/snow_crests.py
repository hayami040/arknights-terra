"""五枚家徽从 site/orgs/council/crests.js 取矢量，画成 2048 见方的黑白图（家徽外接直径 = 图边长），给 snow_ground.py 当印模。
用法：uv run --no-project --python 3.12 --with skia-python --with numpy python -I art/orgs/council/snow_crests.py      产物 out/orgs/council/snow/crests.npz"""
import json, pathlib, re, numpy as np, skia
ROOT = pathlib.Path(__file__).resolve().parents[3]; OUT = ROOT / 'out/orgs/council/snow'; N = 2048
C = json.loads(re.search(r'CRESTS\s*=\s*(\{.*\})', (ROOT / 'site/orgs/council/crests.js').read_text(), re.S)[1]); masks = {}
for key, c in C.items():
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{N}" height="{N}" viewBox="0 0 100 100"><g transform="translate({c["at"][0]} {c["at"][1]}) scale({c["scale"]})" fill="#fff">' + ''.join(f'<path d="{d}"/>' for d in c['paths']) + '</g></svg>'
    s = skia.Surface(N, N); g = s.getCanvas(); g.clear(skia.ColorBLACK); raw = svg.encode(); stream = skia.MemoryStream(raw, True); dom = skia.SVGDOM.MakeFromStream(stream); dom.render(g)
    masks[key] = s.makeImageSnapshot().toarray()[..., 0]; print(key, len(c['paths']), round(float(masks[key].mean() / 255), 3))
np.savez_compressed(OUT / 'crests.npz', **masks)
