"""把渲染结果直接变成能看的图，几张竖着拼：art/r.sh art/near/peek.py 输出.jpg a.npz b.npz …"""
import sys, numpy as np, cv2
sys.path.insert(0, 'art'); from thick import srgb
cv2.imwrite(sys.argv[1], np.vstack([(np.clip(srgb((lambda c: c * 1.6 / (1 + c * .6))(np.maximum(np.load(f)['Combined'][..., 2::-1], 0))), 0, 1) * 255).astype(np.uint8) for f in sys.argv[2:]]))
