"""渲好的金属件转成 webp，由 file_metal.sh 调用。图边上还剩一点匀的影子，会露出方框，减掉"""
import pathlib
import numpy as np
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[3]
for n in ('clip', 'pen'):
    f = R/f'site/orgs/landship/img/file-{n}.webp'; a = np.asarray(Image.open(R/f'out/orgs/landship/file-{n}.png')).astype(np.float32)/255; h, w = a.shape[:2]; A = a[..., 3]
    yy, xx = np.mgrid[:h, :w]; rim = np.clip(np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy))/(w*.14), 0, 1); shade = a[..., :3].max(2) < .06          # 影子是黑的，金属不是
    haze = np.median(np.r_[A[0], A[-1], A[:, 0], A[:, -1]]); B = np.where(shade, np.clip((A-haze)/(1-haze), 0, 1)*rim*rim*(3-2*rim), A); m = Image.fromarray((np.dstack([a[..., :3], B])*255+.5).astype(np.uint8)); m.save(f, quality=90, alpha_quality=92, method=6); print(n, m.size, f'{haze:.3f}', f.stat().st_size//1024, 'KB')
