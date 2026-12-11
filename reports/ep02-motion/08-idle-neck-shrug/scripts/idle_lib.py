# Existing Codex motion3 + blink/breath idle overrides (other curves untouched)
import json, math, sys
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
from motion_lib import blink
R = "C:/live2d-test/assets/reports/ep02-motion/"
SPECS = {  # name: (src motion3, breath period, blink cycle)
 "neck-turn-40s": (R+"01-neck-turn/neck-turn-40s.motion3.json", 4.0, 8.0),
 "neck-tilt-40s": (R+"02-neck-tilt/neck-tilt-40s.motion3.json", 4.0, 8.0),
 "shrug-normal-6s": (R+"04-shrug/shrug-normal.motion3.json", 6.0, 6.0),
 "shrug-hold-6s": (R+"04-shrug/shrug-hold.motion3.json", 6.0, 6.0),
}
_c = {}
def load(name):
    if name in _c: return _c[name]
    m = json.load(open(SPECS[name][0], encoding="utf-8")); cur = {}
    for c in m["Curves"]:
        s = c["Segments"]; pts = [(s[0], s[1])]; i = 2
        while i < len(s):
            if s[i] == 1: pts.append((s[i+5], s[i+6])); i += 7
            else: pts.append((s[i+1], s[i+2])); i += 3
        cur[c["Id"]] = pts
    _c[name] = (m, cur); return _c[name]
def val(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (t0,v0),(t1,v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1: return v0 if t1==t0 else v0 + (v1-v0)*(t-t0)/(t1-t0)
    return pts[-1][1]
def params(name, t):
    m, cur = load(name); _, P, L = SPECS[name]
    p = {k: val(v, t) for k, v in cur.items()}
    p["ParamBreath"] = 0.5 - 0.5*math.cos(2*math.pi*t/P)
    e = blink(t, L); p["ParamEyeLOpen"] = e; p["ParamEyeROpen"] = e
    return {k: round(v, 4) for k, v in p.items()}
def write_motion3(name, path, D=None):
    m, _ = load(name); out = json.loads(json.dumps(m)); D = D or m["Meta"]["Duration"]; N = int(round(D*30))
    for c in out["Curves"]:
        seg = []
        for f in range(N+1):
            t = round(f/30, 4); v = params(name, f/30)[c["Id"]]
            seg += [t, v] if f == 0 else [0, t, v]
        c["Segments"] = seg
    out["Meta"].update(Duration=D, TotalSegmentCount=N*len(out["Curves"]), TotalPointCount=(N+1)*len(out["Curves"]))
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False)
