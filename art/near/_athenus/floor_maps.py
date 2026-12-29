"""小剧场圆台面的贴图：和网页壁画开场那一刻同一张石头，嵌着同一颗六角星和同心圆；外圈一环边石由 theatre.py 用真的石块铺。
写 out/near/_athenus/floor_colour.png、floor_bump.png、floor_height.npz 和 art/orgs/athenus/mural/floor.json。
用法：art/r.sh art/near/_athenus/floor_maps.py [--look 图.jpg]
摆法：壁画是 1440×900 设计像素；(720,450) 落在 push.json 的 end.at，画面往上 = 往北，一个设计像素 = s 个地图单位。
读 art/orgs/athenus/mural/：floor_inlay.png（白 = 嵌了暗石头；盖住设计像素 x -1080～2520、y -675～1575）、stone_colour.png、stone_height.png（四方连续，一张铺 640 设计像素，从 (0,0) 铺起）。"""
import json, math, pathlib, sys, numpy as np, cv2
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(HERE)); from sdf import Noise
OUT = ROOT / 'out/near/_athenus'; MURAL = ROOT / 'art/orgs/athenus/mural'; END = json.load(open(HERE / 'push.json'))['end']; FOV, PITCH, YAW = 46.5, 43.5, 0
S = 2 * END['h'] / math.sin(math.radians(PITCH)) * math.tan(math.radians(FOV / 2)) / 1440          # 停下时画面正中那一横行正好 1440 个设计像素
CENTRE = (386.665, 480.6375); R, RI, E, N = .700, .628, .73, 4096                                  # 圆台的圆心（地图坐标）、半径、边石的里沿；贴图盖住圆心两边各 E
OFF = (END['at'][0] - CENTRE[0], CENTRE[1] - END['at'][1])                                        # end.at 相对圆心（东、北）
u = ((np.arange(N) + .5) / N * 2 - 1) * E; X, Y = (q.astype(np.float32) for q in np.meshgrid(u, -u)); px, py = (X - OFF[0]) / S + 720, 450 - (Y - OFF[1]) / S; rad = np.hypot(X, Y)
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255; mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]; read = lambda n: cv2.imread(str(MURAL / n), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
inlay = read('floor_inlay.png')[..., 0]; h, w = inlay.shape; A = cv2.remap(inlay, ((px + 1080) / 3600 * w - .5).astype(np.float32), ((py + 675) / 2250 * h - .5).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).clip(0, 1) * np.clip((RI - .006 - rad) / .002, 0, 1)          # 边石上不嵌
def tile(im): k = im.shape[0] / 640; return cv2.remap(np.pad(im, ((8, 8), (8, 8)) + ((0, 0),) * (im.ndim - 2), mode='wrap'), (np.mod(px, 640) * k + 7.5).astype(np.float32), (np.mod(py, 640) * k + 7.5).astype(np.float32), cv2.INTER_LINEAR)
B, G = tile(read('stone_colour.png'))[..., ::-1], tile(read('stone_height.png'))
n1, n2 = Noise(21, 64), Noise(22, 64); f = lambda s, k, o, z=.5: s(X + 3, Y + 5, np.float32(z), k, o).astype(np.float32); big, mid, fine = f(n1, 1.7, 3), f(n2, 7, 4), f(n1, 38, 3, .3)
# 料子是网页开场那一刻“影子里的样子”，自带紫；先除掉这层色偏，换成浅石灰石的本色，影子让场景自己给
B = B / np.array([.503, .466, .503], np.float32) * np.array([.72, .69, .64], np.float32)
# 嵌的暗石头：颜色乘 0.60，边上约 1 设计像素的刻缝
m1 = S / (2 * E / N); seam = np.clip(np.hypot(cv2.Sobel(A, cv2.CV_32F, 1, 0), cv2.Sobel(A, cv2.CV_32F, 0, 1)) / 8 * 2 * 2.2, 0, 1)
B = B * (1 - .40 * A)[..., None] * (1 - .04 * seam)[..., None] * (1 + .028 * big)[..., None]; near = np.exp(-np.clip(RI - rad, 0, None) / .005); B = B * (1 - .10 * near)[..., None]; moss = near * np.clip(.1 + 1.1 * f(n1, 6, 4, .4), 0, 1); B = mix(B, hexc('#6c7048'), np.clip(moss, 0, .7))
H = .0011 * (G - .5) + .0010 * big + .0006 * mid - .0014 * A * np.clip(cv2.GaussianBlur(A, (0, 0), 3 * m1) * 1.3, 0, 1) - .0007 * seam - .0005 * A - .0016 * near          # 单位：地图单位
OUT.mkdir(parents=True, exist_ok=True); cv2.imwrite(str(OUT / 'floor_colour.png'), (np.clip(B, 0, 1)[..., ::-1] * 65535 + .5).astype(np.uint16)); np.savez(OUT / 'floor_height.npz', H=H.astype(np.float32)[::2, ::2], E=E, R=R, RI=RI); cv2.imwrite(str(OUT / 'floor_bump.png'), (np.clip((H + .02) / .025, 0, 1) * 65535).astype(np.uint16))
(MURAL / 'floor.json').write_text(json.dumps({'at': END['at'], 's': round(S, 9), 'yaw': YAW, 'pitch': PITCH, 'note': f'壁画平铺在圆台面上：设计像素 (px, py) 在地图上的位置是 x = at[0] + (px-720)*s，y = at[1] + (py-450)*s，高 = at[2]。地图的 y 往南为正，所以画面往下 = 靠近镜头。yaw 0 = 镜头朝正北，pitch 43.5 = 往下俯 43.5 度，横向张角 46.5 度。圆台圆心在设计像素 ({720 - OFF[0] / S:.1f}, {450 + OFF[1] / S:.1f})，半径 {R / S:.0f}；离圆心 {RI / S:.0f} 以内没有显眼的拼缝。'}, ensure_ascii=False, indent=1))
print('s', S, '圆台半径', R / S, '设计像素；圆心在', 720 - OFF[0] / S, 450 + OFF[1] / S, '高低', H[rad < RI].min(), H[rad < RI].max())
if '--look' in sys.argv: cv2.imwrite(sys.argv[sys.argv.index('--look') + 1], cv2.resize((np.clip(B, 0, 1)[..., ::-1] * 255).astype(np.uint8), (1200, 1200), interpolation=cv2.INTER_AREA))
