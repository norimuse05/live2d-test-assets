import json, math, sys
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
from motion_lib import blink
R = "C:/live2d-test/assets/reports/ep01-v3-breath-fix/stage02-motions/motions/"
def load(p):
    m = json.load(open(p, encoding="utf-8")); cur = {}
    for c in m["Curves"]:
        s = c["Segments"]; pts = [(s[0], s[1], 0)]; i = 2
        while i < len(s):
            if s[i] == 1: pts.append((s[i+5], s[i+6], 0)); i += 7   # (bezier treated as linear; none in these files)
            else: pts.append((s[i+1], s[i+2], s[i])); i += 3        # 0 linear, 2 stepped, 3 inverse stepped
        cur[c["Id"]] = pts
    return m, cur
def val(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (t0,v0,_),(t1,v1,ty) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            if ty == 2: return v1 if t >= t1 else v0
            if ty == 3: return v0 if t <= t0 else v1
            return v0 if t1==t0 else v0 + (v1-v0)*(t-t0)/(t1-t0)
    return pts[-1][1]
SRC = {"breath": R+"01_breath.motion3.json", "cool": R+"10_cooldown.motion3.json"}
# kind: (source, local start, local end, output seconds)
KINDS = {"breath-10s": ("breath", 20.7, 28.7, 10.0), "arms-side-6s": ("breath", 20.7, 28.7, 6.0), "breath-cool-10s": ("cool", 6.0, 14.0, 10.0)}
_c = {}
def params(kind, t):
    src, a, b, D = KINDS[kind]
    if src not in _c: _c[src] = load(SRC[src])[1]
    cur = _c[src]; ts = a + (b - a) * t / D
    p = {k: val(v, ts) for k, v in cur.items()}
    p["ParamBreath"] = 0.5 - 0.5*math.cos(2*math.pi*t/D)      # one breath per cycle, 0 at both ends
    e = blink(t, 8.0); p["ParamEyeLOpen"] = p["ParamEyeROpen"] = e
    return {k: round(v, 4) for k, v in p.items()}
