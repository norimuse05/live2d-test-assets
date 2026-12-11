# Idle (hands on thighs) bridge clips for ep02 v2-1: one clip per idle run next to the PC-rendered clips.
import sys, os, json, math, time, importlib.util
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
import idle_lib as I, motion_lib as M
PLAN = "C:/live2d-test/repo/production/ep02/build/plan-ep02.json"
v = json.load(open(PLAN, encoding="utf-8"))["video"]
# breath phase (cycles) at the end / start of each PC clip
def end_phase(c):
    s = c["src"]
    if "return-normal" in s: return (53.0/5.0) % 1
    if "return-slow" in s: return (45.0/4.0) % 1
    return 0.0          # neck 40s (P4), shrug 6s (P6), shrug-hold, neck-tilt: end at breath 0
runs = []; i = 0
while i < len(v):
    if v[i]["tag"] != "idle": i += 1; continue
    j = i
    while j + 1 < len(v) and v[j+1]["tag"] == "idle": j += 1
    prev = v[i-1] if i > 0 else None; nxt = v[j+1] if j + 1 < len(v) else None
    pc = lambda c: c is not None and ("ep01" not in c["src"] or c["tag"] in ("breath", "arms-side", "breath-cool"))
    if pc(prev) or pc(nxt) or "--all" in sys.argv:
        start = v[i]["start"]; end = v[j]["start"] + v[j]["dur"]
        runs.append(dict(start=round(start, 3), dur=round(end - start, 3),
                         prev=prev["tag"] if prev else None, next=nxt["tag"] if nxt else None,
                         prev_pc=pc(prev), next_pc=pc(nxt), phi0=end_phase(prev) if pc(prev) else 0.0))
    i = j + 1
BASE = I.params("neck-turn-40s", 0.0)
def params(r, t):
    d = r["dur"]; phi0 = r["phi0"]
    n = max(0, round(d/4.0 - (1 - phi0) % 1)) + (1 - phi0) % 1 if phi0 else max(0, round(d/4.0))
    # phi goes from phi0 to the next integer >= phi0 + n_cycles, ending at breath 0
    phi1 = math.ceil(phi0 + n - 1e-9) if phi0 else n
    phi = phi0 + (phi1 - phi0) * t / d
    p = dict(BASE); p["ParamBreath"] = round(0.5 - 0.5*math.cos(2*math.pi*phi), 4)
    e = M.blink(t, 8.0); p["ParamEyeLOpen"] = p["ParamEyeROpen"] = round(e, 4)
    return p
def name(r): return f"idle-{r['start']:07.2f}-{r['dur']:05.2f}s"
if __name__ == "__main__":
    for r in runs:
        d = r["dur"]; phi0 = r["phi0"]; ps = [params(r, f/30)["ParamBreath"] for f in range(int(round(d*30))+1)]
        print(name(r), r["prev"], "->", r["next"], "phi0", round(phi0,3), "breath start/end", ps[0], ps[-1])
    if "render" in sys.argv:
        spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py"); amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
        DOC = "43c500de9c7f4971a3a992538b640c8e"
        for r in runs:
            out = f"C:/live2d-test/claude-work/idle/runs/{name(r)}"; os.makedirs(out, exist_ok=True)
            for f in range(int(round(r["dur"]*30))):
                pth = f"{out}/f{f:04d}.png"
                if os.path.exists(pth): continue
                amp.call("cubism_native_render_png", {"document_uid":DOC,"path":pth,"width":1012,"height":1012,"base_pose":"default","parameters":params(r, f/30)})
            amp.call("cubism_native_release_renderers", {"document_uid":DOC}); print("done", name(r), flush=True); time.sleep(3)
        json.dump(runs, open("C:/live2d-test/claude-work/idle/runs/runs-ends-v2-2.json", "w"), indent=1)
        amp.p.kill()
