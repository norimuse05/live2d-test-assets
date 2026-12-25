# Full-range shoulder circle (centre = neutral 0,0) with radius ramps, plus blink/breath idle.
import json, math
SRC = "C:/live2d-test/assets/reports/ep02-motion/05-circle-slow/circle-slow-45s.motion3.json"
m = json.load(open(SRC, encoding="utf-8"))
curves = {}
for c in m["Curves"]:
    s = c["Segments"]; pts = [(s[0], s[1])]; i = 2
    while i < len(s):
        t = s[i]
        if t == 1: pts.append((s[i+5], s[i+6])); i += 7
        else: pts.append((s[i+1], s[i+2])); i += 3
    curves[c["Id"]] = pts
IDS = [c["Id"] for c in m["Curves"]]
def val(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (t0,v0),(t1,v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1: return v0 if t1==t0 else v0 + (v1-v0)*(t-t0)/(t1-t0)
    return pts[-1][1]
def src(t): return {k: val(p, t) for k, p in curves.items()}
def ss(u):
    u = min(1.0, max(0.0, u)); return u*u*(3-2*u)
def blink(t, L):
    v = 1.0
    for off in (0.27*L, 0.76*L):
        d = (t - off) % L
        if d < 0.08: v = min(v, 1 - d/0.08)          # close
        elif d < 0.12: v = 0.0                        # closed
        elif d < 0.27: v = min(v, (d-0.12)/0.15)      # open
    return v
SPECS = {
 # lap seconds, laps each way, breath period, prep end (=circle start)
 "slow":   dict(lap=8.0, laps=2, breath=4.0),
 "normal": dict(lap=5.0, laps=4, breath=5.0),
}
def duration(kind):
    s = SPECS[kind]; return 8.0 + 2*s["laps"]*s["lap"] + 5.0
def params(kind, t):
    s = SPECS[kind]; lap, n = s["lap"], s["laps"]
    a, turn = 8.0, 8.0 + n*lap; b = turn + n*lap      # circle start, direction switch, circle end
    if t < a: p = src(t)
    elif t >= b: p = src(40.0 + (t - b))              # original 5 s return
    else: p = src(10.0)                               # steady shoulder pose
    if a <= t < b:
        th = 2*math.pi*(t-a)/lap if t < turn else 2*math.pi*(n - (t-turn)/lap)
        r = ss((t-a)/(lap/4)) * ss((b-t)/(lap/4))     # ramp over first/last quarter lap
        p["ExShoulderCircleX"] = r*math.sin(th); p["ExShoulderCircleY"] = r*math.cos(th)
    else:
        p["ExShoulderCircleX"] = 0.0; p["ExShoulderCircleY"] = 0.0
    p["ParamBreath"] = 0.5 - 0.5*math.cos(2*math.pi*t/s["breath"])
    e = blink(t, 2*lap if kind == "normal" else lap)
    p["ParamEyeLOpen"] = e; p["ParamEyeROpen"] = e
    return {k: round(v, 4) for k, v in p.items()}
def write_motion3(kind, path):
    D = duration(kind); N = int(round(D*30))
    out = json.loads(json.dumps(m)); out["Meta"]["Duration"] = D
    for c in out["Curves"]:
        seg = []
        for f in range(N+1):
            t = round(f/30, 4); v = params(kind, f/30)[c["Id"]]
            seg += [t, v] if f == 0 else [0, t, v]
        c["Segments"] = seg
    out["Meta"]["TotalSegmentCount"] = N*len(out["Curves"]); out["Meta"]["TotalPointCount"] = (N+1)*len(out["Curves"])
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    return D
