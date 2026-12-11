import sys, os, time, importlib.util
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py"); amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
import motion_lib as M
OUT = "C:/live2d-test/claude-work/shoulder-amp/v3/frames"
CLIPS = {  # name: (kind, start, end)
 "slow-in-8s": ("slow", 8, 16), "slow-front-8s": ("slow", 16, 24), "slow-back-8s": ("slow", 24, 32), "slow-out-8s": ("slow", 32, 40),
 "setup-slow-8s": ("slow", 0, 8), "return-slow-5s": ("slow", 40, 45), "setup-normal-8s": ("normal", 0, 8), "return-normal-5s": ("normal", 48, 53),
 "normal-in-5s": ("normal", 8, 13), "normal-front-10s": ("normal", 13, 23), "normal-back-10s": ("normal", 28, 38), "normal-out-5s": ("normal", 43, 48),
}
names = sys.argv[1:] or list(CLIPS)
for n in names:
    kind, a, b = CLIPS[n]; d = f"{OUT}/{n}"; os.makedirs(d, exist_ok=True)
    for f in range(int((b-a)*30)):
        path = f"{d}/f{f:03d}.png"
        if os.path.exists(path): continue
        amp.call("cubism_native_render_png", {"document_uid":amp.DOC,"path":path,"width":1012,"height":1012,"base_pose":"default","parameters":M.params(kind, a + f/30)})
    amp.call("cubism_native_release_renderers", {"document_uid":amp.DOC})
    print("done", n, flush=True); time.sleep(3)
amp.p.kill()
