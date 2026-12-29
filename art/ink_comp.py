"""手稿整张：纸 → 压在底下的朱红大字和平涂色块 → 墨线地形 → 关系线（马克笔）→ 墨线加平涂的人。
用法：R ink_comp.py 渲染.npz 输出.png [--nopeople]"""
import sys, time, pathlib, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import place, ink, lettering
from thick import load, lum, ramp, G, srgb
from thick_comp import hexc, mix, fbm, curve, stroke

PAPER, INK, RED, BLUE = '#ebe9e3', '#15161a', '#dd3522', '#39b3e6'


def mul(C, col, m): return C * (1 + (hexc(col) - 1) * np.clip(m, 0, 1)[..., None])          # 像印上去的专色：叠在纸上，压不住墨


def rough(m, k, seed, amp=.35):
    """色块的边：稍微毛一点，像丝网印"""
    yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]].astype(np.float32) / k
    return ramp(G(m, 1.2 * k) + fbm(xx, yy, .09, seed, 3) * .06 * amp / .35, .42, .58) * (1 - .10 * ramp(fbm(xx, yy, .25, seed + 1, 3), 1.0, 2.0))


def shift(m, dx, dy): return cv2.warpAffine(m, np.float32([[1, 0, dx], [0, 1, dy]]), (m.shape[1], m.shape[0]))


def flats(D, L, k):
    """平涂：龙脊朱红，五座城各一种颜色，海一片淡青。都和墨线错开一点"""
    A = D['at']; h, w = D['Depth'].shape; oi = D['Object Index']; Z = D['Position'][..., 2]; out = []
    out.append((RED, shift(rough(np.maximum(ramp(A('red') + (Z - 5) * .03, .30, .48) * (oi == 1), D['head']).astype(np.float32), k, 3), -5 * k, 4 * k), .96))
    cols = {'longmen': '#3cc4d8', 'yumen': '#e39a3c', 'shangshu': '#a9c4d8', 'dahuang': '#a8c66a', 'baizao': '#e8b54a', 'suishou': RED}
    for i, n in enumerate(L['places']):
        if n == 'suishou': continue
        m = (oi == 10 + i).astype(np.float32); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((int(9 * k), int(9 * k)), np.uint8)); sh = 1 - ramp(G(lum(D['Diffuse Direct']), 1.6 * k), .35, 1.1); out.append((cols[n], shift(rough(m, k, 11 + i) * (.30 + .70 * ramp(sh, .47, .53)), 5 * k, 4 * k), .95))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k; sea = (oi == 2) * ramp(fbm(xx, yy, .006, 31, 3, .25, 3.2), -.6, .5); out.append(('#9fcfdf', rough(sea.astype(np.float32), k, 5), .62)); return out


