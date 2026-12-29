"""旧模型和官方图上下并排：art/r.sh art/near/oldlook.py 输出.jpg"""
import sys, pathlib, numpy as np, cv2
sys.path.insert(0, 'art'); from thick import srgb
R = pathlib.Path('.'); P = dict(baizao='references/near/yan/Avg_70_i11.png', yumen='references/near/yan/Avg_35_i01.png', dahuang='references/near/yan/Avg_47_i03.png', shangshu='references/near/yan/Avg_25_i09.png', longmen='references/official/bg/Avg_bg_bg_lungmen_n.png'); row = []
for n, f in P.items():
    c = np.maximum(np.load(f'out/near/old/{n}.npz')['Combined'][..., 2::-1], 0); a = (np.clip(srgb(c * 1.4 / (1 + c * .6)), 0, 1) * 255).astype(np.uint8); b = cv2.imread(f); a = cv2.resize(a, (640, 400), interpolation=cv2.INTER_AREA); s = max(640 / b.shape[1], 400 / b.shape[0]); b = cv2.resize(b, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); y, x = (b.shape[0] - 400) // 2, (b.shape[1] - 640) // 2; row.append(np.vstack([b[y:y + 400, x:x + 640], a]))
cv2.imwrite(sys.argv[1], np.vstack([np.hstack(row[:3]), np.hstack(row[3:] + [np.zeros_like(row[0])])]))
