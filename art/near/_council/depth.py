"""这一家自己的高度图，代替 tools/site/build_depth.py 出的那几张（第 3 到 6 档）。
共用的那份从山谷一直量到塔尖，256 级分下来，推到屋顶跟前时一级就是一道看得见的台阶，换图那零点几秒会拉丝。这里只量屋顶附近那一段（低于 LOW 的都当 LOW），图也加密一倍。
用法：art/r.sh art/near/_council/depth.py      跑过 build_depth.py council 以后都要再跑一次"""
import json, pathlib, subprocess
import cv2, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; D = ROOT / 'site/data/orgs'; LOW = {3: 4.4, 4: 5.4, 5: 6.2, 6: 6.8}; SIZE = (1280, 800)
push, entry = (json.loads((D / f'council_{n}.json').read_text()) for n in ('push', 'entry'))
for k, low in LOW.items():
    z = np.load(ROOT / f'out/near/_council/view_{k}/3200/render.npz')['Position'][..., 2].astype(np.float32); z = np.where(np.isfinite(z) & (np.abs(z) < 500), z, low); z = np.maximum(z, low); hi = float(z.max()); z = cv2.medianBlur(z, 5)          # 冰凌、枝梢这种一两个像素宽的不要，留着只会撕出碎边
    a = cv2.resize(z, SIZE, interpolation=cv2.INTER_NEAREST); cv2.imwrite(str(ROOT / f'site/orgs/council/img/depth-{k}.png'), np.clip(np.round((a - low) / (hi - low) * 255), 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    info = {'file': f'orgs/council/img/depth-{k}.png', 'range': [round(low, 3), round(hi, 3)]}; push['levels'][k - 1]['depth'] = entry['push']['levels'][k - 1]['depth'] = info; print(k, info['range'])
(D / 'council_push.json').write_text(json.dumps(push, ensure_ascii=False, indent=1)); (D / 'council_entry.json').write_text(json.dumps(entry, ensure_ascii=False, separators=(',', ':')))
subprocess.run([str(ROOT / 'art/r.sh'), str(ROOT / 'tools/site/build_org.py'), '--gather'], check=True)
