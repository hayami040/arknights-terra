"""小车进场的轨迹和“整页镜头”：Blender 渲车（drive.py）、画沥青和胎印（asphalt.py）、写给网页的 json 都照这一份，别处不另写数。
镜头就是 jeep.py 原来那台，画幅扩到整页 1440×900，车停好的位置、大小、角度和原来的静止图一致。
地面坐标 (U, V)：原点是车停好的地方，U 往右、V 往画面里，米。镜头横着跟车走（像片子 0:42 那样跟拍），所以车在画面左边时不会被广角拉长。"""
import math
import numpy as np

EYE, AIM = (-1.15, -8.6, 2.25), (.42, -.4, .86)
S = 236 / 1036                                             # 原来那张图一个像素合页面上多少
F = 600 / math.tan(math.radians(14)) * S                   # 焦距，页面单位
PX, PY = 1112 - 236 * .40 + (600 - 105) * S, 826 - 236 * .7925 * .84 + (432 - 43) * S        # 主点在页面上的位置
RAY = math.atan2(-EYE[0], -EYE[1])                         # 从镜头看停好的车，偏右多少（弧度）
AXIS = math.atan2(AIM[0] - EYE[0], AIM[1] - EYE[1])
PITCH = math.atan2(EYE[2] - AIM[2], math.hypot(AIM[0] - EYE[0], AIM[1] - EYE[1]))
RHO = math.hypot(EYE[0], EYE[1])
HORIZON = PY - F * math.tan(PITCH)
FPS = 60
WHEELS = {'左后': (-.80, -1.02), '右后': (.80, -1.02), '左前': (-.80, 1.30), '右前': (.80, 1.30)}

# 时间（秒）：开进来、踩住打方向、停住、车身晃完
V0, BRAKE, STOP, END = 17., .50, 1.42, 1.90
YAW = [(-.2, 81), (.34, 81), (.50, 85.5), (.66, 73), (1.02, 14), (1.18, -7), (1.30, -11.5), (1.42, -8.8), (1.52, -7.65), (3, math.degrees(-RAY))]        # 车头朝哪：0 朝画面里，90 朝右
STEER = [(-.2, 0), (.34, 0), (.48, -9), (.60, 24), (.78, 6), (.98, -26), (1.20, -22), (1.42, -6), (1.62, 0), (3, 0)]                   # 前轮：先一点反向，打进去，再反打；正数往左


def curve(keys, t):
    """经过这些点的顺滑曲线，不冲过头太多"""
    x, y = (np.array(v, float) for v in zip(*keys)); d = np.diff(y) / np.diff(x); m = np.zeros_like(y); m[1:-1] = np.where(d[1:] * d[:-1] > 0, 2 * d[1:] * d[:-1] / np.where(d[1:] + d[:-1] == 0, 1, d[1:] + d[:-1]), 0)
    i = np.clip(np.searchsorted(x, t) - 1, 0, len(x) - 2); h = x[i + 1] - x[i]; s = np.clip((t - x[i]) / h, 0, 1)
    return y[i] * (1 + 2 * s) * (1 - s) ** 2 + h * m[i] * s * (1 - s) ** 2 + y[i + 1] * s * s * (3 - 2 * s) + h * m[i + 1] * s * s * (s - 1)


