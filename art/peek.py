"""把 npz 的渲染结果直接转成图看。用法：R peek.py 输入.npz 输出.jpg"""
import sys, numpy as np
from PIL import Image
D = np.load(sys.argv[1]); c = np.maximum(D['Combined'][..., :3], 0); c = c * (1 + c / 9) / (1 + c * .6); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-8) ** (1 / 2.4) - .055); Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2], quality=90)
