"""把镜头、谁站在哪、光柱从哪落下写成网页用的 site/orgs/acahualla/scene.js。改过 world.py、seats.json、seats_tall.json 以后跑：art/r.sh art/orgs/acahualla/forest/scene_data.py"""
import json, pathlib, sys, numpy as np; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); out = {}
for view in ('wide', 'tall'):
    sys.argv = ['x', '--view', view]; sys.modules.pop('world', None); import world as w; r = lambda *v: [round(float(q), 2) for q in v]; seats = json.loads((HERE / ('seats.json' if view == 'wide' else 'seats_tall.json')).read_text()); k = w.F / w.WIDE_['F']; rays, flags = [], {}
    for key in ('gwill', 'flint', 'senran', 'inam', 'durin'):
        cx, cy, a, b = w.SEAT[key]; z = float(w.land(np.array([float(cx)]), np.array([float(cy)]))[0]); s = np.array([-.613, .326, .719]) * cy * .55; u0, v0 = w.px(cx, cy, z); u1, v1 = w.px(cx + s[0], cy + s[1], z + s[2]); d = np.array([u1 - u0, v1 - v0]); L = np.hypot(*d); rays.append(r(u0, v0, *(d / L), L, w.F * a / cy * .92)); x, d_, zt, fw, fh = w.flag_at(key); m = w.F / d_; u, v = w.px(x, d_, zt); flags[key] = r(u, v, fw * m, fh * m)
    lx, ly = w.px(16 + 790 * 0, 366); lx, ly = w.px((790 - 720) * 366 / w.WIDE_['F'], 366, w.WIDE_['CAM'] - (600 - w.WIDE_['HOR']) * 366 / w.WIDE_['F'])
    out[view] = dict(size=[w.W, w.H], frame=list(w.OVER), lens=r(w.F, w.CAM, w.HOR, w.CX), air=w.HOR - w.OVER[1] + 40, lip=r(lx, ly, k), rays=rays, flags=flags, **seats)
(HERE.parents[3] / 'site/orgs/acahualla/scene.js').write_text('// 镜头、五拨人的旗和人站在哪，art/orgs/acahualla/forest/scene_data.py 写的，不手改。都是设计稿像素\n// frame 是底图盖住的范围，lens 是焦距、镜头多高、地平线、正前方；lip 是瀑布口在哪、比横窗小几成；rays 每处光柱的脚、朝向、长、宽；flags 每面旗顶边正中、宽、高\nexport const SCENE = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n'); print('写好了', {v: q['flags'] for v, q in out.items()})
