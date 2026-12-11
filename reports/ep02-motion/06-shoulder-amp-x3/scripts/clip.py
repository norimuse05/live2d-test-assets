import json, subprocess, sys, os, importlib.util
sys.argv = [sys.argv[0]]  # amp.py parses argv; we import helpers only
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py")
amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
MOT = "C:/live2d-test/assets/reports/ep02-motion/05-circle-slow/circle-slow-45s.motion3.json"
OUT = "C:/live2d-test/claude-work/shoulder-amp/clip"
m = json.load(open(MOT, encoding="utf-8"))
curves = {}
for c in m["Curves"]:
    s = c["Segments"]; pts = [(s[0], s[1])]; i = 2
    while i < len(s):
        t = s[i]
        if t == 1: pts.append((s[i+5], s[i+6])); i += 7
        else: pts.append((s[i+1], s[i+2])); i += 3
    curves[c["Id"]] = pts
def val(pts, t):
    if t <= pts[0][0]: return pts[0][1]
    for (t0,v0),(t1,v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1: return v0 if t1==t0 else v0 + (v1-v0)*(t-t0)/(t1-t0)
    return pts[-1][1]
mode = os.environ.get("MODE", "probe")
if mode == "probe":
    for t in [24,26,28,30,32]:
        print(t, round(val(curves["ExShoulderCircleX"],t),3), round(val(curves["ExShoulderCircleY"],t),3), round(val(curves["ExShoulderPose"],t),3))
    sys.exit()
amp.apply_amp(3, 3)
size = int(os.environ.get("SIZE", "1012"))
for name, t0 in (("front", float(os.environ["FRONT"])), ("back", float(os.environ["BACK"]))):
    d = f"{OUT}/{name}"; os.makedirs(d, exist_ok=True)
    for f in range(240):
        t = t0 + f/30.0
        prm = {k: round(val(p, t), 5) for k, p in curves.items()}
        prm["ExShoulderCircleY"] = round(2*prm["ExShoulderCircleY"] + 1, 5)  # half-circle -> full circle
        amp.call("cubism_native_render_png", {"document_uid":amp.DOC,"path":f"{d}/f{f:03d}.png","width":size,"height":size,"base_pose":"default","parameters":prm})
    print("done", name, flush=True)
amp.p.kill()