def citylines(D, k, seed=7):
    """城的线：从模型的棱、前后错开处、颜色交界取线，外轮廓粗、内线细，再整体轻轻抖一下。返回：线、最深的影"""
    n, z, oi = D['Normal'], D['Depth'], np.where(D['head'], 99, np.round(D['Object Index'])).astype(int); hd = D['head'].astype(np.float32); city = oi >= 10; h, w = z.shape; al = lum(srgb(np.maximum(D['Diffuse Color'], 0))); thin = np.zeros((h, w), np.float32); bold = np.zeros((h, w), np.float32)
    for ax in (0, 1):
        a = [slice(None)] * 2; b = [slice(None)] * 2; a[ax] = slice(1, None); b[ax] = slice(None, -1); a, b = tuple(a), tuple(b); bend = 1 - (n[a] * n[b]).sum(-1); jump = np.abs(z[a] - z[b]); c = city[a] | city[b]
        t = np.maximum(ramp(bend, .10, .45) * .85 * (1 - hd[a]), ramp(np.abs(al[a] - al[b]), .10, .28) * .55 * (1 - hd[a])) * c + ramp(bend, .20, .55) * hd[a] * .95; o = np.maximum(ramp(jump, 1.1 + 1.6 * hd[a], 2.6 + 2.2 * hd[a]), (oi[a] != oi[b]).astype(np.float32)) * c; thin[a] = np.maximum(thin[a], t); bold[a] = np.maximum(bold[a], o)
    dens = G(thin, 5 * k); thin = thin * ramp(.42 - dens * (1 - .25 * hd), 0, .26); lines = np.clip(G(thin, .45 * k) * 1.9, 0, 1) * .9; e = max(1, round(1.1 * k)); bold = cv2.dilate(bold, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * e + 1, 2 * e + 1))); bold = np.clip(G(bold, .5 * k) * 1.3, 0, 1); ln = np.maximum(lines, bold)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); jx = fbm(xx / k, yy / k, .035, seed, 2) * 1.1 * k; jy = fbm(xx / k, yy / k, .035, seed + 9, 2) * 1.1 * k; f32 = lambda a: a.astype(np.float32); ln = cv2.remap(f32(ln), f32(xx + jx), f32(yy + jy), cv2.INTER_LINEAR); ln = np.maximum(ln, cv2.remap(f32(bold), f32(xx + jy * 1.6 + 1.2 * k), f32(yy + jx * 1.6 - k), cv2.INTER_LINEAR) * .55)
    sun = lum(D['Diffuse Direct']); dark = city * (1 - ramp(G(sun, 1.0 * k), .06, .20)) * (n[..., 2] < .6) * ramp(.34 - al, 0, .2) * (1 - hd) + hd * ramp(-n[..., 2], -.05, .25) * .95; st = ((xx * .62 + yy) / k + fbm(xx / k, yy / k, .03, 5, 2) * 2) % 5.2; hat = city * (1 - ramp(G(sun, 1.2 * k), .15, .5)) * np.clip(1.2 - np.abs(st - 2.6) * 1.35, 0, 1) * .8 * (1 - hd); return ln, np.clip(G(dark.astype(np.float32), .8 * k) * 1.2, 0, 1), hat.astype(np.float32), G(city.astype(np.float32), 1.0 * k)


def pen(im, k):
    """立绘 → 墨线加平涂。返回：颜色（平涂后）、线和黑块的浓度"""
    a = np.asarray(im, np.float32) / 255; al, rgb = a[..., 3], a[..., :3]; rgb = rgb * al[..., None] + (1 - al[..., None]) * .92; g = lum(rgb)
    s = .62 * k; d = G(g, s) - .985 * G(g, s * 1.7); line = np.clip(1 - np.where(d > .004, 1, 1 + np.tanh(62 * (d - .004))), 0, 1); edge = np.abs(al - G(al, 1.0 * k)) * (al > .4); line = np.maximum(line, np.clip(edge * 3.2, 0, 1))
    black = ramp(.215 - G(g, .5 * k), 0, .05); f = cv2.bilateralFilter(rgb, 0, .16, 4.5 * k); f = cv2.bilateralFilter(f, 0, .12, 4.5 * k); q = lum(f); step = .30 + .34 * ramp(q, .24, .30) + .20 * ramp(q, .46, .50) + .16 * ramp(q, .70, .74); f = f / np.maximum(q, .05)[..., None] * step[..., None]; lf = lum(f)[..., None]; f = np.clip(lf + (f - lf) * 1.18, 0, 1)
    skin = (rgb[..., 0] > .62) & (rgb[..., 0] > rgb[..., 2] + .04) & (g > .55); e = int(13 * k) | 1; face = cv2.morphologyEx(cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e))).astype(np.float32); face = G(face, 1.2 * k); f = mix(f, np.clip(rgb * 1.04, 0, 1), face * .92); black = black * (1 - face * .8); line = line * (1 - face * .35); return f, np.clip(np.maximum(line, black), 0, 1), al


