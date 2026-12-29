"""推进的镜头数据：前两档是近景的城（web.sh 渲的），第三档就是首屏那座城的白天，由 art/orgs/nuova/town/layers.py 出图。
用法：art/r.sh art/near/_nuova/push_data.py [网页文件夹，默认 site]   转网页图、高度图，写 data/orgs/nuova_push.json
第三档的镜头照 push.json 的 end.at 和 town（离街面多高）：近景里的法院和新城的法院在画面上重合（一格地图 = 32.5 米）。
终点再近一成，正好是定稿那一框；第三档四周多渲了一圈，给 16:9 的窗口用。"""
import json, pathlib, subprocess, sys
import cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / 'art/near/_push')]
import push_lib as P
SITE = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'site'; IMG = SITE / 'orgs/nuova/img'; push = P.Push('nuova')
x, y, z = push.plan['end']['at']; stand = lambda h: {'target': [round(x, 4), round(y - z * P.COT, 4)], 'dist': round((h + z) / P.SIN, 4), 'fov': push.near_camera[3]}; (push.home / 'end.json').write_text(json.dumps({'camera': stand(push.plan['end']['h'])}))
kept = (ROOT / 'site/data/orgs/nuova_push.json').read_text(); subprocess.run([str(ROOT / 'art/r.sh'), str(ROOT / 'art/near/_push/data.py'), 'nuova'], check=True); data = json.loads((ROOT / 'site/data/orgs/nuova_push.json').read_text())
if SITE != ROOT / 'site': (ROOT / 'site/data/orgs/nuova_push.json').write_text(kept)
for tag in push.tags:
    for w in (1600, 2400, 3200): subprocess.run(['cwebp', '-quiet', '-q', '86', '-m', '6', '-sharp_yuv', '-resize', str(w), '0', str(push.pictures(tag) / 'base.png'), '-o', str(IMG / f'push-{tag}-{w}.webp')], check=True)
def depth(tag, name, size=(1600, 1000)):
    """高度图。共用的 build_depth.py 存 640×400，柱子边会出锯齿；这里存大些"""
    z = np.load(push.pictures(tag) / 'render.npz')['Position'][..., 2].astype(np.float32); ok = np.isfinite(z) & (np.abs(z) < 500); lo, hi = float(z[ok].min()), float(z[ok].max()); q = cv2.resize(np.where(ok, z, lo), size, interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(str(IMG / f'{name}.png'), np.clip(np.round((q - lo) / (hi - lo) * 255), 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9]); print(name, (IMG / f'{name}.png').stat().st_size // 1024, 'KB'); return {'file': f'orgs/nuova/img/{name}.png', 'range': [round(lo, 3), round(hi, 3)]}
data['nearDepth'] = depth(None, 'depth-0', (1600, 1000))
for i, tag in enumerate(push.tags): data['levels'][i]['depth'] = depth(tag, f'depth-{tag}', (1600, 1000) if tag == '1' else (2560, 1600))          # 最后那一档放得最大，高度图也要最细
data['levels'].append({'file': 'orgs/nuova/img/push-3', **stand(push.plan['town']), 'f': data['end']['f']}); (SITE / 'data/orgs/nuova_push.json').write_text(json.dumps(data, ensure_ascii=False, indent=1)); print('写好', SITE / 'data/orgs/nuova_push.json')
