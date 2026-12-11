# ep03/ep04 clips: one cycle of an ep01 v3 motion (time-scaled) + blink/breath idle that loops.
import math, sys
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
import ep01_lib as E
M = "C:/live2d-test/assets/reports/ep01-v3-retiming/stage02-motions/motions/"
T4 = "C:/live2d-test/assets/reports/ep04-trial/step4/motions/shoulder40-9s.motion3.json"
# name: (motion file, local start, local end, output seconds, model, breath cycles, blink times)
CLIPS = {
 "idle-loop-8s":    (M+"07_ankle_pumps.motion3.json", 0.0, 0.0, 8.0, "front", 2, (2.16, 6.08)),
 "ankle-toe-5s":    (M+"07_ankle_pumps.motion3.json", 6.0, 11.0, 5.0, "front", 1, (2.3,)),
 "heel-raise-6s":   (M+"09_heel_march.motion3.json", 6.0, 12.0, 6.0, "front", 1, (2.6,)),
 "march-4s":        (M+"09_heel_march.motion3.json", 36.0, 40.0, 4.0, "front", 1, (1.8,)),
 "grip-4s":         (M+"04_wrists_grip.motion3.json", 45.0, 47.0, 4.0, "front", 1, (1.9,)),
 "wrist-right-4s":  (M+"04_wrists_grip.motion3.json", 6.0, 10.0, 4.0, "front", 1, (1.9,)),
 "wrist-left-4s":   (M+"04_wrists_grip.motion3.json", 24.5, 28.5, 4.0, "front", 1, (1.9,)),
 "wrist-in-6s":     (M+"04_wrists_grip.motion3.json", 0.0, 6.0, 6.0, "front", 1, (0.9,)),
 "wrist-out-3s":    (M+"04_wrists_grip.motion3.json", 53.0, 56.0, 3.0, "front", 1, ()),
 "knee-right-6s":   (M+"08_knee_right.motion3.json", 7.0, 13.0, 6.0, "right", 1, (2.6,)),
 "knee-right-in-3s":(M+"08_knee_right.motion3.json", 4.0, 7.0, 3.0, "right", 1, (1.2,)),
 "knee-right-out-3s":(M+"08_knee_right.motion3.json", 25.0, 28.0, 3.0, "right", 1, (1.2,)),
 "knee-left-6s":    (M+"08_knee_left.motion3.json", 2.5, 8.5, 6.0, "left", 1, (2.6,)),
 "knee-left-in-3s": (M+"08_knee_left.motion3.json", 20.5, 23.5, 3.0, "left", 1, (1.2,)),
 "knee-left-out-3s":(M+"08_knee_left.motion3.json", 25.0, 28.0, 3.0, "left", 1, (1.2,)),
 "backstretch-9s":  (T4, 0.0, 9.0, 9.0, "step4", 1, (6.6,)),
}
_c = {}
def blink_at(t, times):
    v = 1.0
    for off in times:
        d = t - off
        if 0 <= d < 0.08: v = min(v, 1 - d/0.08)
        elif 0.08 <= d < 0.12: v = 0.0
        elif 0.12 <= d < 0.27: v = min(v, (d-0.12)/0.15)
    return v
def params(name, t):
    f, a, b, D, model, nb, bl = CLIPS[name]
    if f not in _c: _c[f] = E.load(f)[1]
    cur = _c[f]; ts = a + (b - a) * t / D
    p = {k: E.val(v, ts) for k, v in cur.items()}
    p["ParamBreath"] = 0.5 - 0.5*math.cos(2*math.pi*nb*t/D)
    e = blink_at(t, bl); p["ParamEyeLOpen"] = p["ParamEyeROpen"] = e
    return {k: round(v, 4) for k, v in p.items()}
# zoom window: same amplification as ep01 04_wrists_grip-clean-2048 (roll x20/18, pitch x4/3)
def params_zoom(name, t):
    p = params(name, t)
    for s in "RL":
        p["ExWristRoll"+s] = round(p.get("ExWristRoll"+s, 0)*20/18, 6)
        p["ExWristPitch"+s] = round(p.get("ExWristPitch"+s, 0)*4/3, 6)
    return p