def people(C, D, L, M, k):
    h, w = C.shape[:2]
    for i, (n, p) in enumerate(sorted(L['people'].items(), key=lambda q: q[1]['at'][1])):
        im, x0, y0, fy, d = place.stand(M, p); f, ln, al = pen(im, k); ih, iw = al.shape; yr = np.arange(ih)[:, None] / ih * np.ones((1, iw), np.float32); gy, gx = np.mgrid[0:ih, 0:iw].astype(np.float32) / k
        ns = fbm(gx, gy, .035, 80 + i, 4, 2.4, .45); fill = al * ramp((.70 - yr) / .10 + ns * .75, .12, .20); keep = al * ramp((.93 - yr) / .16 + fbm(gx, gy, .05, 95 + i, 3, .5, 2.6) * .7, .30, .48); back = al * ramp((.95 - yr) / .14 + ns * .5, .22, .34); o_ = int(4 * k) * 2 + 1; back = np.minimum(back, cv2.morphologyEx(back, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (o_, o_))) + (yr + ns * .16 < .80))
        for m in (back, fill, keep):                                                        # 掉下来的小碎片不要，看着像写错的字
            nl, lab, st, _ = cv2.connectedComponentsWithStats((m > .3).astype(np.uint8), connectivity=8); small = st[:, cv2.CC_STAT_AREA] < (30 * k) ** 2; small[0] = False; m[small[lab] & (yr > .74)] = 0
        l, t, r, b = max(0, x0), max(0, y0), min(w, x0 + iw), min(h, y0 + ih); s = np.s_[t - y0:b - y0, l - x0:r - x0]; R = C[t:b, l:r]
        R[:] = mix(R, hexc(PAPER), back[s]); R[:] = mix(R, f[s], fill[s]); lk = ln * np.where(fill > .5, 1, ramp(ln, .35, .9)); R[:] = mix(R, hexc(INK), (lk * keep)[s] * .96)
    return C


def main():
    t0 = time.time(); L = place.layout(); D = load(sys.argv[1]); M = place.Map(D); oi = np.round(D['Object Index']); head = oi == 10 + list(L['places']).index('suishou'); D['Object Index'] = np.where(head, 1, oi).astype(np.float32); D['head'] = head; h, w = D['Depth'].shape; k = w / 1600; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / k
    C = np.broadcast_to(hexc(PAPER), (h, w, 3)).astype(np.float32).copy(); C *= (1 + fbm(xx, yy, .004, 51, 4) * .012 + G(np.random.default_rng(2).normal(size=(h, w)).astype(np.float32), .6 * k) * .02)[..., None]
    with ThreadPoolExecutor(3) as ex: fi = ex.submit(ink.ink, D); ff = ex.submit(flats, D, L, k); fc = ex.submit(citylines, D, k); I, F, (cl, cd, ch, cm) = fi.result(), ff.result(), fc.result()
    print('墨线', round(time.time() - t0, 1)); T = lettering.title(L, 'ink', w, h)
    if T is not None: C = mul(C, RED, rough(T, k, 71, .2) * .97)
    for c, m, o in F: C = mul(C, c, m * o)
    inkm = np.clip(np.maximum.reduce([I['line'], I['hatch'] * .85, I['black']]), 0, 1) * (1 - ramp(cm, .3, .7)); inkm = np.clip(np.maximum.reduce([inkm, cl, cd * .95, ch * .7]), 0, 1); hs = D['head'].astype(np.float32); rk = int(4.5 * k) * 2 + 1; ring = ramp(G(cv2.dilate(hs, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (rk, rk))), .6 * k), .4, .6) * (1 - cv2.erode(hs, np.ones((3, 3), np.uint8)))
    C = mix(C, hexc(PAPER), ring * .96); inkm = np.maximum(inkm * (1 - ring), cl * (ring > .05)); inkm = inkm if T is None else inkm * (1 - np.clip(G(cv2.dilate(T, np.ones((int(7 * k) | 1,) * 2, np.uint8)), .6 * k), 0, 1)); C = mix(C, hexc(INK), np.clip(inkm, 0, 1) * .97)
    out = {'塔露拉', '风笛'}

    def one(i):
        t = L['ties'][i]; x = bool({t[0], t[1]} & out); return stroke(h, w, curve(M, L['people'][t[0]], L['people'][t[1]], t[2]), (6.2 if x else 4.6) * k * (t[3] if len(t) > 3 else 1), i + 3, .42), x
    with ThreadPoolExecutor(8) as ex: ts = list(ex.map(one, range(len(L['ties']))))
    for m, x in ts: C = mix(C, hexc(PAPER), ramp(G((m > .25).astype(np.float32), 1.5 * k), .10, .22)); C = mix(C, hexc(RED if x else BLUE), np.clip(m * 1.15, 0, 1))
    if '--nopeople' not in sys.argv: C = people(C, D, L, M, k)
    C = lettering.names(C, L, M, 'ink'); Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(sys.argv[2]); print('好了', round(time.time() - t0, 1))


if __name__ == '__main__': main()
