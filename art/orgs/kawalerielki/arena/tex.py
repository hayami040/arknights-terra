"""赛馆里所有平面上的画面：大屏、灯带、旗、场地。全是算出来或用自家描好的标志排出来的，没有官方图的像素。
用法：art/r.sh art/orgs/kawalerielki/arena/tex.py screens|ribbon|flags|field …      产物 out/orgs/kawalerielki/arena/tex/
版式：大屏照 Avg_ac13_7 和 23_G08；灯带 KAZIMIERZ 粗、MAJOR 细，照 23_G01；旗照 23_G01 主席台两边那两面。"""
import sys, re, json, math, pathlib
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = pathlib.Path(__file__).resolve().parents[4]; OUT = R / 'out/orgs/kawalerielki/arena/tex'; OUT.mkdir(parents=True, exist_ok=True); SITE = R / 'site/orgs/kawalerielki'
CN, EN = '/System/Library/Fonts/Hiragino Sans GB.ttc', '/System/Library/Fonts/Avenir Next.ttc'
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)).astype(np.float32)
def save(name, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(OUT / f'{name}.png')

def path_mask(d, box, w, h, pad=0.):
    """把 svg 的 path（只有 M L H V C Q Z）填成一张遮罩，居中放进 w×h"""
    tok = re.findall(r'[MLHVCQZmlhvcqz]|-?[\d.]+(?:e-?\d+)?', d); polys, cur, i, cmd, p = [], [], 0, None, np.zeros(2)
    num = lambda n: [float(tok[i + k]) for k in range(n)]
    while i < len(tok):
        if tok[i].isalpha(): cmd = tok[i]; i += 1
        if cmd in 'Zz':
            if cur: polys.append(np.array(cur)); p = np.array(cur[0]); cur = []
            continue
        n = dict(M=2, L=2, H=1, V=1, C=6, Q=4)[cmd.upper()]; v = num(n); i += n; rel = cmd.islower(); U = cmd.upper()
        if U == 'H': q = np.array([v[0] + (p[0] if rel else 0), p[1]]); cur.append(q)
        elif U == 'V': q = np.array([p[0], v[0] + (p[1] if rel else 0)]); cur.append(q)
        else:
            P = np.array(v).reshape(-1, 2) + (p if rel else 0); q = P[-1]
            if U == 'M':
                if cur: polys.append(np.array(cur))
                cur = [q]; cmd = 'l' if rel else 'L'
            elif U == 'L': cur.append(q)
            else:
                t = np.linspace(0, 1, 17)[1:, None]; a = p
                cur += list((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * P[0] + 3 * (1 - t) * t * t * P[1] + t ** 3 * P[2] if U == 'C' else (1 - t) ** 2 * a + 2 * (1 - t) * t * P[0] + t * t * P[1])
        p = q
    if cur: polys.append(np.array(cur))
    x0, y0, bw, bh = box; k = min(w / bw, h / bh) * (1 - pad); s = 4; m = np.zeros((h * s, w * s), np.uint8); off = np.array([w - bw * k, h - bh * k]) / 2
    cv2.fillPoly(m, [np.round(((q - [x0, y0]) * k + off) * s).astype(np.int32) for q in polys], 255); return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
js = (SITE / 'logos.js').read_text(); js = js[js.index('{'):js.rindex('}') + 1]; LOGO = {k: (v['viewBox'], v['d']) for k, v in json.loads(js).items()}
BADGE = re.search(r' d="([^"]+)"', (SITE / 'badge.svg').read_text())[1]
helm = lambda w, h, pad=0.: path_mask(BADGE, (-30, -20, 564, 568), w, h, pad)

def over(a, mask, colour, x, y, k=1.):
    """把一张遮罩按颜色盖到 a 上，左上角 x、y"""
    h, w = mask.shape; x, y = round(x), round(y); x0, y0, x1, y1 = max(0, x), max(0, y), min(a.shape[1], x + w), min(a.shape[0], y + h); m = mask[y0 - y:y1 - y, x0 - x:x1 - x, None] * k; a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + np.asarray(colour, np.float32) * m
def text(s, size, font=CN, index=2, track=0.):
    f = ImageFont.truetype(font, round(size), index=index); w = sum(f.getlength(c) + track * size for c in s) - track * size; im = Image.new('L', (math.ceil(w) + 8, round(size * 1.5))); d = ImageDraw.Draw(im); x = 4.
    for c in s: d.text((x, size * .75), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + track * size
    return np.asarray(im, np.float32) / 255
def badge(a, cx, cy, s):
    s = round(s); b = np.zeros((s, s, 3), np.float32); b[:, :s // 2] = hx('#dd1620'); b[:, s // 2:] = hx('#0a74c8'); over(b, helm(s, s, .10), (1, 1, 1), 0, 0); e = max(2, round(s * .022)); b[:e] = b[-e:] = 1; b[:, :e] = b[:, -e:] = 1; over(a, np.ones((s, s), np.float32), 0, cx - s / 2, cy - s / 2); y, x = round(cy - s / 2), round(cx - s / 2); a[y:y + s, x:x + s] = b

def show(w, h):
    """一帧转播的底：左红右蓝，斜排的圆点，上下两道亮线，当中压暗，背后隐约一座拱"""
    y, x = np.mgrid[:h, :w].astype(np.float32); u, v = x / w, y / h; m = step(.36, .64, u)[..., None]; c = np.array([.93, .03, .05]) * (1 - m) + (np.array([.01, .36, .78]) * (1 - v[..., None]) + np.array([.0, .74, .98]) * v[..., None]) * m
    side = np.abs(u - .5) * 2; k = .10 + .90 * np.clip(side - .12, 0, 1) ** 1.25; band = np.maximum(step(.165, .150, v), step(.835, .850, v)); k = k * (1 - band) + np.clip(k * 1.25 + .16, 0, 1.05) * band
    p = h / 30; a, b = (x + y) / p, (x - y) / p; d = np.hypot(a - np.round(a), b - np.round(b)); k *= 1 - .40 * step(-.05, .05, .44 * np.clip(side - .22, 0, 1) + .01 - d * .7)
    arch = np.zeros((h, w), np.float32)
    for q in range(5): e = np.array([[w / 2 + s * (w * (.05 + .105 * q) * (1 - t ** 2.2)), h * (1.02 - (.52 + .13 * q) * t)] for s, t in [(-1, t) for t in np.linspace(0, 1, 40)] + [(1, t) for t in np.linspace(1, 0, 40)]]); cv2.polylines(arch, [np.round(e * 8).astype(np.int32)], False, 1., max(2, h // 90), cv2.LINE_AA, 3)
    c = c * k[..., None] + (G(arch, h / 500) * .10 * (1 - side) ** .5)[..., None] * np.array([.8, .9, 1.])
    for at in (.16, .84): e = np.abs(v - at); c += (np.exp(-(e / .0045) ** 2) * .95 + np.exp(-e / .035) * .16)[..., None]
    return np.clip(c, 0, 1).astype(np.float32)
def led(a, n):
    """拼屏的缝：一块块箱体之间极细的一道暗线"""
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w].astype(np.float32); p = w / n; g = np.minimum(np.abs(x / p - np.round(x / p)), np.abs(y / p - np.round(y / p))) * p; return a * (1 - .22 * step(1.6, .4, g))[..., None]
def crest(a, key, cx, cy, tall):
    s = Image.open(SITE / f'img/{key}-lit.webp').convert('RGBA'); s = s.crop(s.getbbox()); k = tall / s.height; s = np.asarray(s.resize((round(s.width * k), round(tall)), Image.LANCZOS), np.float32) / 255; h, w = s.shape[:2]; pad = round(tall * .3); m = cv2.copyMakeBorder(s[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT); g = G(m, tall / 11); over(a, g, (.92, .96, 1), cx - w / 2 - pad, cy - h / 2 - pad, .42)
    y, x = round(cy - h / 2), round(cx - w / 2); q = s[..., 3:]; a[y:y + h, x:x + w] = a[y:y + h, x:x + w] * (1 - q) + np.clip(s[..., :3] * 1.22, 0, 1) * q
mid = lambda a, t, y, c=(1, 1, 1), x=None: over(a, t, c, (a.shape[1] / 2 if x is None else x) - t.shape[1] / 2, y - t.shape[0] / 2)

def screens():
    W, H = 1920, 1080
    for key, name in dict(nearl='临光家', union='商业联合会', pinus='红松骑士团', armorless='无胄盟').items(): a = show(W, H); crest(a, key, W / 2, H * .425, H * .47); mid(a, text(name, H * .105, track=.04), H * .755); save(key, led(a, 24))
    W = 1590; a = show(W, H); badge(a, W / 2, H * .405, H * .37); mid(a, text('大骑士领', H * .135, track=.05), H * .725); save('city', led(a, 20))
    # 吊屏顶上那块黄框的小屏：两边两道黄竖条，当中一枚徽
    a = np.full((300, 900, 3), (.035, .034, .026), np.float32); a[24:276, 26:34] = a[24:276, 866:874] = hx('#ffee1c'); over(a, helm(190, 190), hx('#f4efdc'), 355, 55); save('small', led(a, 18)); save('helm', np.repeat(helm(1024, 1024, .04)[..., None], 3, 2))
def ribbon():
    w, h = 6144, 96; x = np.arange(w) / w; m = (.5 - .5 * np.cos(x * 2 * np.pi * 3)); m = step(.12, .88, m)[None, :, None]; y = (np.arange(h) / h)[:, None, None]; a = np.repeat((np.array([.86, .03, .05]) * (1 - m) + np.array([.01, .34, .80]) * m), h, 0).astype(np.float32) * (1.04 - .22 * y).astype(np.float32)
    for i in range(3):
        for off in (0,): x0 = i * 2048 + 1024 - 470; badge(a, x0 + 48, h / 2, 74); t = text('KAZIMIERZ', 64, EN, 0, .05); over(a, t, (1, 1, 1), x0 + 104, h / 2 - t.shape[0] / 2 + 2); u = text('MAJOR', 64, EN, 7, .05); over(a, u, (.74, .92, 1), x0 + 116 + t.shape[1], h / 2 - u.shape[0] / 2 + 2)
    save('ribbon', led(a, 128))
    # 吊屏箍上那一圈的大面：长宽比照实物，字不压扁
    W, H = 1960, 300; c = np.repeat(np.repeat((np.array([.01, .30, .78], np.float32))[None, None], H, 0), W, 1); g = step(.62, 1., np.abs(np.linspace(-1, 1, W)))[None, :, None]; c = (c * (1 - g) + np.array([.86, .03, .05], np.float32) * g) * (1.06 - .24 * (np.arange(H) / H)[:, None, None]).astype(np.float32); t, u = text('KAZIMIERZ', 150, EN, 0, .05), text('MAJOR', 150, EN, 7, .05); all_ = 172 + 34 + t.shape[1] + 26 + u.shape[1]; k = min(1., W * .90 / all_); t, u = [cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for q in (t, u)]; b_ = 172 * k; x0 = (W - all_ * k) / 2; badge(c, x0 + b_ / 2, H / 2, b_); over(c, t, (1, 1, 1), x0 + b_ + 34 * k, H / 2 - t.shape[0] / 2 + 4); over(c, u, (.74, .92, 1), x0 + b_ + 60 * k + t.shape[1], H / 2 - u.shape[0] / 2 + 4); save('collar', led(c, 49))
    # 场边和檐下那一圈方块：各家的颜色和标志，照 23_G08 那排格子
    tone = dict(nearl=('#c99a2c', '#1a1408'), union=('#dfe6e1', '#26352f'), pinus=('#c3121b', '#fff4ee'), armorless=('#15181b', '#dfe7ea')); keys = ['nearl', None, 'pinus', 'union', None, 'armorless', 'pinus', None, 'nearl', 'union', None, 'armorless']; s = 256; b = np.zeros((s, s * 2 * len(keys), 3), np.float32)
    for i, k in enumerate(keys):
        x0 = i * s * 2
        if k is None: c = show(s * 2, s); badge(c, s, s / 2, s * .52); b[:, x0:x0 + 2 * s] = c
        else: b[:, x0:x0 + 2 * s] = hx(tone[k][0]); q = round(s * .74); over(b, path_mask(LOGO[k][1], LOGO[k][0], q, q), hx(tone[k][1]), x0 + s - q / 2, s / 2 - q / 2)
        b[:, x0:x0 + 5] *= .15
    save('blocks', b)
def flags():
    """旗：各家一面，布上印自家的标志；还有赛事旗，左红右蓝、下面一截白"""
    W, H = 512, 1536; y, x = np.mgrid[:H, :W].astype(np.float32); u, v = x / W, y / H
    look = dict(nearl=('#d8a21f', '#fff3cf', '#2a1d07'), union=('#3f6b5c', '#e9f1ec', '#0f1d19'), pinus=('#c9141d', '#fff1ec', '#f3eeea'), armorless=('#1b1f24', '#cfd9de', '#5b6a72'))
    for k, (base, ink, foot) in look.items():
        a = np.repeat(np.repeat(hx(base)[None, None], H, 0), W, 1).copy(); a *= (1.05 - .20 * v)[..., None]
        if k == 'pinus': d = (np.floor((x + y) / 128) + np.floor((x - y) / 128 + 100)) % 2; a = a * (1 - .30 * (d * step(.52, .74, v))[..., None])
        else: a[(v > .60) & (np.abs(u - .5) < .012)] = hx(ink); 
        q = round(W * .74); over(a, path_mask(LOGO[k][1], LOGO[k][0], q, q), hx(ink), (W - q) / 2, H * .20); a[v > .895] = hx(foot); a[(v > .885) & (v < .895)] = hx(ink); save('flag_' + k, a)
    a = np.zeros((H, W, 3), np.float32); a[:, :W // 2] = hx('#1667b8'); a[:, W // 2:] = hx('#d2141d'); q = round(W * .62); over(a, helm(q, q), (1, 1, 1), (W - q) / 2, H * .24); a[v > .86] = hx('#eef1f2'); e = 14; a[:, :e] = a[:, -e:] = hx('#eef1f2'); save('flag_city', a)

def fbm(h, w, cell, seed, o=6, gain=.5, asp=1.):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); a = 1.; t = 0.
    for k in range(o):
        cx, cy = max(cell * asp / 2 ** k, 1.), max(cell / 2 ** k, 1.); g = r.uniform(-1, 1, (int(h / cy) + 4, int(w / cx) + 4)).astype(np.float32); out += a * cv2.warpAffine(g, np.array([[cx, 0, -cx * r.uniform(.5, 1.5)], [0, cy, -cy * r.uniform(.5, 1.5)]], np.float32), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); t += a * a; a *= gain
    return out / math.sqrt(t) * 1.75
def field():
    """场地：踩烂的沙土。高低（米）、颜色、多湿，还有中间投下来的马头盔。88×62 米，一米 64 像素"""
    from concurrent.futures import ThreadPoolExecutor
    PPM, A, B = 64, 44., 31.; w, h = int(2 * A * PPM), int(2 * B * PPM); r = np.random.default_rng(5); jobs = [(h, w, 700, 1, 4, .42, 2.6), (h, w, 190, 2, 6, .55), (h, w, 26, 3, 5, .62), (h, w, 7, 4, 3, .7), (h, w, 520, 5, 6, .55), (h, w, 60, 6, 5, .6, 1.2)]
    with ThreadPoolExecutor(6) as e: big, lump, clod, grit, tone, drag = e.map(lambda j: fbm(*j), jobs)
    H = .05 * big + .045 * lump + .018 * clod + .006 * grit
    # 蹄印：一串串，两列错开；马蹄形，前面压出一圈土
    s = round(.10 * PPM); yy, xx = np.mgrid[-2 * s:2 * s + 1, -2 * s:2 * s + 1].astype(np.float32) / s; stamps = []
    for t in np.arange(24) / 24 * 2 * np.pi: X, Y = xx * np.cos(t) + yy * np.sin(t), -xx * np.sin(t) + yy * np.cos(t); d = np.hypot(X * 1.08, Y); shoe = step(1.02, .80, d) * step(.38, .56, d) * step(-.95, -.55, -Y * .9 + .35 * np.abs(X)); stamps.append(-(.034 * shoe + .022 * step(1., .7, d)) + .014 * np.exp(-((d - 1.22) / .20) ** 2))
    prints = np.zeros_like(H)
    def tread(p, t):
        k = stamps[int(round(t / (2 * np.pi) * 24)) % 24]; n = k.shape[0]; x, y = int(p[0] * PPM) - n // 2, int(p[1] * PPM) - n // 2
        if 0 <= x < w - n and 0 <= y < h - n: prints[y:y + n, x:x + n] += k * r.uniform(.6, 1.1)
    for _ in range(420):
        p = np.array([r.uniform(2, 2 * A - 2), r.uniform(2, 2 * B - 2)]); t = r.choice([0, np.pi]) + r.normal(0, .25) if r.random() < .6 else r.uniform(0, 6.28); turn = r.normal(0, .02)
        for i in range(r.integers(18, 60)): t += turn + r.normal(0, .02); f = np.array([np.cos(t), np.sin(t)]); p = p + f * .62; q = np.array([-f[1], f[0]]) * (.17 if i % 2 else -.17); tread(p + q, t + np.pi / 2); tread(p + q + f * .30 + r.normal(0, .03, 2), t + np.pi / 2)
    H += np.clip(prints, -.09, .05)
    # 冲刺拖出来的长槽
    ruts = np.zeros_like(H)
    for _ in range(120): y0 = r.uniform(2, 2 * B - 2) * PPM; x0 = r.uniform(0, 2 * A - 20) * PPM; L = r.uniform(8, 26) * PPM; t = np.linspace(0, 1, 40); q_ = r.normal(0, .55) if r.random() < .55 else r.uniform(-1.57, 1.57); e_ = np.cumsum(r.normal(0, 3.2, 40)) + 60 * np.sin(t * r.uniform(1, 4)); P = np.c_[x0 + t * L * np.cos(q_) - e_ * np.sin(q_), y0 + t * L * np.sin(q_) + e_ * np.cos(q_)]; cv2.polylines(ruts, [np.round(P * 16).astype(np.int32)], False, float(r.uniform(.5, 1)), int(r.integers(8, 20)), cv2.LINE_AA, 4)
    H -= .035 * G(ruts, 3.) - .014 * G(ruts, 11.); H += .0 * drag
    low = G(H, 34); low = low - G(ruts, 22) * .05 + .010 * G(drag, 6); yc, xc = np.mgrid[:h, :w]; low = low + .10 * step(1.25, .85, np.hypot((xc / PPM - A) / 14., (yc / PPM - B + 6) / 17.)) + .10 * step(-19, -23, yc / PPM - B) * step(24, 20, np.abs(xc / PPM - A)); q0, q1 = np.quantile(low[::8, ::8], [.022, .24]); wet = step(q1, q0, low); pool = step(.74, .97, wet); flat = float(q0); H = H * (1 - .93 * pool) + (flat - .012) * pool; shore = np.clip(wet - pool, 0, 1)
    dry = np.stack([.196 + .046 * tone, .150 + .035 * tone, .106 + .024 * tone], -1) * (1 + .13 * clod + .07 * grit + .15 * lump - .30 * np.clip(G(ruts, 2.), 0, 1) + .16 * np.clip(G(ruts, 13.), 0, .6))[..., None]; cav = np.clip((H - G(H, 9)) * 20, -1, 1); dry *= (1 + .34 * cav)[..., None]; col = dry * (1 - .62 * wet[..., None]) ; col = col * (1 - pool[..., None]) + np.array([.020, .019, .018]) * pool[..., None]
    rough = np.clip(.92 - .50 * wet - .40 * pool, .10, 1); z = np.clip((H + .25) / .5, 0, 1)
    cv2.imwrite(str(OUT / 'field_h.png'), (z * 65535).astype(np.uint16)); save('field_c', np.clip(col, 0, 1) ** (1 / 2.2)); save('field_r', np.repeat(rough[..., None], 3, 2)); np.save(OUT / 'field_h.npy', cv2.resize(H, (w // 8, h // 8), interpolation=cv2.INTER_AREA))
    # 投影：马头盔，外面两圈细环；是光，不是漆，边上软、里面有漏光的斑
    q = 2400; m = np.zeros((q, q), np.float32); over(m[..., None], helm(round(q * .56), round(q * .56)), (1,), q * .22, q * .20); c = (q // 2, q // 2); ring = np.zeros_like(m); cv2.circle(ring, c, round(q * .455), 1., round(q * .010), cv2.LINE_AA); cv2.circle(ring, c, round(q * .420), 1., round(q * .0035), cv2.LINE_AA)
    for t in np.arange(72) / 72 * 2 * np.pi: a, b = (.462, .485) if round(t / np.pi * 36) % 6 else (.462, .497); cv2.line(ring, *[(round(q * (.5 + s * np.cos(t))), round(q * (.5 + s * np.sin(t)))) for s in (a, b)], 1., 8, cv2.LINE_AA)
    m = np.clip(np.maximum(m, ring * .8), 0, 1); yy, xx = np.mgrid[:q, :q] / q - .5; m = G(m, 5) + .12 * step(.47, .30, np.hypot(xx, yy)); save('gobo', np.repeat(m[..., None], 3, 2))
if __name__ == '__main__':
    for k in sys.argv[1:] or ['screens', 'ribbon', 'flags', 'field']: globals()[k](); print('好了', k)
