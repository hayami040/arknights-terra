"""全景上沿的草样：只换“天和远处的雾”这一行，其余照定稿。用法 edge.py 渲染.npz 输出.png 档"""
import sys, pathlib
P = pathlib.Path(__file__).resolve().parents[2]; F = P / 'art/d/terra_comp_d.py'; npz, out, v = sys.argv[1:4]
s = F.read_text()
def rep(a, b):
    global s
    assert s.count(a) == 1, a; s = s.replace(a, b)
rep("open(ROOT / 'out/terra_d_boxes.json', 'w')", f"open({out + '.json'!r}, 'w')")
i = s.index("    haze = np.clip((1 - near)"); j = s.index("    C = T.astype(np.float32); own")
old = s[i:j].rstrip()      # 定稿原来的那一行
s = s[:i] + "    T0 = T\n" + old + f"\n    T_old = T; T_new, sky = edge_new(T0, D, mx, my, u, v, fade, near, pz, h, w, k, {v!r}); T = mix(T_new, T_old, ramp(my, 250, 420) * np.isfinite(my))          # 中部以下照定稿\n" + s[j:]
NEW = '''
def edge_new(T, D, mx, my, u, v, fade, near, pz, h, w, k, kind):
    n1 = fbm(mx, my, .020, 71, 5, .7, 1.4); fade = np.clip(fade, 0, 1) ** 1.5 * ramp(my + n1 * 16, 6, 96)
    hy = float(pz([[620, 8]], 0)[0, 1]) / h                                     # 陆地的数据到这里为止
    warm = np.exp(-((u - .585) / .30) ** 2); side = np.exp(-((u - .55) / .46) ** 4)
    hor = mix(np.broadcast_to(hexc('#1c2a37'), T.shape), hexc('#c39a78' if kind == 'a' else '#7f93a3'), np.clip(warm * (.92 if kind == 'a' else .75), 0, 1))
    up = np.clip(hy - v, 0, 1); dn = np.clip(v - hy, 0, 1); e = np.exp(-up / (.030 + .055 * warm)) * np.exp(-dn / .16); e2 = np.exp(-up / .15) * np.exp(-dn / .3)
    deep = hexc('#070b11'); sky = deep + (hexc('#1b2a3a') - deep) * (e2 * (.35 + .65 * side))[..., None]; sky = sky + (hor - sky) * (e * (.10 + .90 * side))[..., None]
    x = np.arange(w) / k                                                        # 冰原一层层退到天边
    for q, (lift, amp, sd, dark) in enumerate([(.024, .016, 5, .10), (.011, .015, 23, .19), (-.004, .012, 31, .28)]):
        r = fbm(np.tile(x[None], (4, 1)).astype(np.float32), np.full((4, w), sd * 37., np.float32), .008 + .004 * q, sd, 6, .8, 1.25)[1]; top = hy - lift * side[0] - amp * np.clip(r, -1, 1.6) * side[0]
        m = np.clip((v - top[None]) * h / (1.6 * k), 0, 1) * np.exp(-np.clip(v - top[None], 0, 1) / .055) * side; sky = mix(sky, sky * (1 - dark) + hexc('#16222e') * dark * .7, m)
    a = (1 - ramp(my, 40, 400)) ** 1.5; hz = mix(np.broadcast_to(hexc('#26384a'), T.shape), hexc('#a98a72' if kind == 'a' else '#6f8291'), np.clip(warm * .95, 0, 1)) * .82; T = mix(T * (1 - .28 * a[..., None]), hz, np.clip(a * .78, 0, .8))
    low = np.clip(fbm(mx, my, .012, 15, 5, .8, 1.7), 0, 2) * .5; T = mix(T, hz, np.clip(low * (1 - ramp(my, 60, 300)) * .30, 0, .5))
    return mix(sky, T, fade), sky

'''
s = s.replace('\ndef main():', NEW + '\ndef main():', 1)
sys.argv = [str(F), npz, out]; sys.path.insert(0, str(F.parent))
exec(compile(s, str(F), 'exec'), {'__name__': '__main__', '__file__': str(F)})
