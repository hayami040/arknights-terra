"""换一个终点，不用重渲，直接在已经渲好的某一档上量最后那一刻有多少是同一种料子。
用法：art/r.sh art/near/_kawalerielki/end_check.py <第几档> <图宽> x y h [存图.png]"""
import math, pathlib, sys
import cv2, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / '_push'))
import push_lib as P
tag, width, x, y, h = sys.argv[1], int(sys.argv[2]), *map(float, sys.argv[3:6])
q = P.Push('kawalerielki'); z = q.plane; near = q.near_camera; start = near[2] * P.SIN - z
end = P.on_plane((x, y - z * P.COT, (h + z) / P.SIN, near[3]), z); own = P.on_plane(q.camera(tag), z)
image = cv2.imread(str(q.pictures(tag, width) / 'base.png')); k = 3200 / image.shape[1]
view = cv2.warpPerspective(image, P.to_view(own, end) @ np.diag([k, k, 1]), P.VIEW, flags=cv2.INTER_LINEAR)
if len(sys.argv) > 6: cv2.imwrite(sys.argv[6], view)
v = view.reshape(-1, 3)[:, ::-1] / 255; m = np.median(v, 0); print('终点', x, y, h, '中间色', np.round(m, 3), f'{(np.abs(v - m).max(-1) < .12).mean():.1%} 差不多；和底色 #101214 最多差', round(float(np.abs(m - np.array([.063, .071, .078])).max()), 3))
