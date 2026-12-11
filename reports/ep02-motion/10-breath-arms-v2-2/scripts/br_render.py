import sys, os, time, importlib.util
sys.path.insert(0, "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad")
spec = importlib.util.spec_from_file_location("amp_mod", "C:/Users/seita/AppData/Local/Temp/claude/s/323112049128/scratchpad/amp_lib.py"); amp = importlib.util.module_from_spec(spec); spec.loader.exec_module(amp)
import ep01_lib as E
DOC = "43c500de9c7f4971a3a992538b640c8e"
for k, (src, a, b, D) in E.KINDS.items():
    d = f"C:/live2d-test/claude-work/breath/frames/{k}"; os.makedirs(d, exist_ok=True)
    for f in range(int(round(D*30))):
        p = f"{d}/f{f:04d}.png"
        if not os.path.exists(p): amp.call("cubism_native_render_png", {"document_uid":DOC,"path":p,"width":1012,"height":1012,"base_pose":"default","parameters":E.params(k, f/30)})
    amp.call("cubism_native_release_renderers", {"document_uid":DOC}); print("done", k, flush=True); time.sleep(3)
amp.p.kill()