def drive(fps=FPS, end=END):
    """每一刻车在哪、朝哪、车身歪多少、轮子转到哪、每个轮子滑得多厉害"""
    sub = 16; n = round(end * fps); t = np.arange(0, n * sub + 1) / (fps * sub); dt = t[1]
    speed = np.where(t < BRAKE, V0, V0 * np.clip(1 - (t - BRAKE) / (STOP - BRAKE), 0, 1)); speed = np.convolve(np.pad(speed, 40, 'edge'), np.ones(81) / 81, 'valid')     # 急，但不是一格就变
    speed = np.where(t > STOP + .02, 0, speed); way = np.radians(np.interp(t, [0, BRAKE, STOP], [82.5, 82.5, 81]))
    vel = np.stack([speed * np.sin(way), speed * np.cos(way)], 1); pos = np.cumsum(vel, 0) * dt; pos -= pos[-1]
    yaw = np.radians(curve(YAW, t)); yaw[-1] = -RAY; steer = np.radians(curve(STEER, t)); head = np.stack([np.sin(yaw), np.cos(yaw)], 1); right = np.stack([np.cos(yaw), -np.sin(yaw)], 1); turn = np.gradient(yaw, dt)
    acc = np.gradient(vel, dt, axis=0); lean, rate = np.zeros((len(t), 2)), np.zeros(2); w, damp, give = 12.5, .30, .0042           # 车身靠弹簧挂着：往惯性那边歪，停住后晃两下
    for i in range(1, len(t)): pull = w * w * (-give * acc[i] - lean[i - 1]) - 2 * damp * w * rate; rate = rate + pull * dt; lean[i] = lean[i - 1] + rate * dt
    fade = 1 - np.clip((t - 1.72) / (end - 1.72 - .02), 0, 1) ** 2 * (3 - 2 * np.clip((t - 1.72) / (end - 1.72 - .02), 0, 1)); lean *= fade[:, None]
    out = dict(t=t, pos=pos, yaw=yaw, steer=steer, roll=(lean * right).sum(1), dive=(lean * head).sum(1), speed=speed); out['spin'], out['slip'], out['touch'] = {}, {}, {}
    for name, (x, y) in WHEELS.items():
        front = '前' in name; arm = x * right + y * head; v = vel + turn[:, None] * np.stack([arm[:, 1], -arm[:, 0]], 1); a = yaw - (steer if front else 0); d = np.stack([np.sin(a), np.cos(a)], 1); roll = (v * d).sum(1)
        if not front: roll = roll * np.interp(t, [0, BRAKE - .02, BRAKE + .06, 3], [1, 1, .06, .06])        # 手刹把后轮抱死
        out['spin'][name] = np.cumsum(roll / .405) * dt; out['spin'][name] -= out['spin'][name][-1]; out['slip'][name] = np.hypot(*(v - roll[:, None] * d).T); out['touch'][name] = pos + arm
    pick = slice(None, None, sub); return {k: ({a: b[pick] for a, b in v.items()} if isinstance(v, dict) else v[pick]) for k, v in out.items()}


def page(U, V, Z=0.):
    """地面上的点在页面上的位置。镜头横着跟车，所以 U 只乘那一处的比例"""
    d = (RHO + np.asarray(V)) * math.cos(RAY - AXIS) ; h = EYE[2] - np.asarray(Z); z = d * math.cos(PITCH) + h * math.sin(PITCH); y = -d * math.sin(PITCH) + h * math.cos(PITCH)
    centre = PX + F * RHO * math.sin(RAY - AXIS) / (RHO * math.cos(RAY - AXIS) * math.cos(PITCH) + EYE[2] * math.sin(PITCH)); return centre + F * np.asarray(U) / z, PY + F * y / z, F / z



def ground(x, y):
    """页面上一点落在路面哪里（整页镜头不跟车时的那一套，画路面用），米"""
    a, b = (x - PX) / F, (y - PY) / F; c, s = math.cos(PITCH), math.sin(PITCH); d = [math.sin(AXIS) * c + math.cos(AXIS) * a - math.sin(AXIS) * s * b, math.cos(AXIS) * c - math.sin(AXIS) * a - math.cos(AXIS) * s * b, -s - c * b]
    k = -EYE[2] / d[2]; return EYE[0] + d[0] * k, EYE[1] + d[1] * k


if __name__ == '__main__':
    print('主点', round(PX, 1), round(PY, 1), '焦距', round(F, 1), '地平线', round(HORIZON, 1), '停好时中心', [round(float(v), 1) for v in page(0, 0)])
    q = drive()
    for i in range(0, len(q['t']), 6): x, y, s = page(*q['pos'][i]); print(f"{q['t'][i]:.2f} 位置 {q['pos'][i].round(2)} 页面 {x:.0f},{y:.0f} 比例 {s:.0f} 朝向 {math.degrees(q['yaw'][i]):.0f} 侧倾 {math.degrees(q['roll'][i]):.1f} 点头 {math.degrees(q['dive'][i]):.1f} 后轮滑 {q['slip']['左后'][i]:.1f} {q['slip']['右后'][i]:.1f} 前轮滑 {q['slip']['右前'][i]:.1f}")
