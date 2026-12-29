"""莱塔尼亚自己的地貌：东北一道矮山脊（冬灵山脉，只比现有地面高 4 以内）和脚下的大裂谷；走廊里三块收割完的田；其余全是树林，城边红叶、远处青黑针叶。山、水、版图不动。坐标照 docs/near-art/leithanien.md 第 4 节"""
import numpy as np
RIDGE = [(681, 301, 5.4, 2.8), (686.5, 303, 5.0, 3.4), (693, 304, 5.0, 3.4), (700, 303, 5.6, 3.8), (704.5, 304.5, 5.4, 3.8), (706.5, 310, 5.2, 3.4), (713, 315, 4.6, 2.4)]          # x, y, 半径, 高（远景的高度单位，上限 4）
RIFT = [(699.6, 325.4), (702.4, 322.6), (704.6, 321.9), (706.4, 319.0), (709.4, 317.8), (711.6, 315.2)]          # 大裂谷：天灾劈出来的一道黑口子
FIELD = [(691, 346.5, 14.5, 8.0, .30), (643.5, 337.5, 8.5, 6.4, -.25), (709.5, 374, 5.4, 5.2, .15)]          # 三块田：中心、半长、半宽、转角
VILLAGE = [(655.5, 333), (640.5, 349.5), (676.5, 329), (716.5, 378.5)]


def before(g):
    base = g.H.copy()
    for i, (x, y, r, h) in enumerate(RIDGE): g.peak(x, y, r, h, seed=93 + i * 7)
    g.H = base + (np.minimum(g.H, base + 3.9 * g.V) - base) * g.ramp(g.own, .35, .95)          # 上限：最多高 4；不出国境
    g.ridge = np.clip((g.H - base) / (2.6 * g.V), 0, 1) * g.own


def field(g, x, y, a, b, t):
    c, s = np.cos(t), np.sin(t); u, v = (g.xx - x) * c + (g.yy - y) * s, -(g.xx - x) * s + (g.yy - y) * c; q = np.maximum(np.abs(u) / a, np.abs(v) / b) + g.noise(.07, 31, 4) * .30; return 1 - g.ramp(q, .80, .96), u, v


def shape(g):
    xx, yy, S, ramp, noise = g.xx, g.yy, g.S, g.ramp, g.noise; own, land = g.own, g.land; far = np.ones_like(g.H)
    # 田：一块块条田拼起来，每块的地垄方向和收成不一样，块与块之间一道矮树篱
    F = np.zeros_like(g.H); row, plot, hedge = F.copy(), F.copy(), F.copy(); rr = np.random.default_rng(17); T = rr.random((3, 64, 64)).astype(np.float32)
    for i, (x, y, a, b, t) in enumerate(FIELD):
        m, u, v = field(g, x, y, a, b, t); m = m * own * land * (1 - ramp(g.hill, .10, .35)); wx, wy = noise(.055, 34 + i, 4) * 2.3, noise(.055, 37 + i, 4) * 1.7; pv = (v + wy) / 4.1 + 20; jv = np.floor(pv).astype(int); pu = (u + wx) / 6.4 + 20 + T[2, jv % 64, i]; ju = np.floor(pu).astype(int); q1, q2 = T[0, jv % 64, (ju + 9 * i) % 64], T[1, jv % 64, (ju + 9 * i) % 64]
        eu, ev = np.minimum(pu - ju, 1 - pu + ju) * 6.4, np.minimum(pv - jv, 1 - pv + jv) * 4.1; e = np.minimum(eu, ev) + noise(.5, 39, 2) * .06; on = m > np.maximum(F, .02); w_ = np.where(q1 < .62, v, u); row = np.where(on, np.sin(w_ / S * 4.6), row); plot = np.where(on, q2, plot); hedge = np.where(on, (1 - ramp(e + noise(.9, 41, 2) * .10, .08, .30)) * ramp(noise(.24, 40, 3) + .4 * (q1 - .5), -.12, .22), hedge); F = np.maximum(F, m)
    hedge = hedge * F
    # 大裂谷：参差、两头尖
    d = g.path(RIFT) + noise(.42, 61, 3) * .42; t = np.clip((xx - RIFT[0][0]) / (RIFT[-1][0] - RIFT[0][0]), 0, 1); w = .28 + .84 * np.sin(np.pi * np.clip(t, .02, .98)) ** .8; rift = (1 - ramp(d, w * .55, w)) * own; lip = (1 - ramp(d, w, w + .8)) * (1 - rift) * own; g.H = g.H - rift * 3.4 * S + lip * .35 * S
    # 城和村子脚下不长树
    for n, q in {**g.L['cities'], **g.L['hamlets']}.items(): e = np.hypot(xx - q['at'][0], yy - q['at'][1]) / q['r'] + noise(.12, 33, 4) * .10; far = far * ramp(e, .92, 1.10)
    snow = g.ridge * ramp(noise(.07, 41, 5) * .8 + (g.H / g.V - 7.2) * .55, -.1, .9)
    free = own * land * far * (1 - F) * (1 - np.clip(rift + lip * .8, 0, 1)) * (1 - snow)
    # 树林：红叶长在城边和走廊，越远越掺青黑的针叶
    near = np.zeros_like(g.H)
    for n, w in (('cuilin', 1.0), ('ludwig', 1.1), ('visheim', .9), ('utica', .55)): q = g.L['cities'][n]; near = np.maximum(near, w * np.exp(-(np.hypot(xx - q['at'][0], yy - q['at'][1]) / (q['r'] * 1.35 + 9)) ** 2.4))
    near = np.maximum(near, .8 * np.exp(-(np.abs((yy - 325) - (xx - 625) * .586) / 7) ** 2) * ramp(xx, 622, 634) * (1 - ramp(xx, 668, 690)))          # 走廊：从西北斜穿到首都，一条红叶带
    dark = np.clip(ramp(noise(.034, 45, 4) * .75 + (.62 - near) * 1.05, -.05, .42), 0, 1)
    open_ = ramp(noise(.042, 47, 5) + .22 * noise(.24, 48, 3), -.50, -.26)          # 林间空地：大块的，少而整
    hills = ramp(xx, 711, 722) * ramp(yy, 358, 368); open_ = np.maximum(open_, ramp(noise(.07, 53, 4) + hills * .9, .30, .60) * hills)          # 东南临湖的矮山长满树
    dx, dy = xx - 668, yy - 352.2; p, q = dx * np.cos(np.deg2rad(20)) + dy * np.sin(np.deg2rad(20)), -dx * np.sin(np.deg2rad(20)) + dy * np.cos(np.deg2rad(20)); meadow = ramp(q, 20, 23) * (1 - ramp(np.abs(p + 1.5 + noise(.08, 49, 4) * 2.2), 8.5, 13.5)) * ramp(noise(.11, 50, 4), -.75, -.25)          # 双塔影子经过的一片草地，林子让开，影子才看得清
    open_ = open_ * (1 - meadow)
    def crown(acc, dx, dy, r, s): t = np.sqrt(np.maximum(.46 * (.55 + .7 * r) - (dx * dx + dy * dy), 0)); return [t, r * (t > 0)] if acc is None else [np.maximum(acc[0], t), np.where(t > acc[0], r, acc[1])]
    def spike(acc, dx, dy, r, s): t = np.maximum(1 - np.hypot(dx, dy) * (1.75 - .5 * r), 0) * (.6 + .6 * r); return [t] if acc is None else [np.maximum(acc[0], t)]
    ct, tone = g.cells(crown, 1.30, 60); dark = ramp(dark * 1.24 - .12 - tone, -.10, .10); red = free * open_ * (1 - dark); pine = free * open_ * dark; lone = free * (1 - open_) * (1 - meadow * .8) * ramp(tone, .86, .89) * ramp(noise(.08, 54, 3), -.45, .1); red = np.maximum(red, lone * (1 - dark)); pine = np.maximum(pine, lone * dark)          # 空地上零星几棵；交界的地方一棵一棵掺着长
    sp = g.cells(spike, 1.75, 63)[0]
    g.H = g.H + g.blur(red, .16) * ct * 1.05 * S + g.blur(pine, .16) * sp * 1.55 * S + F * (1 - hedge) * row * .020 * S + g.blur(hedge, .05) * .55 * S
    return dict(field=F, row=row, plot=plot, hedge=hedge, rift=rift, lip=lip, snow=snow, red=red, pine=pine, tone=tone, meadow=meadow * own, crown=np.where(red > pine, ct * 1.4, sp), smooth=F)
